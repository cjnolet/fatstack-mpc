#!/usr/bin/env python3
"""Independent ALL930 PCM/field/gate audit. Never imports producer code."""
from pathlib import Path
import argparse
import csv
import gzip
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
SRC = OUT.parent / "sleep-target-snap"
BASE = OUT.parents[2]
FIELDS = ("suite", "kind", "family", "rate", "history", "block", "scalar")
COUNTS = {"benchmark822": 822, "color24": 24, "color_eq84": 84}
PICTURED = "main-r44100-delayed/automation_jumps/probe.wav"
WORDS = 1310264056
NP = None
WAV = None
AUTH_CONTEXT = None
ARTIFACTS = {
    "source_freeze": SRC / "SOURCE-FROZEN.json",
    "frozen_before": SRC / "FROZEN-BEFORE.json",
    "baseline_adoption": SRC / "BASELINE-ADOPTION.json",
    "refactor_proof": SRC / "REFACTOR-PARITY.json",
    "refactor_outputs": SRC / "REFACTOR-OUTPUTS.json",
    "candidate_outputs": SRC / "CANDIDATE-OUTPUTS.json",
    "raw_results": SRC / "RAW-RESULTS.json",
    "refactor_compile": SRC / "COMPILE-refactor.json",
    "candidate_compile": SRC / "COMPILE-sleep-target-snap.json",
    "closed_baseline_proof": BASE / "measurements/refinement-v15-2026-12-16/broad-checks/BASELINE-PARITY.json",
}


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    value = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            value.update(block)
    return value.hexdigest()


def dump(path, value):
    serialized = json.dumps(value, indent=2, allow_nan=False) + "\n"
    with Path(path).open("x") as stream:
        stream.write(serialized)


def same(a, b):
    if type(a) is bool or type(b) is bool:
        return type(a) is type(b) and a == b
    if type(a) is float or type(b) is float:
        return type(a) in (int, float) and type(b) in (int, float) and float(a).hex() == float(b).hex()
    return a == b


def differences(actual, expected, path, result):
    if isinstance(expected, dict):
        if not isinstance(actual, dict) or set(actual) != set(expected):
            result.append({"field": path, "actual_keys": list(actual) if isinstance(actual, dict) else None,
                           "expected_keys": list(expected)})
        if isinstance(actual, dict):
            for key in sorted(expected.keys() & actual.keys()):
                differences(actual[key], expected[key], path + "/" + str(key), result)
    elif isinstance(expected, list):
        if not isinstance(actual, list) or len(actual) != len(expected):
            result.append({"field": path, "actual_length": len(actual) if isinstance(actual, list) else None,
                           "expected_length": len(expected)})
        if isinstance(actual, list):
            for index, (a, e) in enumerate(zip(actual, expected)):
                differences(a, e, path + "/" + str(index), result)
    elif not same(actual, expected):
        result.append({"field": path, "reported": actual, "independent": expected})


