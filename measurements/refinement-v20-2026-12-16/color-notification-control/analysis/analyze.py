"""Frozen all-pair Color analysis; no measurement, fitting or producer import."""
from pathlib import Path
import hashlib
import importlib.metadata
import io
import json
import math
import platform
import struct
import sys

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
CONTROL = OUT.parent
STUDY = CONTROL.parent / "color-notification-probe"
NP = WAV = None


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for part in iter(lambda: stream.read(1 << 20), b""):
            h.update(part)
    return h.hexdigest()


def dump(path, value):
    with Path(path).open("x") as stream:
        stream.write(json.dumps(value, indent=2, allow_nan=False)+"\n")


def verify(files):
    for path, digest in files.items():
        assert sha(path) == digest, path


def source_check():
    verify(read(OUT / "SOURCE-LOCK.json")["files"])
    b = read(OUT / "INPUT-BINDINGS.json")
    for pin in b["pins"].values():
        assert sha(pin["path"]) == pin["sha256"], pin["path"]
    for name in ("control_source_lock", "study_source_lock"):
        verify(read(b["pins"][name]["path"])["files"])
    for stage in ("native", "reference"):
        receipt = read(b["pins"][stage+"_receipt"]["path"])
        runtime = read(b["pins"][stage+"_runtime"]["path"])
        assert receipt["outputs"] == 24 and receipt["all_pass"] is True
        assert runtime["all_pass"] is True and runtime["call_error"] is None and runtime["post_error"] is None
        assert receipt["control_source_lock_sha256"] == b["pins"]["control_source_lock"]["sha256"]
        assert receipt["study_source_lock_sha256"] == b["pins"]["study_source_lock"]["sha256"]
        assert receipt["control_freeze_sha256"] == b["pins"]["control_freeze"]["sha256"]
        assert receipt["approved_host_admission"] == read(b["pins"]["control_freeze"]["path"])["approved_host_admission"]
    assert read(b["pins"]["reference_receipt"]["path"])["tiny_history_interpretation_guard_pass"] is True
    assert read(b["pins"]["tiny_guard"]["path"])["old_tiny_history_phenomenon_exactly_reproduced"] is True
    assert sha(b["pins"]["host_binary"]["path"]) == b["new_host_sha256"]
    return b


def runtime_check():
    p = read(STUDY / "REFERENCES.json")["python_runtime"]
    assert sha(p["path"]) == p["sha256"] and not sys.flags.optimize
    r = read(p["path"]); verify(r["files"])
    identity = {"executable": str(Path(sys.executable).resolve()), "version": sys.version,
        "machine": platform.machine(), "pointer_bits": struct.calcsize("P")*8,
        "numpy_version": importlib.metadata.version("numpy"), "scipy_version": importlib.metadata.version("scipy")}
    assert identity == r["identity"]
    for folder, expected in r["package_file_sets"].items():
        observed = sorted(str(f.resolve()) for f in Path(folder).rglob("*") if f.is_file()
                          and "__pycache__" not in f.parts and f.suffix != ".pyc")
        assert observed == expected
    return {"manifest_sha256": p["sha256"], "files_verified": len(r["files"]), "identity": identity}


