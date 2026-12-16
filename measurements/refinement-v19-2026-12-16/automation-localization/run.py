#!/usr/bin/env python3
"""V19 staged executor. Every numerical stage requires a new hash-bound Root GO."""
from pathlib import Path
import argparse
import ctypes
import hashlib
import json
import subprocess
import sys
import common as c

sys.dont_write_bytecode = True


def failure(stage, error):
    destination = c.OUT / f"FAILURE-{stage}.json"
    if not destination.exists():
        c.dump(destination, {"stage": stage, "error": repr(error),
                             "partial_outputs_preserved": True,
                             "no_automatic_retry_relaxation_or_correction": True})


def write_receipt(stage, authorization, all_pass, files, **fields):
    c.check()
    c.dump(c.receipt(stage), {**c.receipt_header(stage, authorization),
                             "all_pass": bool(all_pass), "files": files, **fields})


def synthetic():
    c.authorize("synthetic")
    authorization = c.authorization_snapshot("synthetic")
    import synthetic_controls
    result = synthetic_controls.run()
    result_file = c.OUT / "SYNTHETIC-RESULTS.json"
    c.dump(result_file, result)
    write_receipt("synthetic", authorization, result["all_pass"],
                  {str(result_file): c.sha(result_file)}, controls=result)
    assert result["all_pass"], "Synthetic analysis controls failed; no DSP execution allowed."


def preserve_native_failure(repeat, arm, status, values):
    """Retain obtained failed-buffer evidence before the status/finite guard raises."""
    import numpy as np
    folder = c.OUT / "failure-evidence" / "native" / repeat / arm
    folder.mkdir(parents=True, exist_ok=False)
    path = folder / "returned-buffer.npy"
    # NPY writes the original Float32 words, including NaN payloads/sign and zeros.
    # This diagnostic never substitutes for a render or a passing finite-output gate.
    with path.open("xb") as stream:
        np.save(stream, values, allow_pickle=False)
    metadata_path = folder / "RETURNED-BUFFER.json"
    c.dump(metadata_path, {
        "source_freeze_sha256": c.sha(c.OUT / "FROZEN-BEFORE.json"),
        "role": "native", "repeat": repeat, "arm": arm, "returned_status": int(status),
        "dtype": values.dtype.str, "shape": list(values.shape), "memory_order": "C",
        "raw_buffer_bytes": int(values.nbytes),
        "raw_float32_word_sha256": hashlib.sha256(values.tobytes(order="C")).hexdigest(),
        "returned_buffer_file": str(path), "returned_buffer_file_sha256": c.sha(path),
        "nonfinite_sample_word_count": int(np.count_nonzero(~np.isfinite(values))),
        "buffer_initial_fill": "NaN; a failed native status may leave initial filler words",
        "failed_diagnostic_not_a_successful_render": True,
        "preserved_before_status_or_finite_guard_raises": True,
        "no_sample_replacement_correction_or_retry": True})
    return metadata_path