def runtime_check(protocol):
    item = protocol["source_references"]["PYTHON-RUNTIME.json"]
    assert sha(item["path"]) == item["sha256"]
    r = read(item["path"])
    for path, digest in r["files"].items():
        assert sha(path) == digest, path
    identity = {"executable": str(Path(sys.executable).resolve()), "version": sys.version,
                "machine": platform.machine(), "pointer_bits": struct.calcsize("P") * 8,
                "numpy_version": importlib.metadata.version("numpy"),
                "scipy_version": importlib.metadata.version("scipy")}
    assert identity == r["identity"]
    for folder, expected in r["package_file_sets"].items():
        observed = sorted(str(p.resolve()) for p in Path(folder).rglob("*")
                          if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc")
        assert observed == expected
    return {"manifest_sha256": item["sha256"], "files": len(r["files"]), "identity_exact": True}


def authorize(stage):
    global AUTH_CONTEXT
    assert stage in ("controls", "audit") and not sys.flags.optimize
    lock = read(OUT / "SOURCE-LOCK.json")
    for path, digest in lock["files"].items():
        assert sha(path) == digest
    protocol = read(OUT / "AUDIT-PROTOCOL.json")
    for item in protocol["source_references"].values():
        assert sha(item["path"]) == item["sha256"]
    freeze = read(OUT / "AUDITOR-FROZEN.json")
    assert freeze["source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
    review = freeze["independent_source_review"]
    assert sha(review["path"]) == review["sha256"]
    assert read(review["path"])["all_required_source_controls_pass"] is True
    assert read(review["path"])["source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
    go = read(OUT / f"ROOT-GO-{stage}.json")
    assert go["stage"] == stage and go["authorized"] is True
    assert go["auditor_freeze_sha256"] == sha(OUT / "AUDITOR-FROZEN.json")
    assert go["source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
    assert go["independent_source_review"] == review
    if stage == "audit":
        assert go["controls_sha256"] == sha(OUT / "CONTROLS.json")
        controls = read(OUT / "CONTROLS.json")
        assert controls["all_pass"] is True and controls["source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
        assert controls["auditor_freeze_sha256"] == sha(OUT / "AUDITOR-FROZEN.json")
        assert go["controls_runtime_receipt_sha256"] == sha(OUT / "RUNTIME-controls.json")
        runtime_receipt = read(OUT / "RUNTIME-controls.json")
        assert runtime_receipt["all_runtime_controls_pass"] is True and runtime_receipt["call_error"] is None
        assert runtime_receipt["stage"] == "controls"
        assert runtime_receipt["source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
        assert runtime_receipt["auditor_freeze_sha256"] == sha(OUT / "AUDITOR-FROZEN.json")
        assert set(go["data_artifacts"]) == set(ARTIFACTS)
        for label, expected in ARTIFACTS.items():
            pin = go["data_artifacts"][label]
            assert Path(pin["path"]).resolve() == expected.resolve()
            assert sha(expected) == pin["sha256"], label
        known = protocol["Root_reported_not_opened"]
        assert go["data_artifacts"]["source_freeze"]["sha256"] == known["producer_source_freeze_sha256"]
        assert go["data_artifacts"]["refactor_proof"]["sha256"] == known["refactor_parity_sha256"]
        assert go["data_artifacts"]["closed_baseline_proof"]["sha256"] == "a7bfb376e2a60a44e73a6f0abbc415ef5e714d90d70076c1b81953a05dfacdb2"
    before = runtime_check(protocol)
    with (OUT / f"AUTHORIZATION-{stage}.json").open("xb") as stream:
        stream.write((OUT / f"ROOT-GO-{stage}.json").read_bytes())
    AUTH_CONTEXT = (protocol, before)
    return protocol, go, before


def header():
    return {"source_lock_sha256": sha(OUT / "SOURCE-LOCK.json"),
            "auditor_freeze_sha256": sha(OUT / "AUDITOR-FROZEN.json")}


def measure(a, b):
    assert a.shape == b.shape and a.size
    delta = a.astype(NP.float64) - b.astype(NP.float64)
    magnitude = NP.abs(delta)
    error_rms = float(NP.sqrt(NP.mean(delta * delta)))
    ref = b.astype(NP.float64)
    reference_rms = float(NP.sqrt(NP.mean(ref * ref)))
    au, bu = a.view(NP.uint32), b.view(NP.uint32)
    ai, bi = au.astype(NP.int64), bu.astype(NP.int64)
    ordered_a = NP.where(ai >= 0x80000000, 0xffffffff - ai, ai + 0x80000000)
    ordered_b = NP.where(bi >= 0x80000000, 0xffffffff - bi, bi + 0x80000000)
    peak = float(magnitude.max())
    return {"peak_FS": peak, "rms_FS": error_rms, "reference_rms_FS": reference_rms,
            "relative_rms_db": 20 * math.log10(error_rms / reference_rms) if error_rms and reference_rms else None,
            "equal_words": int(NP.count_nonzero(au == bu)), "words": int(a.size),
            "bitwise_exact": bool(NP.array_equal(au, bu)), "peak_pass": peak <= 1e-6,
            "count_above_1e_minus6": int(NP.count_nonzero(magnitude > 1e-6)),
            "maximum_ordered_Float_distance": int(NP.max(NP.abs(ordered_a - ordered_b))),
            "peak_at_frame_channel": [int(i) for i in NP.unravel_index(NP.argmax(magnitude), a.shape)]}


def intervals(row):
    if row["suite"] == "color24":
        return {"prefix": (0, row["prefix"]), "prime": (row["prefix"], row["prime_end"]),
                "preprobe": (row["prime_end"], row["onset"]), "probe": (row["onset"], row["window_end"]),
                "extra_tail": (row["window_end"], row["frames"]),
                "probe_plus_extra_tail": (row["onset"], row["frames"])}
    if row["suite"] == "color_eq84":
        value = {"prefix": (0, row["prefix"]), "active": (row["active_begin"], row["tail_begin"]),
                 "tail": (row["tail_begin"], row["frames"])}
        value.update({key: (w["begin"], w["end"]) for key, w in row["windows"].items()})
        return value
    split = min(row["frames"], row["prefix"] + round(.1 * row["rate"]))
    return {"prefix": (0, row["prefix"]), "first100ms": (row["prefix"], split), "post100ms": (split, row["frames"])}


def scores(a, b, row):
    return {"all": measure(a, b), "per_channel": [measure(a[:, ch], b[:, ch]) for ch in (0, 1)],
            "windows": {name: measure(a[lo:hi], b[lo:hi]) if hi > lo else {"words": 0}
                        for name, (lo, hi) in intervals(row).items()}}


def numeric_pass(m):
    return m["peak_pass"] and (m["rms_FS"] == 0 or
        (m["reference_rms_FS"] > 0 and m["rms_FS"] / m["reference_rms_FS"] <= 1e-5))


def summary(rows, include_nonincrease=True):
    before = float(NP.mean([r["before"]["all"]["rms_FS"] for r in rows]))
    after = float(NP.mean([r["after"]["all"]["rms_FS"] for r in rows]))
    value = {"records": len(rows), "before_mean_RMS_FS": before, "after_mean_RMS_FS": after}
    if include_nonincrease:
        value["nonincrease"] = after <= before
    return value


def aggregate(rows):
    means = {"all930": summary(rows)}
    means.update({suite: summary([r for r in rows if r["suite"] == suite]) for suite in COUNTS})
    cohorts = [{"key": dict(zip(FIELDS, key)), **summary([r for r in rows if tuple(r[k] for k in FIELDS) == key])}
               for key in sorted({tuple(r[k] for k in FIELDS) for r in rows})]
    individual = [{"field": key, "value": value, **summary([r for r in rows if r[key] == value])}
                  for key in FIELDS for value in sorted({r[key] for r in rows}, key=str)]
    automation = [r for r in rows if r["suite"] == "benchmark822" and r["family"] == "automation"]
    assert len(automation) == 72
    auto_mean = summary(automation, False)
    groups = [{"field": key, "value": value, **summary([r for r in automation if r[key] == value], False)}
              for key in ("rate", "history", "block", "case") for value in sorted({r[key] for r in automation}, key=str)]
    for key in sorted({(r["rate"], r["history"], r["block"], r["case"]) for r in automation}):
        groups.append({"joint_group": dict(zip(("rate", "history", "block", "case"), key)),
                       **summary([r for r in automation if (r["rate"], r["history"], r["block"], r["case"]) == key], False)})
    target = next(r for r in rows if r["key"] == PICTURED)
    c0 = [r for r in rows if r["suite"] == "color24" and "negative-silent-first/" in r["key"]]
    assert len(c0) == 2
    gates = {
        "all930_no_strict_peak_or_RMS_regression": all(not r["strict_max_regression"] and not r["strict_RMS_regression"] for r in rows),
        "no_old_peak_pass_loss": not any(r["old_peak_pass_lost"] for r in rows),
        "no_old_combined_numeric_pass_loss": not any(r["old_numeric_pass_lost"] for r in rows),
        "no_old_exact_record_loss": not any(r["old_exact_record_lost"] for r in rows),
        "every_suite_mean_RMS_nonincrease": all(s["nonincrease"] for s in means.values()),
        "every_full_cohort_mean_RMS_nonincrease": all(s["nonincrease"] for s in cohorts),
        "every_individual_field_mean_RMS_nonincrease": all(s["nonincrease"] for s in individual),
        "automation_mean_complete_RMS_strictly_improves": auto_mean["after_mean_RMS_FS"] < auto_mean["before_mean_RMS_FS"],
        "every_automation_group_mean_RMS_nonincrease": all(s["after_mean_RMS_FS"] <= s["before_mean_RMS_FS"] for s in groups),
        "pictured_complete_peak_at_least_one_percent_improved": target["after"]["all"]["peak_FS"] <= .99 * target["before"]["all"]["peak_FS"],
        "pictured_complete_RMS_at_least_one_percent_improved": target["after"]["all"]["rms_FS"] <= .99 * target["before"]["all"]["rms_FS"],
        "both_fixed_negative_Gain_silentfirst_C0_complete_words_preserved": all(r["matches_accepted_cache_words"] for r in c0)}
    return means, cohorts, individual, auto_mean, groups, gates


def controls():
    protocol, _, before_runtime = authorize("controls")
    global NP
    import numpy as NP
    z = NP.zeros((4, 2), NP.float32)
    signed = z.copy(); signed[1, 0] = -0.0
    p = z.copy(); p[2, 1] = 1
    m = measure(p, z); s = measure(signed, z)
    test_diffs = []
    differences({"value": 1.0}, {"value": float.fromhex("0x1.0000000000001p+0")}, "fixture", test_diffs)
    result = {"RMS_and_peak": m["rms_FS"] == math.sqrt(1/8) and m["peak_FS"] == 1,
              "peak_original_channel": m["peak_at_frame_channel"] == [2, 1],
              "signed_zero_words_preserved": not s["bitwise_exact"] and s["equal_words"] == 7 and s["maximum_ordered_Float_distance"] == 1,
              "zero_error_numeric_pass": numeric_pass(measure(z, z)),
              "no_epsilon_field_comparison": len(test_diffs) == 1,
              "boolean_flags_are_not_integer_counts": not same(True, 1),
              "strict_tie_and_increment": not (0.0 > 0.0) and (float.fromhex("0x1p-1074") > 0.0)}
    after_runtime = runtime_check(protocol); assert before_runtime == after_runtime
    dump(OUT / "CONTROLS.json", {**header(), "checks": result, "all_pass": all(result.values()),
                                 "runtime": after_runtime, "no_PCM_or_producer_import": True})
    assert all(result.values())


def load_checked(path, digest, row):
    data = Path(path).read_bytes()
    assert hashlib.sha256(data).hexdigest() == digest, ("WAV hash mismatch", path)
    rate, values = WAV.read(io.BytesIO(data))
    assert rate == row["rate"] and values.dtype == NP.float32 and values.shape == (row["frames"], 2)
    assert NP.isfinite(values).all(), path
    return NP.ascontiguousarray(values)


def audit():
    protocol, go, before_runtime = authorize("audit")
    global NP, WAV
    import numpy as NP
    from scipy.io import wavfile as WAV
    rows = read(SRC / "RECORDS.json")["records"]
    raw, outputs = read(ARTIFACTS["raw_results"]), read(ARTIFACTS["candidate_outputs"])
    parity, ref_outputs = read(ARTIFACTS["refactor_proof"]), read(ARTIFACTS["refactor_outputs"])
    closed = read(ARTIFACTS["closed_baseline_proof"])
    frozen = read(ARTIFACTS["source_freeze"])
    source_sha = go["data_artifacts"]["source_freeze"]["sha256"]
    assert len(rows) == 930 and sum(r["frames"]*2 for r in rows) == WORDS
    for path, digest in frozen["files"].items():
        assert sha(path) == digest
    assert read(ARTIFACTS["frozen_before"])["source_freeze_sha256"] == source_sha
    assert {s: sum(r["suite"] == s for r in rows) for s in COUNTS} == COUNTS
    assert [r["key"] for r in raw["rows"]] == [r["key"] for r in rows]
    assert len(parity["rows"]) == 930 and parity["all930_full_words_exact_accepted_cache"] is True
    assert parity["source_freeze_sha256"] == source_sha and parity["raw_stereo_words"] == WORDS
    assert parity["output_lock_sha256"] == go["data_artifacts"]["refactor_outputs"]["sha256"]
    assert parity["compiled_receipt_sha256"] == go["data_artifacts"]["refactor_compile"]["sha256"]
    assert parity["baseline_adoption_sha256"] == go["data_artifacts"]["baseline_adoption"]["sha256"]
    adoption = read(ARTIFACTS["baseline_adoption"])
    assert adoption["source_freeze_sha256"] == source_sha and adoption["records"] == 930
    assert adoption["raw_stereo_words"] == WORDS
    assert adoption["original_sha256"] == go["data_artifacts"]["closed_baseline_proof"]["sha256"]
    assert adoption["all930_known_baseline_metrics_and_actual_cache_proofs_adopted_unchanged"] is True
    assert ref_outputs["outputs"] == 930 and ref_outputs["raw_stereo_words"] == WORDS
    assert ref_outputs["source_freeze_sha256"] == source_sha
    expected_paths = {str(SRC / "renders/candidate" / r["key"]) for r in rows}
    assert set(outputs["files"]) == expected_paths
    assert {str(p) for p in (SRC / "renders/candidate").rglob("*") if p.is_file()} == expected_paths
    assert outputs["outputs"] == 930 and outputs["raw_stereo_words"] == WORDS and outputs["source_freeze_sha256"] == source_sha
    assert outputs["refactor_parity_sha256"] == go["data_artifacts"]["refactor_proof"]["sha256"]
    assert raw["source_freeze_sha256"] == source_sha and raw["records"] == 930 and raw["raw_stereo_words"] == WORDS
    assert raw["output_lock_sha256"] == go["data_artifacts"]["candidate_outputs"]["sha256"]
    assert raw["candidate_compile_receipt_sha256"] == go["data_artifacts"]["candidate_compile"]["sha256"]
    assert raw["baseline_adoption_sha256"] == go["data_artifacts"]["baseline_adoption"]["sha256"]
    assert raw["refactor_parity_sha256"] == go["data_artifacts"]["refactor_proof"]["sha256"]
    assert raw["promotion_authorized"] is False and raw["sonic_identity_established"] is False
    assert raw["extra42_Gain_quietactive_and_stagefixtures_pending"] is True
    assert raw["known_data_not_fresh_validation"] is True
    assert raw["extra_guard_plan_sha256"] == protocol["source_references"]["EXTRA-GUARDS-PLAN.json"]["sha256"]
    commands = read(SRC / "BUILD-COMMANDS.json")["commands"]
    for label, key, model_hash in (("refactor_compile", "refactor", "5dfe0268dc04b38e1d873f8bf8432e438d5825c04659d67c45899cb29dfe26c0"),
                                  ("candidate_compile", "sleep-target-snap", "da5d101f2fb632e9a2c7b076bae54d84da7723c24a47225579e481c269283639")):
        c = read(ARTIFACTS[label])
        assert c["returncode"] == 0 and c["model_key"] == key and c["source_sha256"] == model_hash
        assert c["source_freeze_sha256"] == source_sha and c["command"] == commands[key]
        assert sha(c["library_file"]) == c["library_sha256"] and sha(c["log_file"]) == c["log_sha256"]
        assert c["bridge_sha256"] == "cb6e63770045f65b4cbe4b551c151840b9006af7799c85cfddd9302585e734f9"
    proof = {r["key"]: r for r in parity["rows"]}
    assert set(proof) == {r["key"] for r in rows}
    assert set(ref_outputs["files"]) == {str(SRC / "renders/refactor" / r["key"]) for r in rows}
    for row in rows:
        p = proof[row["key"]]; file = str(SRC / "renders/refactor" / row["key"])
        assert p["full_words_exact_accepted_cache"] is True and p["words"] == row["frames"]*2
        assert p["sha256"] == ref_outputs["files"][file] == sha(file)
        assert p["accepted_cache_sha256"] == row["golden_sha256"]
    baseline = {r["key"]: r["before_reference"] for r in closed["records"]}
    assert set(baseline) == {r["key"] for r in rows}
    problems, computed, hashes = [], [], []
    folder = OUT / "results"; folder.mkdir(exist_ok=False)
    current = None
    try:
        for number, (row, reported) in enumerate(zip(rows, raw["rows"])):
            current = row["key"]; path = str(SRC / "renders/candidate" / current)
            a = load_checked(path, outputs["files"][path], row)
            b = load_checked(row["reference"], row["reference_sha256"], row)
            old_audio = load_checked(row["golden"], row["golden_sha256"], row)
            before, after = scores(old_audio, b, row), scores(a, b, row)
            differences(baseline[current], before, current+"/closed_baseline", problems)
            old, new = before["all"], after["all"]
            value = {k: row[k] for k in ("key", "job", "case", *FIELDS, "prefix")}
            value.update(before=before, after=after,
                max_delta_FS=new["peak_FS"]-old["peak_FS"], RMS_delta_FS=new["rms_FS"]-old["rms_FS"],
                strict_max_regression=new["peak_FS"] > old["peak_FS"], strict_RMS_regression=new["rms_FS"] > old["rms_FS"],
                old_peak_pass_lost=old["peak_pass"] and not new["peak_pass"],
                old_numeric_pass=numeric_pass(old), new_numeric_pass=numeric_pass(new),
                old_exact_record_lost=old["bitwise_exact"] and not new["bitwise_exact"],
                matches_accepted_cache_words=bool(NP.array_equal(a.view(NP.uint32), old_audio.view(NP.uint32))),
                output=path, sha256=outputs["files"][path], raw_audio_sha256=hashlib.sha256(a.tobytes()).hexdigest(),
                initial=row["initial"], events=row["events"], latency_metadata=row["latency"],
                original_positions_levels_cuts_setter_order_full_stereo_retained=True)
            value["old_numeric_pass_lost"] = value["old_numeric_pass"] and not value["new_numeric_pass"]
            for key in ("probe", "color", "level"):
                if key in row:
                    value[key] = row[key]
            differences(reported, value, current+"/all_row_fields", problems)
            hashes.append({"key": current, "candidate_file_sha256": outputs["files"][path],
                           "accepted_file_sha256": row["golden_sha256"], "reference_file_sha256": row["reference_sha256"],
                           "all_three_opaque_hashes_verified_before_decode": True})
            computed.append(value)
            if (number+1) % 25 == 0:
                print("Independent all-window PCM audit", number+1, "/930", flush=True)
        assert len(computed) == 930
        means, cohorts, individual, auto, groups, gates = aggregate(computed)
        for key, expected in {"means": means, "cohorts": cohorts, "individual_field_groups": individual,
                              "automation_mean": auto, "automation_group_means": groups, "gates": gates,
                              "all_initial930_gates_pass": all(gates.values()), "pictured_key": PICTURED,
                              "fixed_negative_Gain_silentfirst_C0_keys": [r["key"] for r in computed if r["suite"] == "color24" and "negative-silent-first/" in r["key"]],
                              "strict_peak_regressions": [r["key"] for r in computed if r["strict_max_regression"]],
                              "strict_RMS_regressions": [r["key"] for r in computed if r["strict_RMS_regression"]]}.items():
            differences(raw[key], expected, "aggregate/"+key, problems)
        with gzip.open(folder / "RECOMPUTED-SCORES.json.gz", "xt", compresslevel=6) as stream:
            json.dump({"rows": computed}, stream, allow_nan=False)
        with (folder / "RECORDS.csv").open("x", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["key", "before_peak", "after_peak", "peak_delta", "before_RMS", "after_RMS", "RMS_delta", "peak_regression", "RMS_regression", "lost_peak_pass", "lost_numeric_pass", "lost_exact_record"])
            for r in computed:
                writer.writerow([r["key"], r["before"]["all"]["peak_FS"], r["after"]["all"]["peak_FS"], r["max_delta_FS"], r["before"]["all"]["rms_FS"], r["after"]["all"]["rms_FS"], r["RMS_delta_FS"], r["strict_max_regression"], r["strict_RMS_regression"], r["old_peak_pass_lost"], r["old_numeric_pass_lost"], r["old_exact_record_lost"]])
        after_runtime = runtime_check(protocol); assert after_runtime == before_runtime
        target = next(r for r in computed if r["key"] == PICTURED)
        audit_pass = not problems
        result = {**header(), "records": 930, "raw_stereo_words_per_role": WORDS,
                  "all930_candidate_hashes_verified": True, "all930_refactor_hashes_verified": True,
                  "all930_baseline_and_candidate_full_perchannel_all_windows_recomputed": True,
                  "field_mismatches": problems, "all_required_data_controls_pass": audit_pass,
                  "independent_scientific_gates": gates, "independent_initial930_gates_pass": all(gates.values()),
                  "peak_regressions": sum(r["strict_max_regression"] for r in computed),
                  "RMS_regressions": sum(r["strict_RMS_regression"] for r in computed),
                  "peak_ties": sum(r["max_delta_FS"] == 0 for r in computed),
                  "RMS_ties": sum(r["RMS_delta_FS"] == 0 for r in computed),
                  "lost_peak_passes": sum(r["old_peak_pass_lost"] for r in computed),
                  "lost_numeric_passes": sum(r["old_numeric_pass_lost"] for r in computed),
                  "lost_exact_records": sum(r["old_exact_record_lost"] for r in computed),
                  "pictured_before": target["before"]["all"], "pictured_after": target["after"]["all"],
                  "pictured_matches_accepted_cache_words": target["matches_accepted_cache_words"],
                  "output_hash_rows": hashes, "means": means, "runtime": after_runtime,
                  "scientific_disposition": "INITIAL930_PASS_EXTRA_GUARDS_PENDING" if all(gates.values()) else "REJECT_THIS_GRAPH_ON_DECLARED_INITIAL930_GATES",
                  "no_producer_import_fit_alignment_correction_or_audio_render": True,
                  "extra_guards_pending_no_promotion_or_sonic_identity": True}
        dump(folder / "AUDIT.json", result)
        text = ("Independent audit: " + ("PASS" if audit_pass else "FIELD DISCREPANCIES") + ".\n\n"
                + "Recomputed every full, channel and fixed-window metric for all930 baseline/reference and candidate/reference pairs; verified all930candidate and930refactor hashes.\n\n"
                + f"Strict regressions: peak {result['peak_regressions']}; RMS {result['RMS_regressions']}. Exact metric ties: peak {result['peak_ties']}; RMS {result['RMS_ties']}.\n\n"
                + f"Pictured complete candidate output word-identical to accepted cache: {target['matches_accepted_cache_words']}.\n\n"
                + f"Pictured full peak: {target['before']['all']['peak_FS']!r} → {target['after']['all']['peak_FS']!r}; RMS: {target['before']['all']['rms_FS']!r} → {target['after']['all']['rms_FS']!r}.\n\n"
                + f"Lost passes: peak {result['lost_peak_passes']}; numeric {result['lost_numeric_passes']}; exact records {result['lost_exact_records']}.\n\n"
                + "Failed declared gates: " + (", ".join(key for key, passed in gates.items() if not passed) or "none") + ".\n\n"
                + result["scientific_disposition"] + ". Extra Gain/HP/state guards remain pending; no sonic identity or promotion is established.\n")
        (folder / "REVIEW.md").write_text(text)
        dump(folder / "COMPLETE.json", {**header(), "audit_sha256": sha(folder / "AUDIT.json"),
             "scores_sha256": sha(folder / "RECOMPUTED-SCORES.json.gz"), "csv_sha256": sha(folder / "RECORDS.csv"),
             "review_sha256": sha(folder / "REVIEW.md"), "all_required_data_controls_pass": audit_pass})
        assert audit_pass, "Independent metric/field reproduction failed; full discrepancy artifacts retained."
    except BaseException as error:
        dump(folder / "FAILURE.json", {**header(), "error": repr(error), "current_key": current,
             "completed": len(computed), "all_completed_recomputations": computed, "field_mismatches": problems,
             "partial_artifacts_preserved_no_retry_or_gate_change": True})
        raise


def execute(stage):
    call_error = None
    try:
        {"controls": controls, "audit": audit}[stage]()
    except BaseException as error:
        call_error = repr(error)
        raise
    finally:
        if AUTH_CONTEXT is not None:
            protocol, before = AUTH_CONTEXT
            after, runtime_error = None, None
            try:
                after = runtime_check(protocol)
            except BaseException as error:
                runtime_error = repr(error)
            passed = runtime_error is None and before == after
            dump(OUT / f"RUNTIME-{stage}.json", {**header(), "stage": stage, "before": before, "after": after,
                 "call_error": call_error, "runtime_error": runtime_error, "all_runtime_controls_pass": passed,
                 "authorization_sha256": sha(OUT / f"AUTHORIZATION-{stage}.json")})
            assert passed, ("Post-attempt runtime verification failed", runtime_error)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(); parser.add_argument("stage", choices=("controls", "audit"))
    args = parser.parse_args()
    execute(args.stage)
