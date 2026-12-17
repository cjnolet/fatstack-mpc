"""Fixed source-prepared inputs/native/reference stages. Root GO required."""
from pathlib import Path
import argparse
import hashlib
import json
import struct
import subprocess
import sys
import common as c


def header(stage):
    return {"stage": stage, "source_lock_sha256": c.sha(c.OUT/"SOURCE-LOCK.json"),
            "source_freeze_sha256": c.sha(c.OUT/"FROZEN-BEFORE.json")}


def original_cache(case, role):
    return case["accepted_native_cache"] if role == "native" else case["acquisition_reference_cache"]


def stage_inputs(refs):
    import numpy as np
    from scipy.io import wavfile
    rows = []; files = {}
    assert not (c.OUT/"inputs").exists()
    for case in c.cases():
        pin = case["input"]
        x = c.load(pin["path"], case, pin["declared_sha256"])
        original_raw = hashlib.sha256(x.tobytes()).hexdigest()
        assert original_raw == pin["declared_raw_audio_sha256"]
        for variant in c.VARIANTS:
            path = c.input_path(case, variant); path.parent.mkdir(parents=True, exist_ok=False)
            if variant == "original":
                path.symlink_to(Path(pin["path"]))
                assert path.resolve() == Path(pin["path"]).resolve()
            else:
                y = x.copy()
                y.view(np.uint32)[:, 1] ^= np.uint32(0x80000000)
                wavfile.write(path, 96000, y)
            values = c.load(path, case)
            a, b = x.view(np.uint32), values.view(np.uint32)
            left = bool(np.array_equal(a[:, 0], b[:, 0]))
            right = bool(np.array_equal(a[:, 1], b[:, 1])) if variant == "original" else bool(np.array_equal(a[:, 1]^np.uint32(0x80000000), b[:, 1]))
            absolute = bool(np.array_equal(a[:, 1]&np.uint32(0x7fffffff), b[:, 1]&np.uint32(0x7fffffff)))
            assert left and right and absolute
            assert hashlib.sha256(x.tobytes()).hexdigest() == original_raw
            files[str(path)] = c.sha(path)
            rows.append({"case": case["name"], "variant": variant, "path": str(path),
                         "sha256": files[str(path)], "LEFT_words_exact": left,
                         "RIGHT_all_sign_bits_exact_including_zero": right,
                         "RIGHT_magnitude_words_exact": absolute,
                         "raw_audio_sha256": hashlib.sha256(values.tobytes()).hexdigest()})
    assert len(rows) == 12
    return {**header("inputs"), "all_pass": True, "outputs": 12, "rows": rows, "files": files}


def native_worker(case_name, repeat, variant, token_sha):
    refs = c.authorize("native")
    token = c.OUT/"NATIVE-WORKER-AUTHORIZATION.json"
    assert c.sha(token) == token_sha
    auth = c.read(token)
    assert auth["source_lock_sha256"] == c.sha(c.OUT/"SOURCE-LOCK.json")
    assert auth["source_freeze_sha256"] == c.sha(c.OUT/"FROZEN-BEFORE.json")
    assert auth["Root_GO_sha256"] == c.sha(c.OUT/"ROOT-GO-native.json")
    assert auth["full_Python_runtime_host_and_native_evidence_actually_verified"] is True
    assert c.sha(c.OUT/"RUNTIME-BEFORE-native.json") == auth["runtime_before_sha256"]
    assert c.read(c.OUT/"RUNTIME-BEFORE-native.json")["actual_full_verification_pass"] is True
    import ctypes
    import numpy as np
    from scipy.io import wavfile
    case = next(row for row in c.cases() if row["name"] == case_name)
    path = c.output("native", case, repeat, variant)
    path.parent.mkdir(parents=True, exist_ok=False)
    audio = None; error = None; status = None
    result = {"case": case_name, "repeat": repeat, "variant": variant, "all_pass": False}
    try:
        inputs = c.passed("inputs")["files"]
        inp = c.input_path(case, variant)
        x = c.load(inp, case, inputs[str(inp)])
        xhash = hashlib.sha256(x.tobytes()).hexdigest()
        plan = case["native_plan"]
        initial = np.ascontiguousarray(plan["initial"], np.float32)
        frames = np.ascontiguousarray(plan["event_frames"], np.int32)
        values = np.ascontiguousarray(plan["event_values"], np.float32)
        audio = np.lib.format.open_memmap(path.parent/"returned-buffer.npy", mode="w+", dtype=np.float32, shape=x.shape)
        audio[:] = np.nan; audio.flush()
        c.verify(refs["H2_immutable_compile_dependencies"])
        assert c.sha(refs["native_library"]["path"]) == refs["native_library"]["sha256"]
        lib = ctypes.CDLL(refs["native_library"]["path"])
        fn = lib.render_schedule
        floats = np.ctypeslib.ndpointer(dtype=np.float32, flags="C_CONTIGUOUS")
        ints = np.ctypeslib.ndpointer(dtype=np.int32, flags="C_CONTIGUOUS")
        fn.argtypes = [ctypes.c_int, floats, floats, floats, ctypes.c_int, ints, floats, ctypes.c_int, ctypes.c_double]
        fn.restype = ctypes.c_int
        try:
            status = int(fn(len(x), x, audio, initial, len(frames), frames, values, 128, 96000.))
        finally:
            audio.flush()
        assert status == 0 and np.isfinite(audio).all()
        assert hashlib.sha256(x.tobytes()).hexdigest() == xhash
        wavfile.write(path, 96000, audio)
        result.update(all_pass=True, native_status=status, input_unchanged=True,
                      output_sha256=c.sha(path), full_buffer_retained=True)
    except BaseException as exception:
        error = repr(exception)
        raise
    finally:
        if audio is not None:
            audio.flush()
        result.update(error=error, native_status=status)
        c.dump(path.parent/"WORKER-RECEIPT.json", result)