def native_worker(repeat):
    c.authorize("native")
    assert repeat in c.REPEATS
    import numpy as np
    from scipy.io import wavfile
    import metrics as m
    artifact = c.read(c.OUT / "ARTIFACT-LOCK.json")
    libpath = artifact["bindings"]["native_h0"]
    destination = c.OUT / "renders" / "native" / repeat
    destination.mkdir(parents=True, exist_ok=False)
    # One CDLL/process; render_schedule constructs a fresh DSP for each arm.
    library = ctypes.CDLL(libpath)
    fn = library.render_schedule
    floats = np.ctypeslib.ndpointer(dtype=np.float32, flags="C_CONTIGUOUS")
    ints = np.ctypeslib.ndpointer(dtype=np.int32, flags="C_CONTIGUOUS")
    fn.argtypes = [ctypes.c_int, floats, floats, floats, ctypes.c_int,
                   ints, floats, ctypes.c_int, ctypes.c_double]
    fn.restype = ctypes.c_int
    input_values = m.load(c.OUT / "inputs" / "probe.wav")
    results = []
    for case in c.plans()["native"]["cases"]:
        values = np.full_like(input_values, np.nan)
        initial = np.ascontiguousarray(case["initial"], dtype=np.float32)
        frames = np.ascontiguousarray(case["event_frames"], dtype=np.int32)
        params = np.ascontiguousarray(case["event_values"], dtype=np.float32)
        status = fn(c.FRAMES, input_values, values, initial, 11, frames, params, c.BLOCK, float(c.RATE))
        if status != 0 or not np.isfinite(values).all():
            diagnostic = preserve_native_failure(repeat, case["name"], status, values)
            raise AssertionError(("Native status/finite guard failed", case["name"], status, str(diagnostic)))
        output = c.output("native", repeat, case["name"])
        output.parent.mkdir(exist_ok=False)
        wavfile.write(output, c.RATE, values)
        assert m.load(output).tobytes() == values.tobytes()
        results.append({"arm": case["name"], "status": status, "path": str(output),
                        "sha256": c.sha(output), "shape": [c.FRAMES, c.CHANNELS],
                        "fresh_DSP_instance": True})
    c.check()
    c.dump(c.OUT / f"WORKER-native-{repeat}.json", {
        "source_freeze_sha256": c.sha(c.OUT / "FROZEN-BEFORE.json"),
        "repeat": repeat, "fresh_process": True, "loaded_library": libpath,
        "library_sha256": c.sha(libpath), "fixed_arm_order": list(c.ARMS), "outputs": results})


def child(command, log):
    with log.open("x") as stream:
        try:
            result = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT,
                                    timeout=c.TIMEOUT_SECONDS, check=False)
            code, timed_out = result.returncode, False
        except subprocess.TimeoutExpired:
            code, timed_out = None, True
    attempt = {"command": command, "returncode": code, "timed_out": timed_out,
               "timeout_seconds": c.TIMEOUT_SECONDS, "log": str(log), "log_sha256": c.sha(log)}
    c.dump(log.with_suffix(".ATTEMPT.json"), attempt)
    assert code == 0 and not timed_out, attempt
    return attempt


def role_files(role):
    files = c.inventory(c.OUT / "renders" / role)
    for repeat in c.REPEATS:
        for suffix in (".log", ".ATTEMPT.json"):
            p = c.OUT / f"{role}-{repeat}{suffix}"
            files[str(p)] = c.sha(p)
        if role == "native":
            p = c.OUT / f"WORKER-native-{repeat}.json"
            files[str(p)] = c.sha(p)
    return files


def repeat_pairs(role):
    import metrics as m
    return [{"arm": arm, "raw": m.pair(m.load(c.output(role, "A", arm)),
                                      m.load(c.output(role, "B", arm)))} for arm in c.ARMS]


def native():
    c.authorize("native")
    authorization = c.authorization_snapshot("native")
    assert not (c.OUT / "renders" / "native").exists()
    attempts = []
    for repeat in c.REPEATS:
        command = [sys.executable, "-B", str(c.OUT / "run.py"), "_native-worker", "--repeat", repeat]
        attempts.append(child(command, c.OUT / f"native-{repeat}.log"))
    import metrics as m
    baseline = c.proposal()["original_record"]["cached_h0"]["path"]
    cached = m.load(baseline)
    cache_rows = [{"repeat": repeat,
                   "raw": m.pair(m.load(c.output("native", repeat, "original")), cached)}
                  for repeat in c.REPEATS]
    passed = all(row["raw"]["pooled_stereo"]["word_exact"] for row in cache_rows)
    write_receipt("native", authorization, passed, role_files("native"),
                  outputs=8, attempts=attempts, original_cache_comparisons=cache_rows,
                  native_A_B_descriptive_pairs=repeat_pairs("native"),
                  output_inventory=c.inventory(c.OUT / "renders" / "native"),
                  baseline_full_word_exact=passed)
    assert passed, "Native/cache G1 failed; dependent actual/reference stages blocked."


