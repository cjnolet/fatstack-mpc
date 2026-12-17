"""Fixed V20 stages; no numerical import or work before a stage-specific GO."""
from pathlib import Path
import argparse
import ctypes
import hashlib
import subprocess
import sys
import common as c

sys.dont_write_bytecode = True


def failure(stage, error):
    path = c.OUT / ("FAILURE-" + stage + ".json")
    if not path.exists():
        files = {}
        for name in ("renders", "inputs", "attempts", "analysis"):
            files.update(c.inventory(c.OUT / name))
        c.dump(path, {"stage": stage, "error": repr(error), "partial_files": files,
                      "all_partial_outputs_preserved": True, "no_automatic_retry": True})


def child(command, log):
    log.parent.mkdir(exist_ok=True)
    with log.open("x") as stream:
        try:
            result = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT,
                                    timeout=c.TIMEOUT_SECONDS, check=False, cwd=c.OUT)
            code, timed_out = result.returncode, False
        except subprocess.TimeoutExpired:
            code, timed_out = None, True
    value = {"command": command, "returncode": code, "timed_out": timed_out,
             "timeout_seconds": c.TIMEOUT_SECONDS, "log": str(log), "log_sha256": c.sha(log)}
    c.dump(log.with_suffix(".ATTEMPT.json"), value)
    assert code == 0 and not timed_out, value
    return value


def role_files(role):
    files = c.inventory(c.OUT / "renders" / role)
    files.update({str(p): c.sha(p) for p in sorted((c.OUT / "attempts").glob(role + "-*")) if p.is_file()})
    return files


def native_worker(prefix, repeat):
    c.authorize("native"); c.artifact_check()
    assert prefix in c.PREFIXES and repeat in c.REPEATS
    import numpy as np
    from scipy.io import wavfile
    import metrics as m
    x = m.load(c.input_path(prefix), c.frames(prefix))
    before = hashlib.sha256(x.tobytes()).hexdigest()
    # Both exact buffers exist on disk before library loading or either DSP call.
    buffers = {}
    for arm in c.ARMS:
        folder = c.output("native", prefix, repeat, arm).parent
        folder.mkdir(parents=True, exist_ok=False)
        values = np.lib.format.open_memmap(folder / "returned-buffer.npy", mode="w+", dtype=np.float32, shape=x.shape)
        values[:] = np.nan; values.flush(); buffers[arm] = values
    library_path = c.artifacts()["bindings"]["native_h0"]
    library = ctypes.CDLL(library_path); fn = library.render_schedule
    floats = np.ctypeslib.ndpointer(dtype=np.float32, flags="C_CONTIGUOUS")
    ints = np.ctypeslib.ndpointer(dtype=np.int32, flags="C_CONTIGUOUS")
    fn.argtypes = [ctypes.c_int, floats, floats, floats, ctypes.c_int, ints, floats, ctypes.c_int, ctypes.c_double]
    fn.restype = ctypes.c_int
    rows = []
    for case in c.plans("native", prefix):
        arm = case["name"]; values = buffers[arm]
        initial = np.ascontiguousarray(case["initial"], np.float32)
        event_frames = np.ascontiguousarray(case["event_frames"], np.int32)
        event_values = np.ascontiguousarray(case["event_values"], np.float32)
        status, error = None, None
        try:
            status = fn(c.frames(prefix), x, values, initial, 11, event_frames, event_values, c.BLOCK, float(c.RATE))
        except BaseException as exception:
            error = repr(exception)
        finally:
            values.flush()
        good = bool(error is None and status == 0 and np.isfinite(values).all())
        state = {"arm": arm, "status": status, "error": error, "shape": list(values.shape),
                 "dtype": values.dtype.str, "returned_buffer_sha256": c.sha(c.output("native", prefix, repeat, arm).parent / "returned-buffer.npy"),
                 "nonfinite_words": int(np.count_nonzero(~np.isfinite(values))),
                 "retained_before_status_finite_guard": True, "all_pass": good}
        c.dump(c.output("native", prefix, repeat, arm).parent / "NATIVE-STATUS.json", state)
        assert good, state
        output = c.output("native", prefix, repeat, arm)
        wavfile.write(output, c.RATE, np.asarray(values))
        assert m.load(output, c.frames(prefix)).tobytes() == values.tobytes()
        rows.append(state)
    assert hashlib.sha256(x.tobytes()).hexdigest() == before
    c.source_check(); c.artifact_check()
    c.dump(c.OUT / "renders" / "native" / c.label(prefix) / repeat / "WORKER.json", {
        "prefix": prefix, "repeat": repeat, "fixed_case_order": list(c.ARMS),
        "one_fresh_process_one_library_two_fresh_DSPs": True, "rows": rows,
        "source_freeze_sha256": c.sha(c.OUT / "SOURCE-FROZEN.json"), "library_sha256": c.sha(library_path)})


def pair_controls(role):
    import metrics as m
    rows = []
    for prefix in c.PREFIXES:
        for arm in c.ARMS:
            raw = m.pair(m.load(c.output(role, prefix, "A", arm), c.frames(prefix)),
                         m.load(c.output(role, prefix, "B", arm), c.frames(prefix)))
            rows.append({"prefix": prefix, "arm": arm, "raw": raw})
    return rows


