"""Bounded replay of the exact admitted eight-arm V19 union; no model changes."""
from pathlib import Path
import argparse
import ast
import hashlib
import json
import subprocess
import sys

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
V20 = OUT.parent
PYTHON = "/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python"
FRAMES, RATE, BLOCK = 639674, 44100, 128


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for data in iter(lambda: stream.read(1 << 20), b""):
            h.update(data)
    return h.hexdigest()


def dump(path, value):
    with Path(path).open("x") as stream:
        stream.write(json.dumps(value, indent=2, allow_nan=False) + "\n")


def verify(files):
    for path, digest in files.items():
        assert sha(path) == digest, path


def prepare():
    assert not (OUT / "SOURCE-FROZEN.json").exists() and not (OUT / "renders").exists()
    sources = {str(Path(__file__).resolve()): sha(__file__)}
    sources[str(OUT / "actual.py")] = sha(OUT / "actual.py")
    def metadata(path):
        sources[str(path)] = sha(path)
        return read(path)
    trace = metadata(V20 / "owned-startup-trace/TRACE-PLAN.json")
    trace_proof = metadata(V20 / "owned-startup-trace/RECEIPT-render.json")
    assert trace_proof["all_pass"] is True and trace_proof["records_ON"] == trace_proof["controls_OFF"] == 16
    assert trace_proof["all16_trace_ON_fullrecord_cache_words_exact"] is True
    assert trace_proof["all16_trace_OFF_fullrecord_cache_words_exact"] is True
    cases = trace["cases"]
    names = [c["name"] for c in cases]
    assert names == ["original", "color_held_0", "gain_held_0dB", "fatness_held_0", "fatness_color_held", "fatness_gain_held", "color_gain_held", "all_controls_held"]
    assert len(cases) == 8 and trace["frames"] == FRAMES and trace["rate"] == RATE and trace["block"] == BLOCK
    factor = OUT.parents[1] / "refinement-v19-2026-12-16/automation-factorial"
    factor_refs = metadata(factor / "REFERENCES.json")
    inp = factor_refs["input_file"]
    records, actual_cases, native_cases, pins, proofs = [], [], [], {inp["path"]: inp["sha256"]}, {}
    for case in cases:
        parent = Path(case["source_plan"]).parent
        assert sha(case["source_plan"]) == case["source_plan_sha256"]
        plan = metadata(parent / "native-plan.json")
        actual_plan = metadata(parent / "actual-plan.json")
        n = next(c for c in plan["cases"] if c["name"] == case["name"])
        a = next(c for c in actual_plan["cases"] if c["name"] == case["name"])
        assert all(n[k] == case[k] for k in ("name", "initial", "event_frames", "event_values"))
        assert len(n["event_frames"]) == len(n["event_values"]) == 11
        native_cases.append(n)
        actual_cases.append(a)
        receipts = {role: metadata(parent / ("RECEIPT-" + role + ".json")) for role in ("native", "actual", "reference")}
        assert all(r["all_pass"] is True for r in receipts.values())
        actual_key = "all_eight_actual_native_full_word_exact" if receipts["actual"]["outputs"] == 8 else "all_ten_actual_native_full_word_exact"
        assert receipts["actual"][actual_key] is True
        proofs[str(parent)] = {"native_actual_full_word_proof_adopted": True, "source_receipt": str(parent / "RECEIPT-actual.json"), "sha256": sha(parent / "RECEIPT-actual.json")}
        for repeat in ("A", "B"):
            files = {}
            for role in ("native", "actual", "reference"):
                path = parent / "renders" / role / repeat / case["name"] / "probe.wav"
                digest = receipts[role]["files"][str(path)]
                files[role] = {"path": str(path), "sha256": digest}
                pins[str(path)] = digest
            assert files["native"] == case["cache_by_repeat"][repeat]
            records.append({"arm": case["name"], "repeat": repeat, "key": repeat + "/" + case["name"],
                "original_context": str(parent), "files": files})
    dump(OUT / "native-plan.json", {"cases": native_cases})
    dump(OUT / "actual-plan.json", {"cases": actual_cases})
    compile_path = V20 / "control-wake-recovery/COMPILE-control-wake-recovery.json"
    compiled = metadata(compile_path)
    assert compiled["source_sha256"] == sha(compiled["source_file"]) == "677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6"
    assert compiled["returncode"] == 0
    sources[compiled["source_file"]] = compiled["source_sha256"]
    sources[compiled["bridge_file"]] = compiled["bridge_sha256"]
    host = metadata(V20 / "control-wake-recovery-artifacts-attempt2/HOST-BUILD.json")
    actual = metadata(V20 / "control-wake-recovery-actual-check/CANDIDATE-BINDING.json")
    assert host["returncode"] == 0 and actual["build_succeeded"] is True
    pure = (V20 / "control-wake-recovery/shared_metrics.py").read_text()
    metric = next(ast.get_source_segment(pure, n) for n in ast.parse(pure).body if isinstance(n, ast.FunctionDef) and n.name == "metric")
    with (OUT / "metrics.py").open("x") as stream:
        stream.write('"""Unchanged accepted complete raw metric."""\nimport math\nimport numpy as np\n\n' + metric + "\n")
    protocol = {"records": 16, "case_order": names, "frames": FRAMES, "rate": RATE, "block": BLOCK, "warmup_cycles": 0,
        "input": inp, "Root_scope": "Explicit additional eight-arm guard authorization; no new reference/model/build/canonical edit.",
        "literal_factorial_five_arms_plus_three_localization_single_holds": True,
        "adopted_H0_proofs": proofs, "owned_trace_full_H0_cache_proof": {"path": str(V20 / "owned-startup-trace/RECEIPT-render.json"), "sha256": sha(V20 / "owned-startup-trace/RECEIPT-render.json")},
        "all16_strict_complete_peak_RMS_nonregression_and_no_1e_minus6_peak_pass_loss": True,
        "all_eight_A_B_native_pairs_word_exact": True, "actual_all16_word_parity_only_if_native_scientific_guard_passes": True,
        "no_subset_rescue_retest_threshold_relaxation_alignment_or_normalization": True,
        "reference_cached_contexts_retained_per_record_no_reference_process": True,
        "native_library": {"path": compiled["library_file"], "sha256": compiled["library_sha256"]},
        "current_host": {"path": host["host"], "sha256": host["host_sha256"]}, "actual_H2": actual}
    dump(OUT / "EXPECTED-16.json", {"records": records, "data_pins": pins})
    dump(OUT / "PROTOCOL.json", protocol)
    sources.update({str(OUT / name): sha(OUT / name) for name in ("native-plan.json", "actual-plan.json", "metrics.py", "EXPECTED-16.json", "PROTOCOL.json")})
    dump(OUT / "SOURCE-FROZEN.json", {"files": sources, "before_any_H2_render_or_data_decode": True,
        "explicit_Root_authorization_received": True, "no_new_reference_or_model": True})
    print("Frozen", sha(OUT / "SOURCE-FROZEN.json"), "16 admitted records", flush=True)