def authorize():
    b = source_check(); frozen = read(OUT / "FROZEN-BEFORE.json"); go = read(OUT / "ROOT-GO-analysis.json")
    assert frozen["source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
    assert frozen["input_bindings_sha256"] == sha(OUT / "INPUT-BINDINGS.json")
    assert frozen["formulas_sha256"] == sha(OUT / "PLAN.json")
    assert go["stage"] == "analysis" and go["authorized"] is True
    assert go["source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
    assert go["source_freeze_sha256"] == sha(OUT / "FROZEN-BEFORE.json")
    assert go["input_bindings_sha256"] == sha(OUT / "INPUT-BINDINGS.json")
    assert go["Root_delegated_this_exact_analysis_in_task_message"] is True
    verify(b["data_files_declared_by_passed_receipts"])
    before = runtime_check()
    dump(OUT / "AUTHORIZATION.json", go)
    return b, before


def metric(a, b, begin, channel=None, frame_label="absolute_frame"):
    a = NP.ascontiguousarray(a); b = NP.ascontiguousarray(b)
    assert a.shape == b.shape and a.dtype == b.dtype and a.size and a.dtype in (NP.float32, NP.float64)
    assert NP.isfinite(a).all() and NP.isfinite(b).all()
    difference = a.astype(NP.float64)-b.astype(NP.float64)
    word_type = NP.uint32 if a.dtype == NP.float32 else NP.uint64
    au, bu = a.view(word_type), b.view(word_type)
    changed = NP.flatnonzero((au != bu).ravel(order="C"))
    first = None
    if len(changed):
        index = int(changed[0]); channels = a.shape[1] if a.ndim == 2 else 1
        first = {"word_index_in_scored_window": index, frame_label: begin+index//channels,
            "channel": index % channels if channel is None else channel,
            "a_word": f"0x{int(au.ravel(order='C')[index]):0{a.dtype.itemsize*2}x}",
            "b_word": f"0x{int(bu.ravel(order='C')[index]):0{b.dtype.itemsize*2}x}",
            "a_float_hex": float(a.ravel(order="C")[index]).hex(), "b_float_hex": float(b.ravel(order="C")[index]).hex()}
    return {"peak_FS": float(NP.max(NP.abs(difference))), "rms_FS": float(NP.sqrt(NP.mean(difference*difference))),
        "words": int(a.size), "equal_words": int(a.size-len(changed)), "word_exact": not bool(len(changed)),
        "first_differing_word": first}


def group(a, b, begin, frame_label="absolute_frame"):
    return {"stereo": metric(a, b, begin, frame_label=frame_label),
        "per_channel": [metric(a[:, ch], b[:, ch], begin, ch, frame_label) for ch in (0, 1)]}


def scores(a, b, case):
    return {"full": group(a, b, 0), "windows": {name: group(a[lo:hi], b[lo:hi], lo)
        for name, (lo, hi) in case["fixed_analysis_intervals"].items()}}


def path(role, case, repeat, variant):
    return STUDY / "renders" / role / case["history"] / Path(case["probe"]).stem / repeat / variant / case["probe"]


def load(file, case, pins):
    data = Path(file).read_bytes(); assert hashlib.sha256(data).hexdigest() == pins[str(file)]
    rate, values = WAV.read(io.BytesIO(data))
    assert rate == 96000 and values.dtype == NP.float32 and values.shape == (case["frames"], 2)
    assert NP.isfinite(values).all()
    return NP.ascontiguousarray(values)


def save_array(folder, name, values):
    p = folder / (name+".npy")
    with p.open("xb") as f:
        NP.save(f, values, allow_pickle=False)
    return {"path": str(p), "sha256": sha(p), "dtype": values.dtype.str, "shape": list(values.shape)}


def analyze(bindings):
    global NP, WAV
    import numpy as NP
    from scipy.io import wavfile as WAV
    cases = read(STUDY / "CASES.json")["cases"]; assert len(cases) == 6
    data = {}; primary = []; benchmarks = []; native_controls = []
    pins = bindings["data_files_declared_by_passed_receipts"]
    for case in cases:
        for repeat in ("A", "B"):
            arrays = {}
            for role in ("native", "reference"):
                for variant in ("original", "color_noop"):
                    values = load(path(role, case, repeat, variant), case, pins)
                    arrays[role, variant] = values
                    if role == "reference":
                        data[case["history"], case["probe"], repeat, variant] = values
            equal = bool(NP.array_equal(arrays["native", "original"].view(NP.uint32), arrays["native", "color_noop"].view(NP.uint32)))
            native_controls.append({"case": case["name"], "repeat": repeat, "native_variant_full_words_exact": equal})
            assert equal, "Native invariance control failed; interpretation held."
            primary.append({"case": case["name"], "repeat": repeat, "difference": "reference_color_noop minus reference_original",
                "scores": scores(arrays["reference", "color_noop"], arrays["reference", "original"], case)})
            benchmarks.append({"case": case["name"], "repeat": repeat, "difference": "native_H0 minus reference",
                "original": scores(arrays["native", "original"], arrays["reference", "original"], case),
                "color_noop": scores(arrays["native", "original"], arrays["reference", "color_noop"], case)})
    assert len(primary) == len(benchmarks) == len(native_controls) == 12
    pre_event_equal = all(r["scores"]["windows"]["pre_event"]["stereo"]["word_exact"] for r in primary)
    folder = OUT / "results"; folder.mkdir(exist_ok=False); derived = folder / "derived"; derived.mkdir()
    secondary = []; comparisons = []; indexed = {(c["history"], c["probe"]): c for c in cases}
    tiny = read(CONTROL / "tiny-history-guard/TINY-HISTORY-GUARD.json")
    for repeat in ("A", "B"):
        for sign in ("positive_full.wav", "negative_full.wav"):
            values = {}
            for variant in ("original", "color_noop"):
                for history in ("cold", "silent-first"):
                    case = indexed[history, sign]; start = case["onset"]-128
                    signal = data[history, sign, repeat, variant][start:].astype(NP.float64)
                    zero = data[history, "zero.wav", repeat, variant][start:].astype(NP.float64)
                    values[variant, history] = signal-zero
                    assert values[variant, history].shape == (16549, 2)
                values[variant, "DeltaD"] = values[variant, "silent-first"]-values[variant, "cold"]
                row = {"repeat": repeat, "sign": sign, "variant": variant, "relative_window": [-128, 16421],
                    "history_absolute_windows": {history: [indexed[history, sign]["onset"]-128, indexed[history, sign]["frames"]]
                        for history in ("cold", "silent-first")}, "arrays": {}}
                for node in ("cold", "silent-first", "DeltaD"):
                    value = values[variant, node]
                    name = "--".join((repeat, Path(sign).stem, variant, node))
                    row["arrays"][node] = save_array(derived, name, value)
                    row[node+"_stats_against_zero"] = group(value, NP.zeros_like(value), -128, "relative_to_pulse")
                secondary.append(row)
            old_guard = next(r for r in tiny["DeltaD_contrasts"] if r["repeat"] == repeat and r["probe"] == sign)
            guard_path = next(p for p in old_guard["files"] if p.endswith("--new-DeltaD-LEFT.npy"))
            assert sha(guard_path) == old_guard["files"][guard_path]
            guard_array = NP.load(guard_path, allow_pickle=False)
            assert NP.array_equal(values["original", "DeltaD"][:, 0].view(NP.uint64), guard_array.view(NP.uint64))
            comparisons.append({"repeat": repeat, "sign": sign,
                "no_op_minus_original_D_and_DeltaD": {node: group(values["color_noop", node], values["original", node], -128, "relative_to_pulse")
                    for node in ("cold", "silent-first", "DeltaD")},
                "original_LEFT_DeltaD_exact_passed_tiny_guard": True,
                "secondary_known_construction_only_not_replacement_primary": True})
    full_equal = all(r["scores"]["full"]["stereo"]["word_exact"] for r in primary)
    disposition = ("NULL_REJECT_ONLY_THIS_SAME_VALUE_COLOR_NOTIFICATION_SENSITIVE_HYPOTHESIS" if full_equal
        else "REFERENCE_VARIANTS_DIFFER_AFTER_IDENTICAL_PRE_EVENT_WORDS" if pre_event_equal
        else "HOLD_CAUSAL_ATTRIBUTION_PRE_EVENT_WORDS_DIFFER")
    result = {"primary_reference_pairs": primary, "native_H0_reference_benchmark_groups": benchmarks,
        "native_variant_controls": native_controls, "secondary_D_history_DeltaD": secondary,
        "secondary_variant_comparisons": comparisons, "all12_full_reference_variants_word_identical": full_equal,
        "all12_pre_event_words_identical": pre_event_equal, "causal_Color_notification_attribution_permitted": pre_event_equal and not full_equal,
        "disposition": disposition, "analysis_data_integrity_controls_pass": True,
        "all_required_analysis_controls_pass": pre_event_equal,
        "new_host_sha256": bindings["new_host_sha256"], "no_private_architecture_claim": True,
        "no_fit_shift_delay_normalization_retune_model_or_source_change": True}
    dump(folder / "RESULTS.json", result)
    text = f"{disposition}.\n\nAll12 complete reference variant pairs word-identical: {full_equal}. Pre-event words all identical: {pre_event_equal}.\n\n"
    text += "Every full/channel/pre-event/post-event/probe/tail score and first differing absolute frame is retained. All12 H0 groups score both references. Secondary D/history DeltaD arrays are lossless and never replace primary errors.\n\n"
    text += "A null rejects only this exact same-value notification-sensitive hypothesis. No private architecture, sonic identity or production change follows.\n"
    (folder / "REVIEW.md").write_text(text)
    return result


def main():
    bindings, before = authorize(); error = None; result = None
    try:
        result = analyze(bindings)
    except BaseException as exception:
        error = repr(exception)
        dump(OUT / "FAILURE.json", {"error": error, "partial_files": {str(p): sha(p) for p in sorted((OUT / "results").rglob("*")) if p.is_file()},
            "no_retry_retune_or_interpretation_on_control_failure": True})
        raise
    finally:
        after = None; post_error = None
        try:
            source_check(); verify(bindings["data_files_declared_by_passed_receipts"])
            after = runtime_check(); assert before == after
        except BaseException as exception:
            post_error = repr(exception)
        dump(OUT / "RUNTIME.json", {"before": before, "after": after, "call_error": error, "post_error": post_error,
            "source_lock_sha256": sha(OUT / "SOURCE-LOCK.json"), "all_pass": post_error is None})
        assert post_error is None, "Post-analysis binding/runtime control failed; interpretation held."
    dump(OUT / "COMPLETE.json", {"source_lock_sha256": sha(OUT / "SOURCE-LOCK.json"),
        "source_freeze_sha256": sha(OUT / "FROZEN-BEFORE.json"), "Root_GO_sha256": sha(OUT / "ROOT-GO-analysis.json"),
        "results_sha256": sha(OUT / "results/RESULTS.json"), "review_sha256": sha(OUT / "results/REVIEW.md"),
        "runtime_sha256": sha(OUT / "RUNTIME.json"),
        "all_required_analysis_controls_pass": result["all_required_analysis_controls_pass"],
        "all12_full_reference_variants_word_identical": result["all12_full_reference_variants_word_identical"],
        "disposition": result["disposition"]})
    print(result["disposition"], flush=True)


if __name__ == "__main__":
    main()
