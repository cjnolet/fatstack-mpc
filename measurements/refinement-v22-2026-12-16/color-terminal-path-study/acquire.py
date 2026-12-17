"""Source-prepared six-record terminal-Color study; separate Root GOs required."""
from pathlib import Path
import argparse
import hashlib
import struct
import subprocess
import sys
import common as c


def header(stage):
    return {"stage": stage, "source_lock_sha256": c.sha(c.OUT / "SOURCE-LOCK.json"),
            "source_freeze_sha256": c.sha(c.OUT / "FROZEN-BEFORE.json")}


def inputs(refs):
    import numpy as np
    from scipy.io import wavfile
    assert not (c.OUT / "inputs").exists()
    cases = c.cases(); original = next(x for x in cases if x["name"] == "original_cache_control")
    pin = refs["original_input"]
    x = c.load(pin["path"], original, pin["sha256"])
    before = hashlib.sha256(x.tobytes()).hexdigest()
    path = c.input_path(original); path.parent.mkdir(parents=True, exist_ok=False)
    path.symlink_to(Path(pin["path"]))
    period = np.array([[0x38800000, 0x38800000], [0x38800000, 0xb8800000],
                       [0xb8800000, 0x38800000], [0xb8800000, 0xb8800000]], dtype=np.uint32)
    composite = np.empty((1488000, 2), dtype=np.float32)
    composite[:864000].view(np.uint32).reshape(216000, 4, 2)[:] = period
    composite[864000:] = x
    case = next(x for x in cases if x["name"] == "initial25_conditioned")
    conditioned = c.input_path(case); conditioned.parent.mkdir(parents=True, exist_ok=False)
    wavfile.write(conditioned, 96000, composite)
    restored = c.load(conditioned, case)
    assert np.array_equal(restored[:864000].view(np.uint32).reshape(216000, 4, 2),
                          np.broadcast_to(period, (216000, 4, 2)))
    assert np.array_equal(restored[864000:].view(np.uint32), x.view(np.uint32))
    assert hashlib.sha256(x.tobytes()).hexdigest() == before
    assert c.sha(pin["path"]) == pin["sha256"]
    assert c.input_path(case) == c.input_path(next(x for x in cases if x["name"] == "descend100_to25_conditioned"))
    files = {str(path): c.sha(path), str(conditioned): c.sha(conditioned)}
    return {**header("inputs"), "all_pass": True, "outputs": 2, "files": files,
            "shared_conditioned_file_for_both_paths": True, "all864000_prefix_words_exact": True,
            "all624000_suffix_stereo_words_exact_source": True, "original_source_unchanged": True}


def worker(case_name, repeat, token_sha):
    refs = c.authorize("native")
    token = c.OUT / "NATIVE-WORKER-AUTHORIZATION.json"; assert c.sha(token) == token_sha
    auth = c.read(token)
    assert auth["source_lock_sha256"] == c.sha(c.OUT / "SOURCE-LOCK.json")
    assert auth["source_freeze_sha256"] == c.sha(c.OUT / "FROZEN-BEFORE.json")
    assert auth["Root_GO_sha256"] == c.sha(c.OUT / "ROOT-GO-native.json")
    assert auth["actual_full_runtime_host_HEAD_and_native_verification"] is True
    assert auth["runtime_before_sha256"] == c.sha(c.OUT / "RUNTIME-BEFORE-native.json")
    import ctypes
    import numpy as np
    from scipy.io import wavfile
    case = next(x for x in c.cases() if x["name"] == case_name)
    path = c.output("native", case, repeat); path.parent.mkdir(parents=True, exist_ok=False)
    audio = None; status = None; error = None
    result = {"case": case_name, "repeat": repeat, "all_pass": False}
    try:
        inp = c.input_path(case); pins = c.passed("inputs")["files"]
        x = c.load(inp, case, pins[str(inp)]); xhash = hashlib.sha256(x.tobytes()).hexdigest()
        initial = np.ascontiguousarray(case["native_initial"], np.float32)
        frames = np.ascontiguousarray([e["frame"] for e in case["native_events"]], np.int32)
        values = np.ascontiguousarray([e["values"] for e in case["native_events"]], np.float32)
        audio = np.lib.format.open_memmap(path.parent / "returned-buffer.npy", mode="w+", dtype=np.float32, shape=x.shape)
        audio[:] = np.nan; audio.flush()
        c.verify(refs["H2_immutable_compile_dependencies"])
        assert c.sha(refs["native_library"]["path"]) == refs["native_library"]["sha256"]
        lib = ctypes.CDLL(refs["native_library"]["path"]); fn = lib.render_schedule
        floats = np.ctypeslib.ndpointer(dtype=np.float32, flags="C_CONTIGUOUS")
        ints = np.ctypeslib.ndpointer(dtype=np.int32, flags="C_CONTIGUOUS")
        fn.argtypes = [ctypes.c_int, floats, floats, floats, ctypes.c_int, ints, floats, ctypes.c_int, ctypes.c_double]
        fn.restype = ctypes.c_int
        try: status = int(fn(len(x), x, audio, initial, len(frames), frames, values, 128, 96000.))
        finally: audio.flush()
        assert status == 0 and np.isfinite(audio).all()
        assert hashlib.sha256(x.tobytes()).hexdigest() == xhash
        wavfile.write(path, 96000, audio)
        result.update(all_pass=True, output_sha256=c.sha(path), input_unchanged=True)
    except BaseException as exc:
        error = repr(exc); raise
    finally:
        if audio is not None: audio.flush()
        result.update(native_status=status, error=error, full_or_partial_buffer_retained=True)
        c.dump(path.parent / "WORKER-RECEIPT.json", result)