def native_commands(refs):
    token = c.OUT/"NATIVE-WORKER-AUTHORIZATION.json"
    c.dump(token, {**header("native"),
        "Root_GO_sha256": c.sha(c.OUT/"ROOT-GO-native.json"),
        "runtime_before_sha256": c.sha(c.OUT/"RUNTIME-BEFORE-native.json"),
        "full_Python_runtime_host_and_native_evidence_actually_verified": True})
    return [{"key": case["name"]+"--"+variant+"--"+repeat,
             "case": case["name"], "repeat": repeat, "variant": variant,
             "argv": [sys.executable, "-B", str(c.OUT/"acquire.py"), "native-worker",
                      "--case", case["name"], "--repeat", repeat, "--variant", variant,
                      "--token-sha256", c.sha(token)]}
            for case in c.cases() for variant in c.VARIANTS for repeat in c.REPEATS]


def reference_commands(refs):
    return [{"key": case["name"]+"--"+variant+"--"+repeat,
             "case": case["name"], "repeat": repeat, "variant": variant,
             "argv": ["/usr/bin/arch", "-arm64", refs["host_binary"]["path"],
                      "--plugin", refs["reference_bundle_pointer"],
                      "--input", str(c.input_path(case, variant).parent),
                      "--output", str(c.output("reference", case, repeat, variant).parent.parent),
                      "--plan", str(c.OUT/"plans/reference"/case["name"]/(variant+".json")),
                      "--sample-rate", "96000", "--block-size", "128"]}
            for case in c.cases() for variant in c.VARIANTS for repeat in c.REPEATS]


def manifest_control(case, repeat, variant, artifact):
    def word(x): return struct.pack("<f", x)
    path = c.output("reference", case, repeat, variant)
    m = c.read(path.parent/"manifest.json")
    plan = c.read(c.OUT/"plans/reference"/case["name"]/(variant+".json"))["cases"][0]
    assert Path(m["plugin"]).resolve() == Path(artifact["bindings"]["reference_bundle"]).resolve()
    assert m["plugin_name"] == "SausageFattener" and m["plugin_version"] == "1.4.1.0" and m["host"] == "JUCE 8.0.12"
    assert m["sample_rate"] == 96000 and m["buffer_size"] == 128 and m["warmup_cycles"] == 0
    assert m["latency_compensation"] is False
    assert list(m["normalized_parameters"]) == list(plan["parameters"])
    assert all(word(m["normalized_parameters"][k]) == word(v) for k,v in plan["parameters"].items())
    assert len(m["automation_events"]) == len(plan["events"]) == 1
    for a,b in zip(m["automation_events"], plan["events"]):
        assert a["frame"] == b["frame"] and list(a["parameters"]) == list(b["parameters"])
        assert all(word(a["parameters"][k]) == word(v) for k,v in b["parameters"].items())
    assert [str(p["id"]) for p in m["actual_parameters"]] == artifact["public_parameter_ids"]["reference"]
    for k,v in plan["parameters"].items():
        hit = [p for p in m["actual_parameters"] if str(p["id"]) == k]
        assert len(hit) == 1 and word(hit[0]["normalized"]) == word(v)
    assert len(m["files"]) == 1
    f = m["files"][0]
    assert f["file"] == case["probe"] and f["frames"] == case["frames"] and f["latency_samples"] == 0
    assert Path(f["input"]).resolve() == c.input_path(case, variant).resolve()


