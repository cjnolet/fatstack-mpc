"""Root-gated five-case prefix-audio experiment; source preparation grants no execution."""
from pathlib import Path
import argparse
import hashlib
import struct
import subprocess
import sys
import common as c


def header(stage):
    return {"stage": stage, "source_lock_sha256": c.sha(c.OUT / "SOURCE-LOCK.json"),
            "source_freeze_sha256": c.sha(c.OUT / "FROZEN-BEFORE.json"),
            "adoption_sha256": c.sha(c.OUT / "ADOPTION.json")}


def inputs(refs):
    import numpy as np
    from scipy.io import wavfile
    assert not (c.OUT / "inputs").exists()
    original = c.cases()[0]; pin = refs["original_input"]
    x = c.load(pin["path"], original, pin["sha256"])
    before = hashlib.sha256(x.tobytes()).hexdigest()
    composite = np.zeros((1488000, 2), dtype=np.float32); composite[864000:] = x
    case = next(v for v in c.cases() if v["name"] == "initial25_silent_prefix")
    path = c.input_path(case); path.parent.mkdir(parents=True, exist_ok=False)
    wavfile.write(path, 96000, composite); y = c.load(path, case)
    assert np.all(y[:864000].view(np.uint32) == 0)
    assert np.array_equal(y[864000:].view(np.uint32), x.view(np.uint32))
    assert c.input_path(case) == c.input_path(next(v for v in c.cases() if v["name"] == "descend100_to25_silent_prefix"))
    assert hashlib.sha256(x.tobytes()).hexdigest() == before and c.sha(pin["path"]) == pin["sha256"]
    files = {**c.read(c.OUT / "ADOPTION.json")["existing_inputs"], str(path): c.sha(path)}
    c.verify(files)
    return {**header("inputs"), "all_pass": True, "outputs": 3, "new_generated_files": 1, "files": files,
        "all1728000_silent_prefix_words_positive_zero": True, "all1248000_suffix_words_exact_original": True,
        "both_silent_arms_share_one_file": True, "existing_original_and_active_inputs_unchanged": True,
        "no_private_inactivity_or_zero_output_assumed": True}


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
    assert len(result) == 10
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


def activity(role):
    """Assess the unchanged prospective public-output control; infer no private gate."""
    import numpy as np
    pin = c.read(c.OUT / "ADOPTION.json")["prior_activity_protocol"]
    assert c.sha(pin["path"]) == pin["sha256"]
    protocol = c.read(pin["path"]); rows = []
    assert protocol["block_frames"] == 128
    for case in c.cases():
        if case["name"] not in protocol["conditioned_cases"]: continue
        for repeat in c.REPEATS:
            y = c.load(c.output(role, case, repeat), case)
            for name, (lo, hi) in protocol["windows"].items():
                assert (hi - lo) % 128 == 0
                peaks = np.max(np.abs(y[lo:hi].reshape(-1, 128, 2)), axis=(1, 2))
                failed = np.flatnonzero(peaks <= protocol["minimum_pooled_stereo_absolute_peak_FS_strictly_greater_than"])
                rows.append({"role": role, "case": case["name"], "repeat": repeat,
                    "window": name, "begin": lo, "end": hi, "blocks": len(peaks),
                    "minimum_block_peak_FS": float(np.min(peaks)),
                    "failed_block_begin_frames": [lo + 128 * int(k) for k in failed],
                    "all_pass": len(failed) == 0})
    result = {"role": role, "protocol": pin, "rows": rows,
        "all_pass": len(rows) == 8 and all(row["all_pass"] for row in rows),
        "output_only_observation_no_native_rerender_or_private_gate_inference": True}
    c.dump(c.OUT / ("ACTIVITY-" + role + ".json"), result)
    assert result["all_pass"], "Prospective public-output activity control failed; retained, no fallback."
    return result


def cache_control(stage, case, repeat):
    import numpy as np
    assert case["cache_case_name"] is not None
    pin = c.read(c.OUT / "ADOPTION.json")["cached_outputs"][stage][case["cache_case_name"]][repeat]
    y = c.load(c.output(stage, case, repeat), case); cached = c.load(pin["path"], case, pin["sha256"])
    assert np.array_equal(y.view(np.uint32), cached.view(np.uint32)), "Original/active complete cache failed; silent arms not authorized."
    return {"case": case["name"], "repeat": repeat, "complete_cache_stereo_words_exact": True, "cache": pin}


def controls(stage, refs, artifact):
    import numpy as np
    rows = []; ab = []
    for case in c.cases():
        data = {}
        for repeat in c.REPEATS:
            path = c.output(stage, case, repeat); data[repeat] = c.load(path, case)
            if stage == "native":
                worker_receipt = c.read(path.parent / "WORKER-RECEIPT.json")
                assert worker_receipt["all_pass"] is True and worker_receipt["native_status"] == 0
                assert worker_receipt["case"] == case["name"] and worker_receipt["repeat"] == repeat
            else: manifest(case, repeat, artifact)
            if case["cache_case_name"] is not None: rows.append(cache_control(stage, case, repeat))
        ab.append({"case": case["name"], "all_complete_words_exact": bool(np.array_equal(
            data["A"].view(np.uint32), data["B"].view(np.uint32)))})
    return {"all_pass": len(rows) == 6 and len(ab) == 5 and all(r["all_complete_words_exact"] for r in ab),
            "cache_controls": rows, "AB_controls": ab, "no_new_native_late_path_equality_gate": True}