def check(data=False, actual=False):
    verify(read(OUT / "SOURCE-FROZEN.json")["files"])
    p = read(OUT / "PROTOCOL.json")
    assert str(Path(sys.executable).resolve()) == str(Path(PYTHON).resolve()) and not sys.flags.optimize
    assert sha(p["native_library"]["path"]) == p["native_library"]["sha256"]
    if actual:
        assert sha(p["current_host"]["path"]) == p["current_host"]["sha256"]
        verify(p["actual_H2"]["bundle_files"])
    if data:
        verify(read(OUT / "EXPECTED-16.json")["data_pins"])
    return p


def worker(repeat):
    p = check(data=True)
    import ctypes
    import numpy as np
    from scipy.io import wavfile
    rate, x = wavfile.read(p["input"]["path"])
    assert rate == RATE and x.dtype == np.float32 and x.shape == (FRAMES, 2) and np.isfinite(x).all()
    x = np.ascontiguousarray(x)
    before = hashlib.sha256(x.tobytes()).hexdigest()
    root = OUT / "renders/native" / repeat
    root.mkdir(parents=True, exist_ok=False)
    buffers = {}
    for case in read(OUT / "native-plan.json")["cases"]:
        path = root / (case["name"] + ".npy")
        buffer = np.lib.format.open_memmap(path, mode="w+", dtype=np.float32, shape=x.shape)
        buffer[:] = np.nan
        buffer.flush()
        buffers[case["name"]] = buffer
    lib = ctypes.CDLL(p["native_library"]["path"])
    fn = lib.render_schedule
    floats = np.ctypeslib.ndpointer(dtype=np.float32, flags="C_CONTIGUOUS")
    ints = np.ctypeslib.ndpointer(dtype=np.int32, flags="C_CONTIGUOUS")
    fn.argtypes = [ctypes.c_int, floats, floats, floats, ctypes.c_int, ints, floats, ctypes.c_int, ctypes.c_double]
    fn.restype = ctypes.c_int
    rows = []
    for case in read(OUT / "native-plan.json")["cases"]:
        out = buffers[case["name"]]
        initial = np.ascontiguousarray(case["initial"], np.float32)
        frames = np.ascontiguousarray(case["event_frames"], np.int32)
        values = np.ascontiguousarray(case["event_values"], np.float32)
        status = None
        error = None
        try:
            status = fn(FRAMES, x, out, initial, 11, frames, values, BLOCK, float(RATE))
        except BaseException as caught:
            error = repr(caught)
        finally:
            out.flush()
        row = {"arm": case["name"], "status": status, "error": error, "finite": bool(np.isfinite(out).all()),
               "output": str(root / (case["name"] + ".npy")), "output_sha256": sha(root / (case["name"] + ".npy")),
               "raw_sha256": hashlib.sha256(out.tobytes()).hexdigest(), "buffer_retained_before_guards": True}
        dump(root / (case["name"] + "-RETURN.json"), row)
        rows.append(row)
        assert status == 0 and error is None and row["finite"], row
    assert hashlib.sha256(x.tobytes()).hexdigest() == before
    check(data=True)
    dump(root / "WORKER.json", {"repeat": repeat, "case_order": p["case_order"], "rows": rows,
        "source_freeze_sha256": sha(OUT / "SOURCE-FROZEN.json"), "input_words_unchanged": True})