def controls(role, refs, artifact):
    import numpy as np
    rows = []; data = {}; pair_rows = []; left_rows = []
    for case in c.cases():
        pin = original_cache(case, role)
        cache = c.load(pin["path"], case, pin["declared_sha256"])
        for variant in c.VARIANTS:
            for repeat in c.REPEATS:
                path = c.output(role, case, repeat, variant)
                y = c.load(path, case); data[case["name"], variant, repeat] = y
                cache_exact = bool(np.array_equal(y.view(np.uint32), cache.view(np.uint32))) if variant == "original" else None
                if role == "native":
                    worker = c.read(path.parent/"WORKER-RECEIPT.json")
                    assert worker["all_pass"] is True and worker["native_status"] == 0
                    assert (worker["case"],worker["repeat"],worker["variant"]) == (case["name"],repeat,variant)
                else:
                    manifest_control(case, repeat, variant, artifact)
                rows.append({"case": case["name"], "variant": variant, "repeat": repeat,
                             "original_full_cache_words_exact": cache_exact})
    for case in c.cases():
        for variant in c.VARIANTS:
            a,b = (data[case["name"], variant, r] for r in c.REPEATS)
            pair_rows.append({"case":case["name"], "variant":variant,
                              "A_B_full_words_exact":bool(np.array_equal(a.view(np.uint32),b.view(np.uint32)))})
        if role == "native":
            for repeat in c.REPEATS:
                a,b = (data[case["name"], v, repeat] for v in c.VARIANTS)
                left_rows.append({"case":case["name"], "repeat":repeat,
                                  "LEFT_full_words_exact":bool(np.array_equal(a[:,0].view(np.uint32),b[:,0].view(np.uint32)))})
    result = {"rows":rows,"A_B_pairs":pair_rows,"native_LEFT_variant_controls":left_rows}
    result["all_pass"] = all(r["original_full_cache_words_exact"] is not False for r in rows) and all(r["A_B_full_words_exact"] for r in pair_rows) and all(r["LEFT_full_words_exact"] for r in left_rows)
    result["all12_LEFT_variant_words_exact"] = None if role != "native" else len(left_rows)==12 and all(r["LEFT_full_words_exact"] for r in left_rows)
    return result


def tiny_guard():
    import numpy as np
    cases = c.cases(); indexed = {(x["history"],x["probe"]):x for x in cases}
    old = {}; fresh = {}; words=[]; contrasts=[]
    for case in cases:
        pin=case["accepted_reference_cache"]  # Retained V12 pointer; no fullword claim.
        old[case["name"]]=c.load(pin["path"],case,pin["declared_sha256"])
        for repeat in c.REPEATS:
            y=c.load(c.output("reference",case,repeat,"original"),case)
            fresh[case["name"],repeat]=y
            a=int(y[case["onset"],0:1].view(np.uint32)[0])
            b=int(old[case["name"]][case["onset"],0:1].view(np.uint32)[0])
            words.append({"case":case["name"],"repeat":repeat,"new_word":f"0x{a:08x}","old_word":f"0x{b:08x}","exact":a==b})
    folder=c.OUT/"tiny-history-guard";folder.mkdir(exist_ok=False)
    for repeat in c.REPEATS:
        for probe in ("positive_full.wav","negative_full.wav"):
            deltas={}
            for role in ("old","new"):
                ds={}
                for history in ("cold","silent-first"):
                    case=indexed[history,probe];zero=indexed[history,"zero.wav"]
                    y=old[case["name"]] if role=="old" else fresh[case["name"],repeat]
                    z=old[zero["name"]] if role=="old" else fresh[zero["name"],repeat]
                    ds[history]=y[case["onset"]-128:,0].astype(np.float64)-z[case["onset"]-128:,0].astype(np.float64)
                    assert ds[history].shape==(16549,)
                delta=ds["silent-first"]-ds["cold"];deltas[role]=delta
                with (folder/(repeat+"--"+Path(probe).stem+"--"+role+"-DeltaD-LEFT.npy")).open("xb") as f:np.save(f,delta,allow_pickle=False)
            contrasts.append({"repeat":repeat,"probe":probe,"all16549_Double_words_exact":bool(np.array_equal(deltas["old"].view(np.uint64),deltas["new"].view(np.uint64)))})
    result={"first_pulse_words":words,"history_DeltaD_controls":contrasts,
            "all_pass":all(x["exact"] for x in words) and all(x["all16549_Double_words_exact"] for x in contrasts),
            "V20_full_cache_words_and_V12_tiny_guard_are_distinct_controls":True}
    c.dump(folder/"TINY-HISTORY-GUARD.json",result)
    return result


