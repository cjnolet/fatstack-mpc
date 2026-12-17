#!/usr/bin/env python3
"""Independent ALL930 and separate ALL32 audits. Never imports producer code."""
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
SRC = OUT.parent / "control-wake-recovery"
BASE = OUT.parents[2]
FIELDS = ("suite", "kind", "family", "rate", "history", "block", "scalar")
COUNTS = {"benchmark822": 822, "color24": 24, "color_eq84": 84}
PICTURED = "main-r44100-delayed/automation_jumps/probe.wav"
WORDS = 1310264056
NP = None
WAV = None
AUTH_CONTEXT = None
TABLES = BASE / "measurements/refinement-v19-2026-12-16/sleep-target-snap"
Q = OUT.parent / "gain-wake-probe"
PREFIXES = (0, 256, 8192, 32768, 44032, 44288, 65536, 353024)
ARMS = ("original", "fatness_color_held")
REPEATS = ("A", "B")
ACTIVE_STAGE = None
ARTIFACTS = {}
COMMON_ARTIFACTS = {
    "source_freeze": SRC / "SOURCE-FROZEN.json", "frozen_before": SRC / "FROZEN-BEFORE.json",
    "baseline_adoption": SRC / "BASELINE-ADOPTION.json", "refactor_adoption": SRC / "REFACTOR-PROOF-ADOPTION.json",
    "bookkeeping_proof": SRC / "BOOKKEEPING-PARITY.json", "bookkeeping_outputs": SRC / "BOOKKEEPING-OUTPUTS.json",
    "bookkeeping_compile": SRC / "COMPILE-bookkeeping.json", "candidate_compile": SRC / "COMPILE-control-wake-recovery.json",
    "prediction_lock": SRC / "PREFIX-PREDICTIONS-FROZEN.json", "prediction_GO": SRC / "ROOT-GO-prefix-predictions.json",
    "candidate_GO": SRC / "ROOT-GO-candidate930.json", "raw_results": SRC / "RAW-RESULTS.json",
    "closed_baseline_proof": BASE / "measurements/refinement-v15-2026-12-16/broad-checks/BASELINE-PARITY.json",
    "prefix_source_freeze": Q / "SOURCE-FROZEN.json",
    **{"prefix_"+s+"_receipt": Q / ("RECEIPT-"+s+".json") for s in ("synthetic", "inputs", "native", "actual")},
}
KNOWN_ARTIFACTS = {**COMMON_ARTIFACTS, "candidate_outputs": SRC / "CANDIDATE-OUTPUTS.json"}
FRESH_ARTIFACTS = {**COMMON_ARTIFACTS,
    "prefix_reference_receipt": Q / "RECEIPT-reference.json", "prefix_reference_GO": Q / "ROOT-GO-reference.json",
    "prefix_reference_authorization": Q / "AUTHORIZATION-reference.json", "input_bytes_lock": Q / "INPUT-BYTES-LOCK.json",
    "prefix_comparisons": SRC / "PREFIX-COMPARISONS.json", "prefix_assess_GO": SRC / "ROOT-GO-prefix-assess.json",
    "known_independent_audit": OUT / "known-results/AUDIT.json", "known_independent_complete": OUT / "known-results/COMPLETE.json",
    "known_independent_runtime": OUT / "RUNTIME-known.json",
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


def source_check(stage):
    assert stage in ("controls", "known", "fresh")
    lock = read(OUT / "SOURCE-LOCK.json")
    for path, digest in lock["files"].items():
        assert sha(path) == digest, path
    protocol = read(OUT / "AUDIT-PROTOCOL.json")
    for item in protocol["source_references"].values():
        assert sha(item["path"]) == item["sha256"], item["path"]
    frozen = read(OUT / ("AUDITOR-FROZEN-"+stage+".json"))
    assert frozen["stage"] == stage and frozen["source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
    review = frozen["independent_source_review"]
    assert sha(review["path"]) == review["sha256"]
    accepted = read(review["path"])
    assert accepted["all_required_source_controls_pass"] is True
    assert accepted["source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
    return protocol, frozen


def authorize(stage):
    global AUTH_CONTEXT, ACTIVE_STAGE, ARTIFACTS
    assert stage in ("controls", "known", "fresh") and not sys.flags.optimize
    protocol, frozen = source_check(stage)
    go = read(OUT / ("ROOT-GO-"+stage+".json"))
    assert go["stage"] == stage and go["authorized"] is True
    assert go["auditor_freeze_sha256"] == sha(OUT / ("AUDITOR-FROZEN-"+stage+".json"))
    assert go["source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
    assert go["independent_source_review"] == frozen["independent_source_review"]
    if stage != "controls":
        assert go["controls_sha256"] == sha(OUT / "CONTROLS.json")
        controls = read(OUT / "CONTROLS.json")
        assert controls["all_pass"] is True and controls["source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
        assert controls["auditor_freeze_sha256"] == sha(OUT / "AUDITOR-FROZEN-controls.json")
        assert go["controls_runtime_receipt_sha256"] == sha(OUT / "RUNTIME-controls.json")
        rt = read(OUT / "RUNTIME-controls.json")
        assert rt["all_runtime_controls_pass"] is True and rt["call_error"] is None and rt["stage"] == "controls"
        assert rt["source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
        assert rt["auditor_freeze_sha256"] == sha(OUT / "AUDITOR-FROZEN-controls.json")
        ARTIFACTS = KNOWN_ARTIFACTS if stage == "known" else FRESH_ARTIFACTS
        assert set(go["data_artifacts"]) == set(ARTIFACTS)
        for label, path in ARTIFACTS.items():
            pin = go["data_artifacts"][label]
            assert Path(pin["path"]).resolve() == path.resolve()
            assert sha(path) == pin["sha256"], label
        assert go["data_artifacts"]["closed_baseline_proof"]["sha256"] == "a7bfb376e2a60a44e73a6f0abbc415ef5e714d90d70076c1b81953a05dfacdb2"
    before = runtime_check(protocol)
    with (OUT / ("AUTHORIZATION-"+stage+".json")).open("xb") as stream:
        stream.write((OUT / ("ROOT-GO-"+stage+".json")).read_bytes())
    ACTIVE_STAGE = stage
    AUTH_CONTEXT = (protocol, before, go)
    return protocol, go, before


def header():
    assert ACTIVE_STAGE in ("controls", "known", "fresh")
    return {"stage": ACTIVE_STAGE, "source_lock_sha256": sha(OUT / "SOURCE-LOCK.json"),
            "auditor_freeze_sha256": sha(OUT / ("AUDITOR-FROZEN-"+ACTIVE_STAGE+".json"))}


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


def inventory(folder):
    return {str(p.resolve()): sha(p) for p in sorted(Path(folder).rglob("*")) if p.is_file()}


def word(value):
    return struct.pack("<f", value)


def prefix_cases(prefix, role="native"):
    assert prefix in PREFIXES and role in ("native", "actual", "reference")
    rows = read(Q / "plans" / (role+"-p"+str(prefix)+".json"))["cases"]
    assert [r["name"] for r in rows] == list(ARMS)
    return rows


def prefix_context(prefix, case):
    return {"key": "p"+str(prefix)+"/"+case["name"]+"/probe.wav", "rate": 44100,
            "block": 128, "frames": prefix+286650, "suite": "prefix", "prefix": prefix,
            "initial": case["initial"], "events": [{"frame": f, "values": v}
                for f, v in zip(case["event_frames"], case["event_values"])]}


def prefix_output(role, prefix, repeat, arm):
    return Q / "renders" / role / ("p"+str(prefix)) / repeat / arm / "probe.wav"


def prediction_output(prefix, repeat, arm):
    return SRC / "renders/prefix-predictions" / ("p"+str(prefix)) / repeat / arm / "probe.wav"


def provenance(go, protocol, reference):
    """Future receipt/hash checks only; no producer import or binary loading."""
    h2 = read(ARTIFACTS["source_freeze"])
    source_sha = go["data_artifacts"]["source_freeze"]["sha256"]
    assert h2["canonical_head"] == protocol["Root_supplied_current_HEAD"]
    assert h2["canonical_raw_sha256"] == protocol["models"]["canonical209"]
    assert h2["one_physical_graph_only"] is True
    assert h2["runtime_audit"]["all57_current_committed_and_worktree_bytes_modes_exact"] is True
    for path, digest in h2["files"].items():
        assert sha(path) == digest, path
    adoption = read(ARTIFACTS["refactor_adoption"])
    assert adoption["source_freeze_sha256"] == source_sha
    assert adoption["old_refactor_source_sha256"] == protocol["models"]["refactor"]
    assert adoption["old_refactor_proof_sha256"] == protocol["source_references"]["OLD-REFACTOR-PARITY.json"]["sha256"]
    assert adoption["all930_old_refactor_words_exact"] is True and adoption["no_duplicate_pure_refactor_render"] is True
    qfreeze = read(ARTIFACTS["prefix_source_freeze"])
    qsha = go["data_artifacts"]["prefix_source_freeze"]["sha256"]
    assert qfreeze["outputs_per_role"] == 32 and qfreeze["input_count"] == 8
    assert qfreeze["independent_source_review_passed"] is True
    for path, digest in qfreeze["files"].items():
        assert sha(path) == digest, path
    stages = ("synthetic", "inputs", "native", "actual") + (("reference",) if reference else ())
    for position, stage in enumerate(stages):
        r = read(ARTIFACTS["prefix_"+stage+"_receipt"])
        assert r["stage"] == stage and r["all_pass"] is True and r["source_freeze_sha256"] == qsha
        for path, digest in r["files"].items():
            assert sha(path) == digest, path
        auth = Q / ("AUTHORIZATION-"+stage+".json")
        root_go = Q / ("ROOT-GO-"+stage+".json")
        assert sha(auth) == sha(root_go) == r["authorization_sha256"]
        a = read(auth)
        assert a["stage"] == stage and a["authorized"] is True and a["source_freeze_sha256"] == qsha
        assert a["independent_source_review"] == qfreeze["independent_source_review"]
        assert list(a["dependency_receipt_sha256"]) == list(stages[:position])
        for dependency in stages[:position]:
            assert a["dependency_receipt_sha256"][dependency] == sha(Q / ("RECEIPT-"+dependency+".json"))
        if stage == "inputs":
            expected = {str((Q / "inputs" / ("p"+str(n)) / "probe.wav").resolve()) for n in PREFIXES}
            assert set(r["input_inventory"]) == expected and inventory(Q / "inputs") == r["input_inventory"]
            assert r["input_count"] == 8 and r["original_control_complete_bytes_exact"] is True
        if stage in ("native", "actual", "reference"):
            assert r["outputs"] == 32 and inventory(Q / "renders" / stage) == r["output_inventory"]
            expected = set()
            for prefix in PREFIXES:
                for repeat in REPEATS:
                    for arm in ARMS:
                        folder = prefix_output(stage, prefix, repeat, arm).parent
                        names = ("probe.wav", "returned-buffer.npy", "NATIVE-STATUS.json") if stage == "native" else ("probe.wav", "manifest.json")
                        expected.update(str((folder / name).resolve()) for name in names)
                    if stage == "native":
                        expected.add(str((Q / "renders/native" / ("p"+str(prefix)) / repeat / "WORKER.json").resolve()))
            assert set(r["output_inventory"]) == expected
    lock = read(ARTIFACTS["prediction_lock"])
    lock_sha = go["data_artifacts"]["prediction_lock"]["sha256"]
    assert lock["outputs"] == 32 and len(lock["records"]) == 32
    assert lock["source_freeze_sha256"] == source_sha
    assert lock["candidate_compile_receipt_sha256"] == go["data_artifacts"]["candidate_compile"]["sha256"]
    assert lock["bookkeeping_parity_sha256"] == go["data_artifacts"]["bookkeeping_proof"]["sha256"]
    assert lock["prefix_source_freeze_sha256"] == qsha
    assert lock["all32_predicted_before_any_new_prefix_reference"] is True
    assert lock["predicted_before_known930_H2_trial"] is True and lock["no_fresh_reference_or_result_read"] is True
    assert lock["root_GO_sha256"] == go["data_artifacts"]["prediction_GO"]["sha256"]
    for stage in ("inputs", "native", "actual"):
        assert lock["prefix_"+stage+"_receipt_sha256"] == go["data_artifacts"]["prefix_"+stage+"_receipt"]["sha256"]
    a = read(ARTIFACTS["prediction_GO"])
    assert a["authorized"] is True and a["stage"] == "prefix-predictions"
    assert a["source_freeze_sha256"] == source_sha
    assert a["bookkeeping_parity_sha256"] == go["data_artifacts"]["bookkeeping_proof"]["sha256"]
    for path, digest in lock["files"].items():
        assert sha(path) == digest, path
    expected_keys = {(n, b, arm) for n in PREFIXES for b in REPEATS for arm in ARMS}
    assert {(r["prefix"], r["repeat"], r["arm"]) for r in lock["records"]} == expected_keys
    expected_wavs = {str(prediction_output(*key)) for key in expected_keys}
    assert {path for path in lock["files"] if Path(path).suffix == ".wav"} == expected_wavs
    prediction_root = SRC / "renders/prefix-predictions"
    assert inventory(prediction_root) == {path: digest for path, digest in lock["files"].items() if Path(path).is_relative_to(prediction_root)}
    for row in lock["records"]:
        case = next(c for c in prefix_cases(row["prefix"]) if c["name"] == row["arm"])
        expected = prefix_context(row["prefix"], case)
        assert row["key"] == expected["key"] and row["frames"] == expected["frames"]
        assert row["initial"] == expected["initial"] and row["events"] == expected["events"]
        assert row["path"] == str(prediction_output(row["prefix"], row["repeat"], row["arm"]))
        assert row["sha256"] == lock["files"][row["path"]]
    by_key = {(r["prefix"], r["repeat"], r["arm"]): r for r in lock["records"]}
    for prefix in PREFIXES:
        for repeat in REPEATS:
            worker_path = prediction_root / ("p"+str(prefix)) / repeat / "WORKER.json"
            worker = read(worker_path)
            assert str(worker_path) in lock["files"] and worker["fresh_process"] is True
            assert worker["source_freeze_sha256"] == source_sha and worker["fixed_case_order"] == list(ARMS)
            assert worker["rows"] == [by_key[prefix, repeat, arm] for arm in ARMS]
            assert worker["files"] == {str(prediction_output(prefix, repeat, arm)): by_key[prefix, repeat, arm]["sha256"] for arm in ARMS}
            stem = "p"+str(prefix)+"-"+repeat
            attempt_path = SRC / "prefix-attempts" / (stem+".json")
            log = SRC / "prefix-attempts" / (stem+".log")
            attempt = read(attempt_path)
            assert str(attempt_path) in lock["files"] and str(log) in lock["files"]
            assert attempt["returncode"] == 0 and attempt["log_sha256"] == lock["files"][str(log)]
            assert attempt["command"] == [sys.executable, "-B", str(SRC / "prefix_predictions.py"), "worker",
                "--prefix", str(prefix), "--repeat", repeat]
    candidate_go = read(ARTIFACTS["candidate_GO"])
    assert candidate_go["authorized"] is True and candidate_go["stage"] == "candidate930"
    assert candidate_go["source_freeze_sha256"] == source_sha and candidate_go["prefix_predictions_frozen_sha256"] == lock_sha
    if reference:
        ref_go = read(ARTIFACTS["prefix_reference_GO"])
        assert sha(ARTIFACTS["prefix_reference_authorization"]) == go["data_artifacts"]["prefix_reference_GO"]["sha256"]
        assert ref_go["h2_prefix_predictions_frozen_sha256"] == lock_sha
        assess_go = read(ARTIFACTS["prefix_assess_GO"])
        assert assess_go["authorized"] is True and assess_go["stage"] == "prefix-assess"
        assert assess_go["prefix_predictions_frozen_sha256"] == lock_sha
        assert assess_go["known930_results_sha256"] == go["data_artifacts"]["raw_results"]["sha256"]
        assert assess_go["prefix_reference_receipt_sha256"] == go["data_artifacts"]["prefix_reference_receipt"]["sha256"]
    return {"source_sha256": source_sha, "prefix_source_sha256": qsha, "prediction_lock_sha256": lock_sha,
            "Root_reference_GO_prediction_binding_checked": reference,
            "no_proprietary_binary_or_host_followed": True}


def known():
    protocol, go, before_runtime = authorize("known")
    provenance(go, protocol, reference=False)
    global NP, WAV
    import numpy as NP
    from scipy.io import wavfile as WAV
    rows = read(TABLES / "RECORDS.json")["records"]
    raw, outputs = read(ARTIFACTS["raw_results"]), read(ARTIFACTS["candidate_outputs"])
    parity, ref_outputs = read(ARTIFACTS["bookkeeping_proof"]), read(ARTIFACTS["bookkeeping_outputs"])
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
    assert parity["output_lock_sha256"] == go["data_artifacts"]["bookkeeping_outputs"]["sha256"]
    assert parity["compiled_receipt_sha256"] == go["data_artifacts"]["bookkeeping_compile"]["sha256"]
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
    assert outputs["bookkeeping_parity_sha256"] == go["data_artifacts"]["bookkeeping_proof"]["sha256"]
    assert raw["source_freeze_sha256"] == source_sha and raw["records"] == 930 and raw["raw_stereo_words"] == WORDS
    assert raw["output_lock_sha256"] == go["data_artifacts"]["candidate_outputs"]["sha256"]
    assert raw["candidate_compile_receipt_sha256"] == go["data_artifacts"]["candidate_compile"]["sha256"]
    assert raw["baseline_adoption_sha256"] == go["data_artifacts"]["baseline_adoption"]["sha256"]
    assert raw["bookkeeping_parity_sha256"] == go["data_artifacts"]["bookkeeping_proof"]["sha256"]
    assert raw["promotion_authorized"] is False and raw["sonic_identity_established"] is False
    assert raw["extra42_Gain_quietactive_and_stagefixtures_pending"] is True
    assert raw["known_data_not_fresh_validation"] is True
    assert raw["extra_guard_plan_sha256"] == protocol["source_references"]["EXTRA-GUARDS-PLAN.json"]["sha256"]
    commands = read(SRC / "BUILD-COMMANDS.json")["commands"]
    for label, key, model_hash in (("bookkeeping_compile", "bookkeeping", "e26dbc4ba9698a8932788790cfb9a27268e6a16a4b726b4cb74cef90f4c4c3b2"),
                                  ("candidate_compile", "control-wake-recovery", "677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6")):
        c = read(ARTIFACTS[label])
        assert c["returncode"] == 0 and c["model_key"] == key and c["source_sha256"] == model_hash
        assert c["source_freeze_sha256"] == source_sha and c["command"] == commands[key]
        assert sha(c["library_file"]) == c["library_sha256"] and sha(c["log_file"]) == c["log_sha256"]
        assert c["bridge_sha256"] == "cb6e63770045f65b4cbe4b551c151840b9006af7799c85cfddd9302585e734f9"
    proof = {r["key"]: r for r in parity["rows"]}
    assert set(proof) == {r["key"] for r in rows}
    assert set(ref_outputs["files"]) == {str(SRC / "renders/bookkeeping" / r["key"]) for r in rows}
    for row in rows:
        p = proof[row["key"]]; file = str(SRC / "renders/bookkeeping" / row["key"])
        assert p["full_words_exact_accepted_cache"] is True and p["words"] == row["frames"]*2
        assert p["sha256"] == ref_outputs["files"][file] == sha(file)
        assert p["accepted_cache_sha256"] == row["golden_sha256"]
    baseline = {r["key"]: r["before_reference"] for r in closed["records"]}
    assert set(baseline) == {r["key"] for r in rows}
    problems, computed, hashes = [], [], []
    folder = OUT / "known-results"; folder.mkdir(exist_ok=False)
    current = None
    try:
        for number, (row, reported) in enumerate(zip(rows, raw["rows"])):
            current = row["key"]; path = str(SRC / "renders/candidate" / current)
            a = load_checked(path, outputs["files"][path], row)
            b = load_checked(row["reference"], row["reference_sha256"], row)
            old_audio = load_checked(row["golden"], row["golden_sha256"], row)
            bp = str(SRC / "renders/bookkeeping" / current)
            bookkeeping = load_checked(bp, ref_outputs["files"][bp], row)
            exact_control = bool(NP.array_equal(bookkeeping.view(NP.uint32), old_audio.view(NP.uint32)))
            control = {"key": current, "frames": row["frames"], "words": int(bookkeeping.size),
                "input_sha256": sha(row["input"]), "accepted_cache_file": row["golden"],
                "accepted_cache_sha256": row["golden_sha256"], "full_words_exact_accepted_cache": exact_control,
                "bookkeeping_raw_audio_sha256": hashlib.sha256(bookkeeping.tobytes()).hexdigest(),
                "accepted_cache_raw_audio_sha256": hashlib.sha256(old_audio.tobytes()).hexdigest(),
                "complete_bookkeeping_vs_cache": measure(bookkeeping, old_audio), "output": bp,
                "sha256": ref_outputs["files"][bp]}
            differences(proof[current], control, current+"/all_bookkeeping_control_fields", problems)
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
                           "bookkeeping_file_sha256": ref_outputs["files"][bp],
                           "all_four_opaque_hashes_verified_before_decode": True})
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
                  "all930_candidate_hashes_verified": True, "all930_bookkeeping_hashes_verified": True,
                  "all930_baseline_and_candidate_full_perchannel_all_windows_recomputed": True,
                  "all930_bookkeeping_cache_word_controls_independently_recomputed": True,
                  "producer_raw_results_sha256": go["data_artifacts"]["raw_results"]["sha256"],
                  "producer_source_freeze_sha256": source_sha,
                  "producer_bound_artifact_sha256": {key: pin["sha256"] for key, pin in go["data_artifacts"].items()},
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
                  "scientific_disposition": "KNOWN930_PASS_FRESH32_AND_EXTRAS_PENDING" if all(gates.values()) else "PERMANENTLY_REJECT_H2_NO_RESCUE_OR_EXTRAS",
                  "H2_permanently_rejected_by_known930": not all(gates.values()),
                  "known_failure_cannot_be_rescued_by_fresh32": True,
                  "no_producer_import_fit_alignment_correction_or_audio_render": True,
                  "extra_guards_pending_no_promotion_or_sonic_identity": True}
        dump(folder / "AUDIT.json", result)
        text = ("Independent audit: " + ("PASS" if audit_pass else "FIELD DISCREPANCIES") + ".\n\n"
                + "Recomputed every full, channel and fixed-window metric for all930 baseline/reference and candidate/reference pairs; verified all930candidate and930bookkeeping hashes.\n\n"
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


def manifest_check(role, prefix, repeat, case, samples, artifact):
    """Read manifest metadata; never open its plugin or host binary pointers."""
    path = prefix_output(role, prefix, repeat, case["name"]).parent / "manifest.json"
    m = read(path)
    binding = "actual_h0_bundle" if role == "actual" else "reference_bundle"
    assert Path(m["plugin"]).resolve() == Path(artifact["bindings"][binding]).resolve()
    name, version = ("Fatstack", "0.2.9") if role == "actual" else ("SausageFattener", "1.4.1.0")
    assert m["plugin_name"] == name and m["plugin_version"] == version and m["host"] == "JUCE 8.0.12"
    assert m["sample_rate"] == 44100 and m["buffer_size"] == 128 and m["warmup_cycles"] == 0
    assert m["latency_compensation"] is False
    assert list(m["normalized_parameters"]) == list(case["parameters"])
    for key, value in case["parameters"].items():
        assert word(m["normalized_parameters"][key]) == word(value)
    assert len(m["automation_events"]) == len(case["events"]) == 11
    for observed, expected in zip(m["automation_events"], case["events"]):
        assert observed["frame"] == expected["frame"] and list(observed["parameters"]) == list(expected["parameters"])
        for key, value in expected["parameters"].items():
            assert word(observed["parameters"][key]) == word(value)
    assert [str(p["id"]) for p in m["actual_parameters"]] == artifact["public_parameter_ids"][role]
    for key, value in case["parameters"].items():
        hits = [p for p in m["actual_parameters"] if str(p["id"]) == key or p["name"] == key]
        assert len(hits) == 1 and word(hits[0]["normalized"]) == word(value)
    if role == "actual":
        assert all(word(p["normalized"]) == word(0.) for p in m["actual_parameters"] if p["name"] in ("Bypass", "Program"))
    assert len(m["files"]) == 1
    item = m["files"][0]
    assert item["file"] == "probe.wav" and item["frames"] == prefix+286650 and item["latency_samples"] == 0
    assert Path(item["input"]).resolve() == (Q / "inputs" / ("p"+str(prefix)) / "probe.wav").resolve()
    assert word(item["peak"]) == word(float(NP.abs(samples).max()))
    assert {p.name for p in path.parent.iterdir()} == {"probe.wav", "manifest.json"}


def fresh():
    protocol, go, before_runtime = authorize("fresh")
    chain = provenance(go, protocol, reference=True)
    known_audit = read(ARTIFACTS["known_independent_audit"])
    known_complete = read(ARTIFACTS["known_independent_complete"])
    known_runtime = read(ARTIFACTS["known_independent_runtime"])
    assert known_audit["all_required_data_controls_pass"] is True and known_complete["all_required_data_controls_pass"] is True
    assert known_complete["audit_sha256"] == go["data_artifacts"]["known_independent_audit"]["sha256"]
    assert known_audit["source_lock_sha256"] == known_complete["source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
    assert known_audit["auditor_freeze_sha256"] == sha(OUT / "AUDITOR-FROZEN-known.json")
    assert known_audit["producer_raw_results_sha256"] == go["data_artifacts"]["raw_results"]["sha256"]
    for key in COMMON_ARTIFACTS:
        assert known_audit["producer_bound_artifact_sha256"][key] == go["data_artifacts"][key]["sha256"]
    assert known_runtime["stage"] == "known" and known_runtime["all_runtime_controls_pass"] is True
    assert known_runtime["call_error"] is None and known_runtime["source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
    known_pass = all(known_audit["independent_scientific_gates"].values())
    assert known_pass == known_audit["independent_initial930_gates_pass"]
    assert known_audit["H2_permanently_rejected_by_known930"] is (not known_pass)
    if not known_pass:
        assert go["rejected_model_observations_only"] is True
    global NP, WAV
    import numpy as NP
    from scipy.io import wavfile as WAV
    qrefs = read(Q / "REFERENCES.json")
    artifact = read(qrefs["artifact_lock"]["path"])
    original_row = {"rate": 44100, "frames": 639674}
    original = load_checked(qrefs["input_file"]["path"], qrefs["input_file"]["sha256"], original_row)
    assert NP.all(original[:353024].view(NP.uint32) == 0)
    suffix_hash = hashlib.sha256(original[353024:].tobytes()).hexdigest()
    inputs = read(ARTIFACTS["prefix_inputs_receipt"])["input_inventory"]
    inventories = {role: read(ARTIFACTS["prefix_"+role+"_receipt"])["output_inventory"]
                   for role in ("native", "actual", "reference")}
    prediction = read(ARTIFACTS["prediction_lock"])
    predicted = {(r["prefix"], r["repeat"], r["arm"]): r for r in prediction["records"]}
    reported = read(ARTIFACTS["prefix_comparisons"])
    expected_order = [(n, b, arm) for n in PREFIXES for b in REPEATS for arm in ARMS]
    assert [(r["prefix"], r["repeat"], r["arm"]) for r in reported["rows"]] == expected_order
    folder = OUT / "fresh-results"; folder.mkdir(exist_ok=False)
    problems, computed, input_rows, checks, word_hashes = [], [], [], [], {}
    current = None
    try:
        for prefix in PREFIXES:
            cases = prefix_cases(prefix)
            inp = Q / "inputs" / ("p"+str(prefix)) / "probe.wav"
            x = load_checked(inp, inputs[str(inp)], {"rate": 44100, "frames": prefix+286650})
            assert NP.all(x[:prefix].view(NP.uint32) == 0)
            assert NP.array_equal(x[prefix:].view(NP.uint32), original[353024:].view(NP.uint32))
            if prefix == 353024:
                assert sha(inp) == qrefs["input_file"]["sha256"]
            input_rows.append({"prefix_frames": prefix, "path": str(inp), "sha256": inputs[str(inp)],
                "frames": prefix+286650, "suffix_raw_sha256": suffix_hash,
                "positivezero_prefix_and_literal_suffix_verified": True})
            for repeat in REPEATS:
                worker = read(Q / "renders/native" / ("p"+str(prefix)) / repeat / "WORKER.json")
                assert worker["prefix"] == prefix and worker["repeat"] == repeat and worker["fixed_case_order"] == list(ARMS)
                assert worker["one_fresh_process_one_library_two_fresh_DSPs"] is True
                assert worker["source_freeze_sha256"] == chain["prefix_source_sha256"]
                assert worker["library_sha256"] == artifact["pins"][artifact["bindings"]["native_h0"]]
                for case in cases:
                    arm = case["name"]; current = (prefix, repeat, arm); row = prefix_context(prefix, case)
                    arrays = {role: load_checked(prefix_output(role, *current), inventories[role][str(prefix_output(role, *current))], row)
                              for role in ("native", "actual", "reference")}
                    h2 = load_checked(prediction_output(*current), predicted[current]["sha256"], row)
                    assert hashlib.sha256(h2.tobytes()).hexdigest() == predicted[current]["raw_sha256"]
                    native_dir = prefix_output("native", *current).parent
                    status = read(native_dir / "NATIVE-STATUS.json")
                    assert status["arm"] == arm and status["all_pass"] is True and status["status"] == 0 and status["error"] is None
                    assert status["nonfinite_words"] == 0 and status["retained_before_status_finite_guard"] is True
                    assert status["shape"] == [prefix+286650, 2] and status["dtype"] == NP.dtype(NP.float32).str
                    assert worker["rows"][ARMS.index(arm)] == status
                    assert status["returned_buffer_sha256"] == inventories["native"][str(native_dir / "returned-buffer.npy")]
                    buffer = NP.load(native_dir / "returned-buffer.npy", mmap_mode="r", allow_pickle=False)
                    assert buffer.dtype == NP.float32 and buffer.shape == arrays["native"].shape
                    buffer_exact = bool(NP.array_equal(buffer.view(NP.uint32), arrays["native"].view(NP.uint32)))
                    native_actual = bool(NP.array_equal(arrays["native"].view(NP.uint32), arrays["actual"].view(NP.uint32)))
                    differences(True, buffer_exact, str(current)+"/native_returned_buffer", problems)
                    differences(True, native_actual, str(current)+"/native_actual_words", problems)
                    for role in ("actual", "reference"):
                        role_case = next(c for c in prefix_cases(prefix, role) if c["name"] == arm)
                        manifest_check(role, prefix, repeat, role_case, arrays[role], artifact)
                    old, new = scores(arrays["actual"], arrays["reference"], row), scores(h2, arrays["reference"], row)
                    value = {"prefix": prefix, "repeat": repeat, "arm": arm, "before": old, "after": new,
                        "strict_peak_regression": new["all"]["peak_FS"] > old["all"]["peak_FS"],
                        "strict_RMS_regression": new["all"]["rms_FS"] > old["all"]["rms_FS"],
                        "full_original_new_record_retained": True, "no_fit_alignment_trim_or_normalization": True}
                    differences(reported["rows"][len(computed)], value, str(current)+"/all_row_fields", problems)
                    computed.append(value)
                    for role, values in {**arrays, "H2": h2}.items():
                        word_hashes[(role, *current)] = hashlib.sha256(values.tobytes()).hexdigest()
                    checks.append({"prefix": prefix, "repeat": repeat, "arm": arm,
                        "native_returned_buffer_words_exact": buffer_exact, "native_actual_complete_words_exact": native_actual,
                        "all4_complete_WAV_hashes_verified_before_decode": True, "manifest_controls_checked": True})
        assert len(computed) == 32
        byte_lock = read(ARTIFACTS["input_bytes_lock"])
        differences(byte_lock, {"rows": input_rows, "original_input_path": qrefs["input_file"]["path"],
            "original_input_sha256": qrefs["input_file"]["sha256"], "suffix_raw_sha256": suffix_hash,
            "no_new_signal_or_pilot": True, "original_control_complete_bytes_exact": True}, "input_bytes_lock", problems)
        for role in ("native", "actual", "reference", "H2"):
            for prefix in PREFIXES:
                for arm in ARMS:
                    differences(True, word_hashes[role, prefix, "A", arm] == word_hashes[role, prefix, "B", arm],
                                str((role, prefix, arm))+"/A_B_complete_word_control", problems)
        anchors = [r for r in computed if r["prefix"] == 353024]
        assert len(anchors) == 4
        gates = {"all32_no_strict_peak_or_RMS_regression": all(not r["strict_peak_regression"] and not r["strict_RMS_regression"] for r in computed),
            "both_original8s_cases_all_repeats_peak_improve_at_least_one_percent": all(r["after"]["all"]["peak_FS"] <= .99*r["before"]["all"]["peak_FS"] for r in anchors),
            "both_original8s_cases_all_repeats_RMS_improve_at_least_one_percent": all(r["after"]["all"]["rms_FS"] <= .99*r["before"]["all"]["rms_FS"] for r in anchors)}
        expected_header = {"source_freeze_sha256": chain["source_sha256"], "prediction_lock_sha256": chain["prediction_lock_sha256"],
            "known930_results_sha256": go["data_artifacts"]["raw_results"]["sha256"],
            "prefix_reference_receipt_sha256": go["data_artifacts"]["prefix_reference_receipt"]["sha256"],
            "rows": computed, "gates": gates, "all_fresh32_gates_pass": all(gates.values()),
            "known930_gates_pass": known_pass, "H2_permanently_rejected_by_known930": not known_pass,
            "eligible_for_later_separately_frozen_extra_checks": bool(known_pass and all(gates.values())),
            "rejected_model_comparison_not_rescue": not known_pass, "promotion_authorized": False, "sonic_identity_established": False}
        differences(reported, expected_header, "all_prefix_comparison_fields", problems)
        with gzip.open(folder / "RECOMPUTED-SCORES.json.gz", "xt", compresslevel=6) as stream:
            json.dump({"rows": computed}, stream, allow_nan=False)
        after_runtime = runtime_check(protocol); assert before_runtime == after_runtime
        result = {**header(), "records": 32, "all32_full_perchannel_all_fixed_windows_recomputed": True,
            "all32_input_native_actual_reference_prediction_provenance_checked": True,
            "event_manifest_values_are_requested_not_dynamic_parameter_readback": True,
            "prediction_lock_bound_before_executed_Root_reference_GO": True,
            "source_provenance": chain, "input_rows": input_rows, "control_rows": checks,
            "field_mismatches": problems, "all_required_data_controls_pass": not problems,
            "independent_fresh32_gates": gates, "independent_fresh32_gates_pass": all(gates.values()),
            "independent_known930_gates_pass": known_pass, "H2_permanently_rejected_by_known930": not known_pass,
            "eligible_for_later_separately_frozen_extra_checks": bool(not problems and known_pass and all(gates.values())),
            "rejected_model_comparison_not_rescue": not known_pass,
            "promotion_authorized": False, "sonic_identity_established": False,
            "no_producer_import_fit_alignment_correction_audio_render_or_binary_following": True}
        dump(folder / "AUDIT.json", result)
        (folder / "REVIEW.md").write_text("Independent ALL32 fresh audit: "+("PASS" if not problems else "FIELD/CONTROL DISCREPANCIES")+".\n\n"
            + "All complete H0/reference and H2/reference scores, channels and fixed windows recomputed. No fitted alignment or suffix replacement score.\n\n"
            + "Failed fresh gates: "+(", ".join(k for k, passed in gates.items() if not passed) or "none")+".\n\n"
            + ("H2 remains permanently rejected by known930; these are rejected-model observations.\n" if not known_pass else "Known930 passed; fresh and extra guard requirements still govern.\n")
            + "No promotion or sonic identity is established.\n")
        dump(folder / "COMPLETE.json", {**header(), "audit_sha256": sha(folder / "AUDIT.json"),
            "scores_sha256": sha(folder / "RECOMPUTED-SCORES.json.gz"), "review_sha256": sha(folder / "REVIEW.md"),
            "all_required_data_controls_pass": not problems})
        assert not problems, "Independent fresh field/control reproduction failed; all artifacts retained."
    except BaseException as error:
        dump(folder / "FAILURE.json", {**header(), "error": repr(error), "current_key": current,
            "completed": len(computed), "all_completed_recomputations": computed, "field_mismatches": problems,
            "partial_artifacts_preserved_no_retry_or_gate_change": True})
        raise


def execute(stage):
    call_error = None
    try:
        {"controls": controls, "known": known, "fresh": fresh}[stage]()
    except BaseException as error:
        call_error = repr(error)
        raise
    finally:
        if AUTH_CONTEXT is not None:
            protocol, before, go = AUTH_CONTEXT
            after, runtime_error = None, None
            try:
                source_check(stage)
                for pin in go.get("data_artifacts", {}).values():
                    assert sha(pin["path"]) == pin["sha256"]
                after = runtime_check(protocol)
            except BaseException as error:
                runtime_error = repr(error)
            passed = runtime_error is None and before == after
            dump(OUT / f"RUNTIME-{stage}.json", {**header(), "stage": stage, "before": before, "after": after,
                 "call_error": call_error, "runtime_error": runtime_error, "all_runtime_controls_pass": passed,
                 "authorization_sha256": sha(OUT / f"AUTHORIZATION-{stage}.json")})
            assert passed, ("Post-attempt runtime verification failed", runtime_error)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(); parser.add_argument("stage", choices=("controls", "known", "fresh"))
    args = parser.parse_args()
    execute(args.stage)