def cache_controls(role):
    import metrics as m
    rows = []
    for repeat in c.REPEATS:
        for arm in c.ARMS:
            item = c.old_cache(role, repeat, arm)
            assert c.sha(item["path"]) == item["sha256"]
            raw = m.pair(m.load(c.output(role, c.OLD_PREFIX, repeat, arm), c.OLD_FRAMES),
                         m.load(item["path"], c.OLD_FRAMES))
            passed = m.reference_cache_pass(raw) if role == "reference" else raw["pooled_stereo"]["word_exact"]
            rows.append({"repeat": repeat, "arm": arm, "cache": item, "raw": raw, "pass": passed})
    return rows


def native():
    c.authorize("native"); auth = c.snapshot("native")
    assert not (c.OUT / "renders" / "native").exists()
    attempts = []
    for prefix in c.PREFIXES:
        for repeat in c.REPEATS:
            command = [sys.executable, "-B", str(c.OUT / "run.py"), "_native-worker",
                       "--prefix", str(prefix), "--repeat", repeat]
            attempts.append(child(command, c.OUT / "attempts" / ("native-" + c.label(prefix) + "-" + repeat + ".log")))
    caches, repeats = cache_controls("native"), pair_controls("native")
    passed = all(r["pass"] for r in caches) and all(r["raw"]["pooled_stereo"]["word_exact"] for r in repeats)
    c.write_receipt("native", auth, passed, role_files("native"), outputs=32, attempts=attempts,
        old_complete_cache_controls=caches, native_A_B_pairs=repeats,
        all32_predictions_retained_before_any_actual_or_reference=True,
        output_inventory=c.inventory(c.OUT / "renders" / "native"))
    assert passed, "Native controls failed; no actual/reference advancement."


def metadata(role):
    import metrics as m
    artifact = c.artifacts(); key = "actual_h0_bundle" if role == "actual" else "reference_bundle"
    name, version = ("Fatstack", "0.2.9") if role == "actual" else ("SausageFattener", "1.4.1.0")
    rows = []
    for prefix in c.PREFIXES:
        for repeat in c.REPEATS:
            for case in c.plans(role, prefix):
                path = c.output(role, prefix, repeat, case["name"]).parent / "manifest.json"
                manifest = c.read(path)
                assert Path(manifest["plugin"]).resolve() == Path(artifact["bindings"][key]).resolve()
                assert manifest["plugin_name"] == name and manifest["plugin_version"] == version
                assert manifest["host"] == "JUCE 8.0.12" and manifest["sample_rate"] == c.RATE
                assert manifest["buffer_size"] == 128 and manifest["warmup_cycles"] == 0 and manifest["latency_compensation"] is False
                c.same_parameters(manifest["normalized_parameters"], case["parameters"])
                assert len(manifest["automation_events"]) == 11
                for observed, expected in zip(manifest["automation_events"], case["events"]):
                    assert observed["frame"] == expected["frame"]
                    c.same_parameters(observed["parameters"], expected["parameters"])
                assert [str(p["id"]) for p in manifest["actual_parameters"]] == artifact["public_parameter_ids"][role]
                for key_name, value in case["parameters"].items():
                    hits = [p for p in manifest["actual_parameters"] if str(p["id"]) == key_name or p["name"] == key_name]
                    assert len(hits) == 1 and c.word(hits[0]["normalized"]) == c.word(value)
                if role == "actual":
                    assert all(c.word(p["normalized"]) == c.word(0.) for p in manifest["actual_parameters"] if p["name"] in ("Bypass", "Program"))
                assert len(manifest["files"]) == 1
                item = manifest["files"][0]
                assert item["file"] == "probe.wav" and item["frames"] == c.frames(prefix) and item["latency_samples"] == 0
                assert Path(item["input"]).resolve() == c.input_path(prefix).resolve()
                assert {p.name for p in path.parent.iterdir()} == {"probe.wav", "manifest.json"}
                values = m.load(path.parent / "probe.wav", c.frames(prefix))
                assert c.word(item["peak"]) == c.word(float(abs(values).max()))
                rows.append({"prefix": prefix, "repeat": repeat, "arm": case["name"], "path": str(path),
                             "initial_readback_exact_events_are_requested_words_not_exact_event_readback": True})
    return rows