def metadata(role):
    import metrics as m
    ps = c.plans()[role]["cases"]
    artifact = c.read(c.OUT / "ARTIFACT-LOCK.json")
    bundle_key = "actual_h0_bundle" if role == "actual" else "reference_bundle"
    plugin_name, version = ("Fatstack", "0.2.9") if role == "actual" else ("SausageFattener", "1.4.1.0")
    public_ids = artifact["public_parameter_ids"][role]
    evidence = []
    for repeat in c.REPEATS:
        for case in ps:
            folder = c.output(role, repeat, case["name"]).parent
            path = folder / "manifest.json"
            manifest = c.read(path)
            assert Path(manifest["plugin"]).resolve() == Path(artifact["bindings"][bundle_key]).resolve()
            assert manifest["plugin_name"] == plugin_name and manifest["plugin_version"] == version
            assert manifest["host"] == "JUCE 8.0.12" and manifest["sample_rate"] == c.RATE
            assert manifest["buffer_size"] == c.BLOCK and manifest["warmup_cycles"] == 0
            assert manifest["latency_compensation"] is False
            c.same_parameters(manifest["normalized_parameters"], case["parameters"])
            assert len(manifest["automation_events"]) == 11
            for actual, planned in zip(manifest["automation_events"], case["events"]):
                assert actual["frame"] == planned["frame"]
                c.same_parameters(actual["parameters"], planned["parameters"])
            assert [str(p["id"]) for p in manifest["actual_parameters"]] == public_ids
            for name, expected in case["parameters"].items():
                hits = [p for p in manifest["actual_parameters"] if str(p["id"]) == name or p["name"] == name]
                assert len(hits) == 1 and c.word(hits[0]["normalized"]) == c.word(expected)
            if role == "actual":
                assert all(c.word(p["normalized"]) == c.word(0.0)
                           for p in manifest["actual_parameters"] if p["name"] in ("Bypass", "Program"))
            assert len(manifest["files"]) == 1
            item = manifest["files"][0]
            assert item["file"] == "probe.wav" and item["frames"] == c.FRAMES
            assert item["latency_samples"] == 0
            assert Path(item["input"]).resolve() == (c.OUT / "inputs" / "probe.wav").resolve()
            assert {p.name for p in folder.iterdir()} == {"probe.wav", "manifest.json"}
            values = m.load(folder / "probe.wav")
            # Host peak is a double serialization of the maximum finite Float32 magnitude.
            assert c.word(item["peak"]) == c.word(float(abs(values).max()))
            evidence.append({"repeat": repeat, "arm": case["name"], "manifest": str(path),
                             "sha256": c.sha(path), "all_checks_pass": True,
                             "readback_is_initial_only_not_per_event": True,
                             "latency0_report_is_not_a_measured_causal_onset": True})
    return evidence