def render(stage, refs):
    legacy = c.module(refs["legacy_control"])
    artifact = legacy.reference_artifacts() if stage == "reference" else None
    assert not (c.OUT / "renders" / stage).exists()
    planned = commands(stage, refs)
    assert all(x["case"] in [v["name"] for v in c.cases()[:3]] for x in planned[:6])
    assert all(x["case"] in [v["name"] for v in c.cases()[3:]] for x in planned[6:])
    c.dump(c.OUT / ("COMMANDS-" + stage + ".json"), {"commands": planned, "locked_before_first_process": True})
    folder = c.OUT / ("attempts-" + stage); folder.mkdir(exist_ok=False)
    early_cache = []
    for n, item in enumerate(planned):
        c.source_check(); c.passed("inputs")
        assert c.sha(refs["host_binary"]["path"]) == refs["host_binary"]["sha256"]
        log = folder / (item["key"] + ".log"); code = None; error = None
        try:
            with log.open("x") as f: code = subprocess.run(item["argv"], stdout=f, stderr=subprocess.STDOUT, timeout=1200).returncode
        except BaseException as exc: error = repr(exc)
        c.dump(log.with_suffix(".json"), {**item, "returncode": code, "error": error, "log_sha256": c.sha(log), "fresh_process": True})
        assert code == 0 and error is None, "Failed capture retained; no retry."
        case = next(x for x in c.cases() if x["name"] == item["case"])
        if stage == "reference": manifest(case, item["repeat"], artifact)
        if case["cache_case_name"] is not None: early_cache.append(cache_control(stage, case, item["repeat"]))
        if n == 5:
            assert len(early_cache) == 6
            c.dump(c.OUT / ("CACHE-BEFORE-SILENT-" + stage + ".json"), {
                "all_pass": True, "all6_cache_controls_exact_before_silent_arms": True, "rows": early_cache})
            activity(stage)  # This function's pinned case list selects ONLY the two active controls.
        if n >= 6:
            assert c.read(c.OUT / ("CACHE-BEFORE-SILENT-" + stage + ".json"))["all_pass"] is True
            assert c.read(c.OUT / ("ACTIVITY-" + stage + ".json"))["all_pass"] is True
        print(stage, n + 1, "/10; old exact-isolation gate remains FAILED", flush=True)
    result = controls(stage, refs, artifact); c.dump(c.OUT / ("CONTROLS-" + stage + ".json"), result)
    assert result["all_pass"], "Cache/AB/manifest control failed; no interpretation."
    if stage == "reference": legacy.reference_artifacts()
    files = {**c.inventory(c.OUT / "renders" / stage), **c.inventory(folder)}
    for name in ["COMMANDS-" + stage + ".json", "CONTROLS-" + stage + ".json", "ACTIVITY-" + stage + ".json", "CACHE-BEFORE-SILENT-" + stage + ".json"]:
        files[str(c.OUT / name)] = c.sha(c.OUT / name)
    if stage == "native": files[str(c.OUT / "NATIVE-WORKER-AUTHORIZATION.json")] = c.sha(c.OUT / "NATIVE-WORKER-AUTHORIZATION.json")
    return {**header(stage), **result, "outputs": 10, "files": files,
        "all6_cache_controls_exact_before_silent_arms": True, "predictions_frozen_before_reference": stage == "native",
        "prior_exact_isolation_gate_remains_FAILED": True,
        "known_native_residuals": c.read(c.OUT / "ADOPTION.json")["known_native_stereo_residuals"],
        "silent_arms_input_zero_only_outputs_not_required_zero": True}


def main(stage):
    refs = c.authorize(stage); before = c.environment_check(); error = None; result = None
    c.dump(c.OUT / ("RUNTIME-BEFORE-" + stage + ".json"), {**header(stage), "environment": before})
    try:
        result = inputs(refs) if stage == "inputs" else render(stage, refs)
        c.verify(result["files"])
    except BaseException as exc:
        error = repr(exc)
        c.dump(c.OUT / ("FAILURE-" + stage + ".json"), {**header(stage), "error": error,
            "retained_files": {**c.inventory(c.OUT / "inputs"), **c.inventory(c.OUT / "renders" / stage), **c.inventory(c.OUT / ("attempts-" + stage))},
            "retained_control_files": {str(p): c.sha(p) for pattern in ["ACTIVITY-*.json", "CACHE-BEFORE-SILENT-*.json", "CONTROLS-*.json"] for p in c.OUT.glob(pattern)},
            "prior_exact_isolation_gate_remains_FAILED": True, "no_retry_or_subset_rescue": True})
        raise
    finally: c.environment_finish(stage, before, error)
    c.dump(c.OUT / ("RECEIPT-" + stage + ".json"), result)


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("stage", choices=("inputs", "native", "reference", "native-worker"))
    p.add_argument("--case"); p.add_argument("--repeat", choices=c.REPEATS); p.add_argument("--token-sha256")
    a = p.parse_args()
    worker(a.case, a.repeat, a.token_sha256) if a.stage == "native-worker" else main(a.stage)