def render(role):
    assert role in ("actual", "reference")
    c.authorize(role); c.artifact_check(); auth = c.snapshot(role)
    assert not (c.OUT / "renders" / role).exists()
    attempts = []; artifact = c.artifacts()
    key = "actual_h0_bundle" if role == "actual" else "reference_bundle"
    for prefix in c.PREFIXES:
        for repeat in c.REPEATS:
            command = ["/usr/bin/arch", "-arm64", artifact["bindings"]["host"], "--plugin", artifact["bindings"][key],
                "--input", str(c.input_path(prefix).parent), "--output", str(c.OUT / "renders" / role / c.label(prefix) / repeat),
                "--plan", str(c.plan_path(role, prefix)), "--sample-rate", str(c.RATE), "--block-size", str(c.BLOCK)]
            attempts.append(child(command, c.OUT / "attempts" / (role + "-" + c.label(prefix) + "-" + repeat + ".log")))
    evidence = metadata(role)
    import metrics as m
    controls = []
    if role == "actual":
        for prefix in c.PREFIXES:
            for repeat in c.REPEATS:
                for arm in c.ARMS:
                    raw = m.pair(m.load(c.output(role, prefix, repeat, arm), c.frames(prefix)),
                                 m.load(c.output("native", prefix, repeat, arm), c.frames(prefix)))
                    controls.append({"prefix": prefix, "repeat": repeat, "arm": arm, "raw": raw,
                                     "pass": raw["pooled_stereo"]["word_exact"]})
        assert len(controls) == 32
    else:
        controls = [{**r, "pass": r["raw"]["pooled_stereo"]["word_exact"]} for r in pair_controls(role)]
        assert len(controls) == 16
    caches = cache_controls(role)
    passed = all(r["pass"] for r in controls + caches)
    c.source_check(); c.artifact_check()
    c.write_receipt(role, auth, passed, role_files(role), outputs=32, attempts=attempts, metadata=evidence,
        fullrecord_controls=controls, mandatory_original_prefix_two_arm_old_cache_controls=caches,
        output_inventory=c.inventory(c.OUT / "renders" / role), all_control_checks_required_before_next_stage=True)
    assert passed, role + " control failure retained; no retry or dependent stage."


def analyze():
    c.authorize("analyze"); auth = c.snapshot("analyze")
    import metrics as m
    rows = []
    for prefix in c.PREFIXES:
        x = m.load(c.input_path(prefix), c.frames(prefix))
        for repeat in c.REPEATS:
            for arm in c.ARMS:
                rows.append({"prefix": prefix, "repeat": repeat, "arm": arm,
                    "raw": m.primary(m.load(c.output("actual", prefix, repeat, arm), c.frames(prefix)),
                                     m.load(c.output("reference", prefix, repeat, arm), c.frames(prefix)),
                                     x, c.arm_context(prefix, arm), prefix)})
    assert len(rows) == 32
    folder = c.OUT / "analysis"; folder.mkdir(exist_ok=False)
    primary_path = folder / "RESULTS.json"
    c.dump(primary_path, {"primary_pairs": rows, "all32_complete_raw_stereo_and_channels_retained": True,
        "prefix_control_history_question_not_unique_private_sleep_clock": True,
        "no_fit_alignment_trim_normalization_output_correction_or_new_model": True})
    # Primary full recordings are immutable before any cross-prefix diagnostic.
    secondary = []
    for role in ("actual", "reference", "native"):
        for repeat in c.REPEATS:
            for arm in c.ARMS:
                anchor = m.load(c.output(role, c.OLD_PREFIX, repeat, arm), c.OLD_FRAMES)[c.OLD_PREFIX:]
                for prefix in c.PREFIXES:
                    values = m.load(c.output(role, prefix, repeat, arm), c.frames(prefix))[prefix:]
                    secondary.append({"role": role, "repeat": repeat, "arm": arm, "prefix": prefix,
                        "construction_defined_suffix_correspondence_only": True,
                        "full_suffix": m.pair(values, anchor), "first20ms": m.pair(values[:882], anchor[:882]),
                        "first100ms": m.pair(values[:4410], anchor[:4410]),
                        "old_live243_witness_both_channels": values[243].astype(float).tolist()})
    diagnostic_path = folder / "KNOWN-SUFFIX-DIAGNOSTICS.json"
    c.dump(diagnostic_path, {"rows": secondary, "primary_results_written_first_sha256": c.sha(primary_path),
        "not_fitted_alignment_or_replacement_primary_score": True})
    c.write_receipt("analyze", auth, True, {str(p): c.sha(p) for p in (primary_path, diagnostic_path)},
                    primary_pairs=32, no_model_selected=True)


def synthetic():
    c.authorize("synthetic"); auth = c.snapshot("synthetic")
    import synthetic_controls
    result = synthetic_controls.run()
    path = c.OUT / "SYNTHETIC-RESULTS.json"; c.dump(path, result)
    c.write_receipt("synthetic", auth, result["all_pass"], {str(path): c.sha(path)}, controls=result)
    assert result["all_pass"], "Synthetic controls failed; no inputs or DSP."


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=(*c.STAGES, "_native-worker"))
    parser.add_argument("--prefix", type=int, choices=c.PREFIXES)
    parser.add_argument("--repeat", choices=c.REPEATS)
    args = parser.parse_args()
    try:
        if args.stage == "_native-worker":
            assert args.prefix is not None and args.repeat is not None
            native_worker(args.prefix, args.repeat)
        else:
            assert args.prefix is None and args.repeat is None
            if args.stage == "inputs":
                import input_recipe
                input_recipe.run()
            else:
                {"synthetic": synthetic, "native": native, "actual": lambda: render("actual"),
                 "reference": lambda: render("reference"), "analyze": analyze}[args.stage]()
    except BaseException as error:
        failure(args.stage, error)
        raise