def render(role):
    assert role in ("actual", "reference")
    c.authorize(role)
    authorization = c.authorization_snapshot(role)
    assert not (c.OUT / "renders" / role).exists()
    artifact = c.read(c.OUT / "ARTIFACT-LOCK.json")
    key = "actual_h0_bundle" if role == "actual" else "reference_bundle"
    attempts = []
    for repeat in c.REPEATS:
        command = ["/usr/bin/arch", "-arm64", artifact["bindings"]["host"],
                   "--plugin", artifact["bindings"][key],
                   "--input", str(c.OUT / "inputs"),
                   "--output", str(c.OUT / "renders" / role / repeat),
                   "--plan", str(c.OUT / f"{role}-plan.json"),
                   "--sample-rate", str(c.RATE), "--block-size", str(c.BLOCK)]
        # Warmup0 is the frozen host default; its CLI rejects an explicit value0.
        attempts.append(child(command, c.OUT / f"{role}-{repeat}.log"))
    meta = metadata(role)
    import metrics as m
    controls = []
    if role == "actual":
        for repeat in c.REPEATS:
            for arm in c.ARMS:
                raw = m.pair(m.load(c.output(role, repeat, arm)), m.load(c.output("native", repeat, arm)))
                controls.append({"repeat": repeat, "arm": arm, "raw": raw,
                                 "pass": raw["pooled_stereo"]["word_exact"]})
        passed = all(row["pass"] for row in controls)
        fields = {"all_eight_actual_native_parity": controls,
                  "all_eight_actual_native_full_word_exact": passed}
    else:
        repeated = repeat_pairs(role)
        cached = m.load(c.proposal()["original_record"]["cached_reference"]["path"])
        cache_rows = []
        for repeat in c.REPEATS:
            raw = m.pair(m.load(c.output(role, repeat, "original")), cached)
            cache_rows.append({"repeat": repeat, "raw": raw, "pass": m.reference_cache_pass(raw)})
        repeats_pass = all(row["raw"]["pooled_stereo"]["word_exact"] for row in repeated)
        cache_pass = all(row["pass"] for row in cache_rows)
        passed = repeats_pass and cache_pass
        fields = {"reference_A_B_word_comparisons": repeated, "all_four_reference_repeat_pairs_exact": repeats_pass,
                  "reference_original_cache_comparisons": cache_rows,
                  "both_reference_original_cache_maxdiff_at_most_1e_minus9": cache_pass}
    write_receipt(role, authorization, passed, role_files(role), outputs=8, attempts=attempts,
                  metadata=meta, output_inventory=c.inventory(c.OUT / "renders" / role),
                  A_B_descriptive_pairs=repeat_pairs(role), **fields)
    assert passed, f"{role} controls failed; raw receipt/outputs retained, no automatic retry."


def analyze():
    c.authorize("analyze")
    authorization = c.authorization_snapshot("analyze")
    import metrics as m
    input_values = m.load(c.OUT / "inputs" / "probe.wav")
    primary = []
    for repeat in c.REPEATS:
        for arm in c.ARMS:
            primary.append({"repeat": repeat, "arm": arm,
                            "raw": m.primary(m.load(c.output("actual", repeat, arm)),
                                             m.load(c.output("reference", repeat, arm)),
                                             input_values, c.source_arm(arm))})
    folder = c.OUT / "analysis"
    folder.mkdir(exist_ok=False)
    reference = c.verify_receipt("reference", require_pass=False)
    result = {**c.receipt_header("analyze", authorization), "primary_pairs": primary,
              "native_controls": c.verify_receipt("native"),
              "actual_controls": c.verify_receipt("actual"), "reference_controls": reference,
              "localization_controls_pass": reference["all_pass"],
              "interpretation": "Public-control intervention diagnostics only; no unique private-stage attribution or arm selection as fix.",
              "interpretation_limits": c.proposal()["interpretation_limits"],
              "full_original_N_frames_and_all_events_retained": True,
              "no_phase_epoch_coefficient_fit_or_correction": True,
              "raw_results_written_before_any_optional_charts": True}
    destination = folder / "RESULTS.json"
    c.dump(destination, result)
    # This runner has no chart step; raw RESULTS is the immutable first artifact.
    write_receipt("analyze", authorization, reference["all_pass"],
                  {str(destination): c.sha(destination)}, primary_pairs=8,
                  descriptive_results_preserved_when_reference_controls_fail=True,
                  raw_results_file=str(destination), raw_results_sha256=c.sha(destination), charts_run=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=(*c.STAGES, "_native-worker"))
    parser.add_argument("--repeat", choices=c.REPEATS)
    args = parser.parse_args()
    try:
        if args.stage == "_native-worker":
            assert args.repeat is not None
            native_worker(args.repeat)
        else:
            assert args.repeat is None
            {"synthetic": synthetic, "native": native,
             "actual": lambda: render("actual"), "reference": lambda: render("reference"),
             "analyze": analyze}[args.stage]()
    except Exception as error:
        failure(args.stage, error)
        raise