def stage_render(role,refs):
    legacy=c.module(refs["legacy_control"])
    artifact=legacy.reference_artifacts() if role=="reference" else None
    assert not (c.OUT/"renders"/role).exists()
    commands=native_commands(refs) if role=="native" else reference_commands(refs)
    assert len(commands)==24
    c.dump(c.OUT/("COMMANDS-"+role+".json"),{"commands":commands,"fixed_before_first_process":True})
    attempts=c.OUT/("attempts-"+role);attempts.mkdir(exist_ok=False)
    for i,item in enumerate(commands):
        c.source_check();c.passed("inputs")
        assert c.sha(refs["host_binary"]["path"])==refs["host_binary"]["sha256"]
        log=attempts/(item["key"]+".log");code=None;error=None
        try:
            with log.open("x") as f:
                code=subprocess.run(item["argv"],stdout=f,stderr=subprocess.STDOUT,timeout=1200).returncode
        except BaseException as exception:error=repr(exception)
        c.dump(log.with_suffix(".json"),{**item,"returncode":code,"error":error,"log_sha256":c.sha(log),"fresh_process":True})
        assert code==0 and error is None,"Failed/partial capture retained; no retry."
        print(role,i+1,"/24",flush=True)
    result=controls(role,refs,artifact)
    c.dump(c.OUT/("CONTROLS-"+role+".json"),result)
    assert result["all_pass"],"Acquisition controls failed; no interpretation."
    if role=="reference":
        guard=tiny_guard()
        assert guard["all_pass"],"Original tiny-history context failed; no interpretation."
        legacy.reference_artifacts()
    files={**c.inventory(c.OUT/"renders"/role),**c.inventory(attempts)}
    for name in ["COMMANDS-"+role+".json","CONTROLS-"+role+".json"]:
        files[str(c.OUT/name)]=c.sha(c.OUT/name)
    if role=="reference":files.update(c.inventory(c.OUT/"tiny-history-guard"))
    if role=="native":files[str(c.OUT/"NATIVE-WORKER-AUTHORIZATION.json")]=c.sha(c.OUT/"NATIVE-WORKER-AUTHORIZATION.json")
    return {**header(role),**result,"outputs":24,"files":files,
            "predictions_frozen_before_reference":role=="native",
            "original_tiny_history_guard_exact":None if role=="native" else guard["all_pass"],
            "no_variant_reference_interpretation":True}


def main(stage):
    refs=c.authorize(stage);before=c.environment_check()
    c.dump(c.OUT/("RUNTIME-BEFORE-"+stage+".json"),{**header(stage),"environment":before,"actual_full_verification_pass":True})
    error=None;result=None
    try:
        result=stage_inputs(refs) if stage=="inputs" else stage_render(stage,refs)
        c.verify(result["files"])
    except BaseException as exception:
        error=repr(exception)
        c.dump(c.OUT/("FAILURE-"+stage+".json"),{**header(stage),"error":error,"partial_files":{
            **c.inventory(c.OUT/"inputs"),**c.inventory(c.OUT/"renders"/stage),
            **c.inventory(c.OUT/("attempts-"+stage)),**c.inventory(c.OUT/"tiny-history-guard")},
            "no_retry_or_variant_interpretation":True})
        raise
    finally:c.environment_finish(stage,before,error)
    c.dump(c.OUT/("RECEIPT-"+stage+".json"),result)


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("stage",choices=("inputs","native","reference","native-worker"))
    p.add_argument("--case");p.add_argument("--repeat",choices=c.REPEATS)
    p.add_argument("--variant",choices=c.VARIANTS);p.add_argument("--token-sha256")
    a=p.parse_args()
    if a.stage=="native-worker":native_worker(a.case,a.repeat,a.variant,a.token_sha256)
    else:main(a.stage)