def commands(stage, refs):
    if stage == "native":
        token = c.OUT / "NATIVE-WORKER-AUTHORIZATION.json"
        c.dump(token, {**header(stage), "Root_GO_sha256": c.sha(c.OUT / "ROOT-GO-native.json"),
                      "runtime_before_sha256": c.sha(c.OUT / "RUNTIME-BEFORE-native.json"),
                      "actual_full_runtime_host_HEAD_and_native_verification": True})
    result = []
    for case in c.cases():
        for repeat in c.REPEATS:
            if stage == "native":
                argv = [sys.executable, "-B", str(c.OUT / "acquire.py"), "native-worker",
                        "--case", case["name"], "--repeat", repeat, "--token-sha256", c.sha(token)]
            else:
                argv = ["/usr/bin/arch", "-arm64", refs["host_binary"]["path"], "--plugin", refs["reference_bundle_pointer"],
                        "--input", str(c.input_path(case).parent), "--output", str(c.OUT / "renders/reference" / repeat),
                        "--plan", str(c.OUT / "plans/reference" / (case["name"] + ".json")),
                        "--sample-rate", "96000", "--block-size", "128"]
            result.append({"key": case["name"] + "--" + repeat, "case": case["name"], "repeat": repeat, "argv": argv})
    assert len(result) == 6
    return result


def manifest(case, repeat, artifact):
    word = lambda x: struct.pack("<f", x)
    m = c.read(c.output("reference", case, repeat).parent / "manifest.json")
    plan = c.read(c.OUT / "plans/reference" / (case["name"] + ".json"))["cases"][0]
    assert Path(m["plugin"]).resolve() == Path(artifact["bindings"]["reference_bundle"]).resolve()
    assert m["plugin_name"] == "SausageFattener" and m["plugin_version"] == "1.4.1.0" and m["host"] == "JUCE 8.0.12"
    assert m["sample_rate"] == 96000 and m["buffer_size"] == 128 and m["warmup_cycles"] == 0 and m["latency_compensation"] is False
    assert list(m["normalized_parameters"]) == list(plan["parameters"])
    assert all(word(m["normalized_parameters"][k]) == word(v) for k, v in plan["parameters"].items())
    assert len(m["automation_events"]) == len(plan["events"])
    for a, b in zip(m["automation_events"], plan["events"]):
        assert a["frame"] == b["frame"] and list(a["parameters"]) == list(b["parameters"])
        assert all(word(a["parameters"][k]) == word(v) for k, v in b["parameters"].items())
    assert [str(p["id"]) for p in m["actual_parameters"]] == artifact["public_parameter_ids"]["reference"]
    for k, v in plan["parameters"].items():
        hits = [p for p in m["actual_parameters"] if str(p["id"]) == k]
        assert len(hits) == 1 and word(hits[0]["normalized"]) == word(v)
    assert len(m["files"]) == 1
    f = m["files"][0]
    assert f["file"] == "probe.wav" and f["frames"] == case["frames"] and f["latency_samples"] == 0
    assert Path(f["input"]).resolve() == c.input_path(case).resolve()