def run_native():
    p = check(data=True)
    attempts = []
    for repeat in ("A", "B"):
        command = [PYTHON, "-B", str(Path(__file__).resolve()), "worker", "--repeat", repeat]
        log = OUT / ("native-" + repeat + ".log")
        code = error = None
        try:
            with log.open("x") as stream:
                code = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, timeout=1200).returncode
        except BaseException as caught:
            error = repr(caught)
        finally:
            attempt = {"command": command, "returncode": code, "error": error, "log_sha256": sha(log), "all_partial_outputs_preserved_no_retry": True}
            dump(OUT / ("native-" + repeat + "-ATTEMPT.json"), attempt)
            attempts.append(attempt)
        assert code == 0 and error is None, attempt
    import numpy as np
    from scipy.io import wavfile
    import metrics as m
    rows = []
    for record in read(OUT / "EXPECTED-16.json")["records"]:
        arrays = {}
        for role, binding in record["files"].items():
            rate, values = wavfile.read(binding["path"])
            assert rate == RATE and values.dtype == np.float32 and values.shape == (FRAMES, 2) and np.isfinite(values).all()
            arrays[role] = values
        candidate = np.load(OUT / "renders/native" / record["repeat"] / (record["arm"] + ".npy"), mmap_mode="r", allow_pickle=False)
        assert candidate.shape == (FRAMES, 2) and candidate.dtype == np.float32 and np.isfinite(candidate).all()
        old, new = m.metric(arrays["native"], arrays["reference"]), m.metric(candidate, arrays["reference"])
        rows.append({**record, "before": old, "after": new,
            "accepted_actual_native_H0_cache_words_exact": bool(np.array_equal(arrays["actual"].view(np.uint32), arrays["native"].view(np.uint32))),
            "strict_peak_regression": new["peak_FS"] > old["peak_FS"], "strict_RMS_regression": new["rms_FS"] > old["rms_FS"],
            "lost_1e_minus6_peak_pass": old["peak_pass"] and not new["peak_pass"],
            "candidate_full_words_equal_H0": bool(np.array_equal(candidate.view(np.uint32), arrays["native"].view(np.uint32)))})
    pairs = []
    for name in p["case_order"]:
        a, b = [np.load(OUT / "renders/native" / repeat / (name + ".npy"), mmap_mode="r", allow_pickle=False) for repeat in ("A", "B")]
        pairs.append({"arm": name, "complete_words_exact": bool(np.array_equal(a.view(np.uint32), b.view(np.uint32)))})
    gates = {"all16_strict_complete_peak_nonregression": all(not r["strict_peak_regression"] for r in rows),
        "all16_strict_complete_RMS_nonregression": all(not r["strict_RMS_regression"] for r in rows),
        "all16_no_peak_pass_loss": all(not r["lost_1e_minus6_peak_pass"] for r in rows),
        "all16_accepted_H0_actual_native_cache_words_exact": all(r["accepted_actual_native_H0_cache_words_exact"] for r in rows),
        "all8_native_A_B_pairs_word_exact": all(r["complete_words_exact"] for r in pairs)}
    check(data=True)
    dump(OUT / "NATIVE-RESULTS.json", {"source_freeze_sha256": sha(OUT / "SOURCE-FROZEN.json"),
        "rows": rows, "A_B_pairs": pairs, "gates": gates, "all_pass": all(gates.values()), "attempts": attempts,
        "all16_complete_stereo_records_and_failures_retained": True, "no_new_reference_or_source_model_change": True})
    print(json.dumps({"gates": gates, "all_pass": all(gates.values()), "results_sha256": sha(OUT / "NATIVE-RESULTS.json")}, indent=2), flush=True)
    if not all(gates.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("prepare", "worker", "native"))
    parser.add_argument("--repeat", choices=("A", "B"))
    args = parser.parse_args()
    if args.stage == "prepare":
        prepare()
    elif args.stage == "worker":
        assert args.repeat
        worker(args.repeat)
    else:
        run_native()
