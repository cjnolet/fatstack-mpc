#!/usr/bin/env python3
"""Existing-data V19 reducer. No cells, models, fits, renders or runtime edits."""
from pathlib import Path
import argparse
import hashlib
import importlib.metadata
import json
import math
import platform
import struct
import sys
import zipfile

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
PROBES = ("zero.wav", "positive_full.wav", "negative_full.wav", "positive_half.wav", "negative_half.wav")
HISTORIES = ("cold", "silent-first")
SCALARS = ("quarter", "eighth")
ROLES = ("actual_h0", "reference")
SUFFIX, ONSET, RESPONSE_END = 256421, 240000, 256384
PREFIX = {"cold": 0, "silent-first": 768000}
NP = None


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
    for name, digest in files.items():
        assert sha(name) == digest, name


def records():
    return read(OUT / "RECORDS-METADATA.json")["records"]


def word(value):
    return f"0x{struct.unpack('>I', struct.pack('>f', value))[0]:08x}"


def authorize(stage):
    assert stage in ("synthetic", "analyze") and not sys.flags.optimize
    lock = read(OUT / "SOURCE-LOCK.json")
    verify(lock["files"])
    verify(lock["metadata_source_pins"])
    dependency = lock["existing_python_runtime_manifest"]
    assert sha(dependency["path"]) == dependency["sha256"]
    runtime = read(dependency["path"])
    verify(runtime["files"])
    identity = runtime["identity"]
    assert str(Path(sys.executable).resolve()) == identity["executable"]
    assert sys.version == identity["version"] and platform.machine() == identity["machine"]
    assert struct.calcsize("P") * 8 == identity["pointer_bits"]
    assert importlib.metadata.version("numpy") == identity["numpy_version"]
    assert importlib.metadata.version("scipy") == identity["scipy_version"]
    freeze = read(OUT / "FROZEN-BEFORE.json")
    assert freeze["source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
    review = freeze["independent_source_review"]
    assert sha(review["path"]) == review["sha256"]
    reviewed = read(review["path"])
    assert reviewed["all_required_source_controls_pass"] is True
    assert reviewed["source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
    go = read(OUT / f"ROOT-GO-{stage}.json")
    assert go["stage"] == stage and go["authorized"] is True
    assert go["source_freeze_sha256"] == sha(OUT / "FROZEN-BEFORE.json")
    assert go["source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
    assert go["independent_source_review"] == review
    if stage == "analyze":
        assert go["synthetic_results_sha256"] == sha(OUT / "SYNTHETIC-RESULTS.json")
        result = read(OUT / "SYNTHETIC-RESULTS.json")
        assert result["all_pass"] is True
        assert result["source_freeze_sha256"] == sha(OUT / "FROZEN-BEFORE.json")
        assert result["source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
    with (OUT / f"AUTHORIZATION-{stage}.json").open("xb") as stream:
        stream.write((OUT / f"ROOT-GO-{stage}.json").read_bytes())


def header():
    return {"source_freeze_sha256": sha(OUT / "FROZEN-BEFORE.json"),
            "source_lock_sha256": sha(OUT / "SOURCE-LOCK.json")}


def rms(a):
    a = a.astype(NP.float64)
    return float(NP.sqrt(NP.mean(a * a)))


def db(value):
    return {"value": 20 * math.log10(value) if value else None,
            "undefined_reason": None if value else "zero_linear_value"}


def describe(a):
    assert a.size and NP.isfinite(a).all()
    return {"sample_words": int(a.size), "max_abs_FS": float(NP.max(NP.abs(a))),
            "RMS_FS": rms(a), "mean_signed_FS": float(NP.mean(a.astype(NP.float64))),
            "numeric_nonzero_count": int(NP.count_nonzero(a)),
            "RMS_dBFS": db(rms(a)), "peak_dBFS": db(float(NP.max(NP.abs(a))))}


def raw_pair(a, b, x, begin, end):
    a, b, x = a[begin:end], b[begin:end], x[begin:end]
    assert a.shape == b.shape == x.shape and len(a)
    error = a.astype(NP.float64) - b.astype(NP.float64)
    au, bu = a.view(NP.uint32), b.view(NP.uint32)
    def score(aa, bb, xx, ee, uu, vv):
        rr, er = rms(bb), rms(ee)
        return {"error": describe(ee), "actual_h0": describe(aa), "reference": describe(bb),
                "input": describe(xx), "word_exact": bool(NP.array_equal(uu, vv)),
                "different_uint32_words": int(NP.count_nonzero(uu != vv)),
                "signed_zero_only_mismatches": int(NP.count_nonzero((uu != vv) & (aa == 0) & (bb == 0))),
                "count_abs_error_above_original_1e_minus6": int(NP.count_nonzero(NP.abs(ee) > 1e-6)),
                "passes_original_1e_minus6_max_criterion": float(NP.max(NP.abs(ee))) <= 1e-6,
                "relative_RMS": er / rr if rr else None,
                "relative_RMS_dB": db(er / rr) if rr else {"value": None, "undefined_reason": "zero_reference_RMS"},
                "relative_RMS_undefined_reason": None if rr else "zero_reference_RMS"}
    def at(flat):
        n, ch = map(int, NP.unravel_index(flat, error.shape))
        return {"absolute_frame": begin+n, "channel": ch, "signed_error_FS": float(error[n, ch]),
                "input_word": word(x[n, ch]), "actual_h0_word": word(a[n, ch]),
                "reference_word": word(b[n, ch]), "input_FS": float(x[n, ch]),
                "actual_h0_FS": float(a[n, ch]), "reference_FS": float(b[n, ch])}
    different = NP.flatnonzero(au != bu)
    return {"begin": begin, "end": end, "pooled_stereo": score(a, b, x, error, au, bu),
            "per_channel": [score(a[:, ch], b[:, ch], x[:, ch], error[:, ch], au[:, ch], bu[:, ch]) for ch in range(2)],
            "first_word_mismatch": at(int(different[0])) if len(different) else None,
            "first_maximum_error": at(int(NP.argmax(NP.abs(error))))}


def contrasts(cold, silent):
    # All source arrays are public Float32 values lifted to Float64 beforehand.
    groups = {"cold": cold, "silent-first": silent}
    result = {"background_B": silent["zero.wav"] - cold["zero.wav"]}
    for probe in PROBES:
        result["raw_history_T/" + probe] = silent[probe] - cold[probe]
    ds = {}
    for history, values in groups.items():
        d = {p: values[p] - values["zero.wav"] for p in PROBES[1:]}
        ds[history] = d
        for probe in PROBES[1:]:
            result[history + "/D/" + probe] = d[probe]
        odd_full = (values["positive_full.wav"] - values["negative_full.wav"]) / 2
        odd_half = (values["positive_half.wav"] - values["negative_half.wav"]) / 2
        for name, value in {
            "odd_full": odd_full, "odd_half": odd_half,
            "even_full": (values["positive_full.wav"] + values["negative_full.wav"]) / 2 - values["zero.wav"],
            "even_half": (values["positive_half.wav"] + values["negative_half.wav"]) / 2 - values["zero.wav"],
            "positive_level_closure": d["positive_full.wav"] - 2*d["positive_half.wav"],
            "negative_level_closure": d["negative_full.wav"] - 2*d["negative_half.wav"],
            "odd_level_closure": odd_full - 2*odd_half}.items():
            result[history + "/" + name] = value
    for probe in PROBES[1:]:
        delta = ds["silent-first"][probe] - ds["cold"][probe]
        result["history_delta_D/" + probe] = delta
        # A descriptive floating-evaluation witness, never a new pass threshold.
        result["decomposition_rounding_residual/" + probe] = (
            result["raw_history_T/" + probe] - result["background_B"]) - delta
    return result


def synthetic():
    authorize("synthetic")
    global NP
    import numpy as NP
    z = NP.zeros((8, 2), NP.float32)
    pulse = z.copy(); pulse[4, 1] = 1
    signed = z.copy(); signed[2, 1] = -0.0
    scored = raw_pair(signed, z, z, 0, 8)["pooled_stereo"]
    r = raw_pair(pulse, z, z, 0, 8)
    values = {p: NP.zeros((8, 2), NP.float64) for p in PROBES}
    for p, amplitude in zip(PROBES, (0, 1, -1, .5, -.5)):
        values[p][4, 1] = amplitude
    shifted = {p: a + .25 for p, a in values.items()}
    d = contrasts(values, shifted)
    changed = {p: a.copy() for p, a in shifted.items()}
    changed["positive_full.wav"][7, 1] += .125
    changed_d = contrasts(values, changed)
    checks = {
        "signed_zero_not_word_equal": not scored["word_exact"] and scored["signed_zero_only_mismatches"] == 1,
        "numeric_signed_zero_is_zero": scored["error"]["numeric_nonzero_count"] == 0,
        "full_stereo_RMS_denominator": r["pooled_stereo"]["error"]["RMS_FS"] == .25,
        "peak_witness_preserves_channel_position": r["first_maximum_error"]["absolute_frame"] == 4 and r["first_maximum_error"]["channel"] == 1,
        "background_change_does_not_change_D_fixture": all(not NP.any(d["history_delta_D/"+p]) for p in PROBES[1:]),
        "known_signed_half_closure_fixture": all(not NP.any(a) for name, a in d.items() if "closure" in name),
        "late_response_difference_retained": bool(changed_d["history_delta_D/positive_full.wav"][7, 1] == .125),
        "zero_dB_is_explicit": db(0) == {"value": None, "undefined_reason": "zero_linear_value"},
        "metadata_counts": len(records()) == 20 and len({r["input"]["path"] for r in records()}) == 10}
    dump(OUT / "SYNTHETIC-RESULTS.json", {**header(), "checks": checks, "all_pass": all(checks.values()),
         "no_input_output_WAV_read_or_new_DSP_audio": True, "no_cell_arithmetic_or_model": True})
    assert all(checks.values())


def analyze():
    authorize("analyze")
    global NP
    import numpy as NP
    from scipy.io import wavfile
    rs = records()
    audio_pins = {}
    for r in rs:
        for role in ("input", *ROLES):
            audio_pins[r[role]["path"]] = r[role]["declared_sha256"]
    verify(audio_pins)  # All opaque hashes before the first sample decode.
    inputs, output = {}, {}
    def load(path, frames):
        rate, a = wavfile.read(path)
        assert rate == 96000 and a.dtype == NP.float32 and a.shape == (frames, 2)
        assert NP.isfinite(a).all(), path
        return NP.ascontiguousarray(a)
    for r in rs:
        name = r["input"]["path"]
        if name not in inputs:
            inputs[name] = load(name, r["frames"])
        for role in ROLES:
            output[role, r["history"], r["scalar"], r["probe"]] = load(r[role]["path"], r["frames"])
    lookup = {(r["history"], r["scalar"], r["probe"]): r for r in rs}
    control_rows, primary = [], []
    for r in rs:
        history, scalar, probe = r["history"], r["scalar"], r["probe"]
        x = inputs[r["input"]["path"]]
        cold_input = inputs[lookup["cold", scalar, probe]["input"]["path"]]
        zero_input = inputs[lookup[history, scalar, "zero.wav"]["input"]["path"]]
        amplitude = {"zero.wav": 0., "positive_full.wav": 2.**-17, "negative_full.wav": -2.**-17,
                     "positive_half.wav": 2.**-18, "negative_half.wav": -2.**-18}[probe]
        nonzero = NP.flatnonzero(x[:, 0])
        expected = [] if not amplitude else [r["onset"]]
        controls = {"input_suffix_words_exact": x[PREFIX[history]:].tobytes() == cold_input.tobytes(),
                    "input_right_invariant": x[:, 1].tobytes() == zero_input[:, 1].tobytes(),
                    "input_left_exact_declared_pulse": nonzero.tolist() == expected and (not amplitude or word(x[r["onset"], 0]) == word(amplitude))}
        for role in ROLES:
            a = output[role, history, scalar, probe]
            z = output[role, history, scalar, "zero.wav"]
            controls[role + "_preonset_words_exact_to_zero"] = a[:r["onset"]].tobytes() == z[:r["onset"]].tobytes()
            controls[role + "_complete_right_words_exact_to_zero"] = a[:, 1].tobytes() == z[:, 1].tobytes()
        control_rows.append({"key": r["key"], "checks": controls, "all_pass": all(controls.values())})
        a, b = (output[role, history, scalar, probe] for role in ROLES)
        prefix = PREFIX[history]
        partitions = [("prime", prefix, prefix+24000), ("postprime_before_noop", prefix+24000, prefix+168000),
                      ("noop_to_pulse", prefix+168000, prefix+ONSET),
                      ("original_probe_response", prefix+ONSET, prefix+RESPONSE_END),
                      ("extra_tail", prefix+RESPONSE_END, r["frames"]),
                      ("declared_complete_suffix", prefix, r["frames"])]
        if prefix:
            partitions.append(("stored_silent_prefix", 0, prefix))
        primary.append({"key": r["key"], "full": raw_pair(a, b, x, 0, r["frames"]),
                        "fixed_windows": {name: raw_pair(a, b, x, lo, hi) for name, lo, hi in partitions},
                        "cold_empty_prefix_status": "empty_by_design" if not prefix else None})
    folder = OUT / "analysis"; folder.mkdir(exist_ok=False)
    passed = all(row["all_pass"] for row in control_rows)
    # Original full primary accuracy is committed before diagnostic derivation.
    dump(folder / "RESULTS.json", {**header(), "primary_pairs": primary, "controls": control_rows,
         "all_localization_controls_pass": passed, "full_raw_failures_remain_failures": True,
         "diagnostics_are_separate_not_corrections": True, "no_charts_cells_models_or_fit": True})
    diagnostics, first_words = [], []
    partitions = [("complete_suffix", 0, SUFFIX), ("prime", 0, 24000),
                  ("postprime_before_noop", 24000, 168000), ("noop_to_pulse", 168000, ONSET),
                  ("original_probe_response", ONSET, RESPONSE_END), ("extra_tail", RESPONSE_END, SUFFIX)]
    archive_path = folder / "LOCAL-CONTRASTS.zip"
    with zipfile.ZipFile(archive_path, "x", compression=zipfile.ZIP_DEFLATED) as archive:
        for role in ROLES:
            for scalar in SCALARS:
                original = {h: {p: output[role, h, scalar, p][PREFIX[h]:] for p in PROBES} for h in HISTORIES}
                lifted = {h: {p: a.astype(NP.float64) for p, a in values.items()} for h, values in original.items()}
                for history in HISTORIES:
                    first_words.append({"role": role, "scalar": scalar, "history": history,
                        "relative_suffix_frame": ONSET, "absolute_frame": PREFIX[history]+ONSET,
                        "input_probes": {p: {"uint32_words": [word(v) for v in inputs[lookup[history, scalar, p]["input"]["path"]][PREFIX[history]+ONSET]],
                                             "values_FS": [float(v) for v in inputs[lookup[history, scalar, p]["input"]["path"]][PREFIX[history]+ONSET]]} for p in PROBES},
                        "probes": {p: {"uint32_words": [word(v) for v in a[ONSET]],
                                        "values_FS": [float(v) for v in a[ONSET]]} for p, a in original[history].items()}})
                for name, values in contrasts(lifted["cold"], lifted["silent-first"]).items():
                    windows = {}
                    for window, lo, hi in partitions:
                        a = values[lo:hi]
                        n, ch = map(int, NP.unravel_index(NP.argmax(NP.abs(a)), a.shape)); n += lo
                        first = NP.flatnonzero(a)
                        if len(first):
                            first_n, first_ch = map(int, NP.unravel_index(int(first[0]), a.shape)); first_n += lo
                            first_coordinate = {"relative_suffix_frame": first_n, "channel": first_ch,
                                "cold_original_frame": first_n, "silent_original_frame": 768000+first_n,
                                "derived_signed_value_FS": float(values[first_n, first_ch])}
                        else:
                            first_coordinate = None
                        windows[window] = {"begin_relative_suffix": lo, "end_relative_suffix": hi,
                            "pooled_stereo": describe(a), "per_channel": [describe(a[:, k]) for k in range(2)],
                            "first_nonzero_flat_offset": int(first[0]) if len(first) else None,
                            "first_nonzero_coordinate": first_coordinate,
                            "first_peak": {"relative_suffix_frame": n, "channel": ch,
                                "cold_original_frame": n, "silent_original_frame": 768000+n,
                                "derived_signed_value_FS": float(values[n, ch]),
                                "source_words": {h: {p: [word(v) for v in z[n]] for p, z in q.items()} for h, q in original.items()}}}
                    diagnostics.append({"role": role, "scalar": scalar, "contrast": name, "windows": windows})
                    with archive.open(f"{role}/{scalar}/{name}.npy", "w") as stream:
                        NP.save(stream, NP.ascontiguousarray(values[ONSET:]), allow_pickle=False)
    verify(audio_pins)
    dump(folder / "DIAGNOSTICS.json", {**header(), "contrasts": diagnostics, "onset_first_words": first_words,
         "all_localization_controls_pass": passed, "interpretation_eligible": passed,
         "interpretation": "Descriptive stored public contrasts only. Rounding/state/forcing/lifecycle mechanisms remain conditional or inconclusive; no exact-cell/private-model decision.",
         "lossless_local_Float64_arrays": {"path": str(archive_path), "sha256": sha(archive_path),
             "begin_relative_suffix": ONSET, "end_relative_suffix": SUFFIX, "shape_each": [16421, 2]},
         "no_Gain_or_amplitude_normalization_floor_correction_new_tolerance_or_fit": True})
    dump(folder / "COMPLETE.json", {**header(), "raw_primary_results_sha256": sha(folder / "RESULTS.json"),
         "diagnostics_sha256": sha(folder / "DIAGNOSTICS.json"), "local_archive_sha256": sha(archive_path),
         "all_localization_controls_pass": passed, "failed_controls_and_full_raw_records_preserved": True,
         "no_new_audio_render_or_runtime_change": True})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(); parser.add_argument("stage", choices=("synthetic", "analyze"))
    args = parser.parse_args()
    try:
        {"synthetic": synthetic, "analyze": analyze}[args.stage]()
    except Exception as error:
        failure = OUT / f"FAILURE-{args.stage}.json"
        if not failure.exists():
            dump(failure, {"error": repr(error), "partial_artifacts_preserved": True,
                           "no_retry_tolerance_change_or_audio_correction": True})
        raise