def controls(stage, refs, artifact):
    import numpy as np
    rows = []; data = {}; ab = []; late = []
    for case in c.cases():
        for repeat in c.REPEATS:
            path = c.output(stage, case, repeat); y = c.load(path, case)
            data[case["name"], repeat] = y
            if stage == "native":
                w = c.read(path.parent / "WORKER-RECEIPT.json")
                assert w["all_pass"] is True and w["native_status"] == 0 and w["case"] == case["name"] and w["repeat"] == repeat
            else: manifest(case, repeat, artifact)
            exact = None
            if case["name"] == "original_cache_control":
                pin = refs["original_native_cache" if stage == "native" else "original_reference_cache"]
                cache = c.load(pin["path"], case, pin["sha256"])
                exact = bool(np.array_equal(y.view(np.uint32), cache.view(np.uint32)))
            rows.append({"case": case["name"], "repeat": repeat, "original_complete_cache_words_exact": exact})
        ab.append({"case": case["name"], "all_complete_words_exact": bool(np.array_equal(
            data[case["name"], "A"].view(np.uint32), data[case["name"], "B"].view(np.uint32)))})
    if stage == "native":
        for repeat in c.REPEATS:
            a = data["initial25_conditioned", repeat]; b = data["descend100_to25_conditioned", repeat]
            for name, lo, hi in [("last2s_conditioning", 672000, 864000), ("original_suffix", 864000, 1488000)]:
                late.append({"repeat": repeat, "window": name, "begin": lo, "end": hi,
                             "stereo_words_exact": bool(np.array_equal(a[lo:hi].view(np.uint32), b[lo:hi].view(np.uint32)))})
    passed = all(r["original_complete_cache_words_exact"] is not False for r in rows) and all(r["all_complete_words_exact"] for r in ab) and all(r["stereo_words_exact"] for r in late)
    return {"all_pass": passed, "rows": rows, "AB_controls": ab, "native_late_cross_path_controls": late,
            "late_condition_and_complete_suffix_cross_path_words_exact": None if stage != "native" else len(late) == 4 and all(r["stereo_words_exact"] for r in late)}


def render(stage, refs):
    legacy = c.module(refs["legacy_control"])
    artifact = legacy.reference_artifacts() if stage == "reference" else None
    assert not (c.OUT / "renders" / stage).exists()
    planned = commands(stage, refs)
    c.dump(c.OUT / ("COMMANDS-" + stage + ".json"), {"commands": planned, "locked_before_first_process": True})
    folder = c.OUT / ("attempts-" + stage); folder.mkdir(exist_ok=False)
    for n, item in enumerate(planned):
        c.source_check(); c.passed("inputs")
        assert c.sha(refs["host_binary"]["path"]) == refs["host_binary"]["sha256"]
        log = folder / (item["key"] + ".log"); code = None; error = None
        try:
            with log.open("x") as f: code = subprocess.run(item["argv"], stdout=f, stderr=subprocess.STDOUT, timeout=1200).returncode
        except BaseException as exc: error = repr(exc)
        c.dump(log.with_suffix(".json"), {**item, "returncode": code, "error": error, "log_sha256": c.sha(log), "fresh_process": True})
        assert code == 0 and error is None, "Failed capture retained; no retry."
        if item["case"] == "original_cache_control":
            import numpy as np
            case = next(x for x in c.cases() if x["name"] == item["case"])
            pin = refs["original_native_cache" if stage == "native" else "original_reference_cache"]
            captured = c.load(c.output(stage, case, item["repeat"]), case)
            cached = c.load(pin["path"], case, pin["sha256"])
            assert np.array_equal(captured.view(np.uint32), cached.view(np.uint32)), "Original cache failed before conditioned captures."
        print(stage, n + 1, "/6", flush=True)
    result = controls(stage, refs, artifact)
    c.dump(c.OUT / ("CONTROLS-" + stage + ".json"), result)
    assert result["all_pass"], "Cache/AB/native late-path construction control failed; interpretation held."
    if stage == "reference": legacy.reference_artifacts()
    files = {**c.inventory(c.OUT / "renders" / stage), **c.inventory(folder)}
    for name in ["COMMANDS-" + stage + ".json", "CONTROLS-" + stage + ".json"]:
        files[str(c.OUT / name)] = c.sha(c.OUT / name)
    if stage == "native": files[str(c.OUT / "NATIVE-WORKER-AUTHORIZATION.json")] = c.sha(c.OUT / "NATIVE-WORKER-AUTHORIZATION.json")
    return {**header(stage), **result, "outputs": 6, "files": files,
            "predictions_frozen_before_reference": stage == "native", "no_reference_path_interpretation_performed": True}


def main(stage):
    refs = c.authorize(stage); before = c.environment_check(); error = None; result = None
    c.dump(c.OUT / ("RUNTIME-BEFORE-" + stage + ".json"), {**header(stage), "environment": before})
    try:
        result = inputs(refs) if stage == "inputs" else render(stage, refs)
        c.verify(result["files"])
    except BaseException as exc:
        error = repr(exc)
        c.dump(c.OUT / ("FAILURE-" + stage + ".json"), {**header(stage), "error": error,
            "retained_files": {**c.inventory(c.OUT / "inputs"), **c.inventory(c.OUT / "renders" / stage),
                               **c.inventory(c.OUT / ("attempts-" + stage))}, "no_retry_or_subset_rescue": True})
        raise
    finally: c.environment_finish(stage, before, error)
    c.dump(c.OUT / ("RECEIPT-" + stage + ".json"), result)


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("stage", choices=("inputs", "native", "reference", "native-worker"))
    p.add_argument("--case"); p.add_argument("--repeat", choices=c.REPEATS); p.add_argument("--token-sha256")
    a = p.parse_args()
    worker(a.case, a.repeat, a.token_sha256) if a.stage == "native-worker" else main(a.stage)
