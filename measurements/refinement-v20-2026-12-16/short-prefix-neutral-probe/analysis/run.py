"""Root-authorized closed raw Q analysis; no render, model, fit or correction."""
from pathlib import Path
import hashlib
import importlib.util
import json
import sys

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
STUDY = OUT.parent


def read(path): return json.loads(Path(path).read_text())
def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""): h.update(block)
    return h.hexdigest()
def dump(path, value):
    with Path(path).open("x") as stream: stream.write(json.dumps(value, indent=2, allow_nan=False)+"\n")
def verify(files):
    for path, digest in files.items(): assert sha(path) == digest, path
def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    obj = importlib.util.module_from_spec(spec)
    sys.modules[name] = obj
    spec.loader.exec_module(obj)
    return obj


def check():
    f = read(OUT/"SOURCE-FROZEN.json"); verify(f["files"])
    a = read(OUT/"ROOT-GO.json")
    assert a["authorized"] is True and a["Root_delegated_analysis_GO"] is True
    assert a["source_freeze_sha256"] == sha(OUT/"SOURCE-FROZEN.json")
    assert a["plan_sha256"] == sha(OUT/"PLAN.json")
    assert a["passed_controls_sha256"] == sha(STUDY/"execution/COMPLETE-CONTROLS.json")
    assert a["passed_controls_sha256"] == "d6277802075ee86c78e20347b966e9435e0ab94c2a9711b450805318e4a4df82"
    completed = read(STUDY/"execution/COMPLETE-CONTROLS.json")
    assert completed["all_controls_pass"] is True and completed["STOPPED_BEFORE_INTERPRETATION"] is True
    e = module("neutral_execution_checks", STUDY/"execution/run.py")
    for name, digest in completed["receipts"].items():
        assert sha(e.receipt(name)) == digest
        e.require_receipt(name)
    for role, path in f["prediction_locks"].items():
        assert sha(path["path"]) == path["sha256"]
        assert a["prediction_lock_sha256"][role] == path["sha256"]
        lock = read(path["path"])
        assert lock["all_pass"] is True and lock["outputs"] == 48
        verify({r["path"]: r["sha256"] for r in lock["rows"]})
    assert a["runtime_manifest_sha256"] == "a923361c83dc26e38d56236b3997c0bdeabcd8221bbc366dd39d8a4983f6f73e"
    live = e.live()
    assert live == read(STUDY/"execution/RUNTIME-reference.json")["after"]
    assert a["current_host_sha256"] == live["host_binary"]["sha256"]
    return live


def arm_context(row):
    case = next(c for c in read(row["plans"]["native"]["path"])["cases"] if c["name"] == row["arm"])
    return {"native_initial_values": case["initial"], "events": [
        {"frame": frame, "native_values": values}
        for frame, values in zip(case["event_frames"], case["event_values"])]}


def main():
    before = check()
    f = read(OUT/"SOURCE-FROZEN.json")
    module("common", f["Q_common"]["path"])
    m = module("unchanged_Q_metrics", f["Q_metrics"]["path"])
    import numpy as np
    records = read(STUDY/"RECORDS.json")["records"]
    assert len(records) == 48
    locks = {role: {r["key"]: r for r in read(item["path"])["rows"]}
             for role, item in f["prediction_locks"].items()}
    reference = {r["key"]: r for r in read(STUDY/"execution/RECEIPT-reference.json")["output_inventory"]}
    rows = []
    equalities = []
    for row in records:
        assert sha(row["input"]["path"]) == row["input"]["sha256"]
        x = m.load(row["input"]["path"], row["frames"])
        r = reference[row["key"]]
        assert sha(r["path"]) == r["sha256"]
        ref = m.load(r["path"], row["frames"])
        values = {}
        for role in ("native-h0", "native-h2"):
            item = locks[role][row["key"]]
            assert sha(item["path"]) == item["sha256"]
            values[role] = m.load(item["path"], row["frames"])
            raw = m.primary(values[role], ref, x, arm_context(row), row["prefix"])
            rows.append({"role": role, "key": row["key"], "prefix": row["prefix"],
                         "repeat": row["repeat"], "arm": row["arm"], "raw": raw})
        eq = bool(np.array_equal(values["native-h0"].view(np.uint32), values["native-h2"].view(np.uint32)))
        equalities.append({"key": row["key"], "prefix": row["prefix"], "repeat": row["repeat"],
                           "arm": row["arm"], "complete_words_exact": eq,
                           "raw": m.pair(values["native-h2"], values["native-h0"])})
    assert len(rows) == 96 and len(equalities) == 48
    primary = OUT/"PRIMARY-RESULTS.json"
    dump(primary, {"primary_pairs": rows, "primary_full_recordings": 96,
         "all48_complete_H0_reference_and_all48_complete_H2_reference": True,
         "metric_implementation_unchanged_Q": f["Q_metrics"],
         "all_stereo_channel_fixed_window_event_interval_and_witness_fields_retained": True,
         "no_fit_alignment_trim_normalization_or_latency_decision": True})
    dump(OUT/"H0-H2-COMPLETE-EQUALITY.json", {"rows": equalities,
         "all16_neutral_word_exact": all(r["complete_words_exact"] for r in equalities if r["arm"] == "all_neutral"),
         "primary_written_before_secondary_sha256": sha(primary)})
    # Secondary only: suffix coordinates come from the frozen input construction.
    secondary = []
    definitions = read(STUDY/"RECORDS.json")
    for role in ("native-h0", "native-h2", "reference"):
        index = reference if role == "reference" else locks[role]
        for row in records:
            anchor_key = "p353024/"+row["repeat"]+"/"+row["arm"]+"/probe.wav"
            item, anchor = index[row["key"]], index[anchor_key]
            values = m.load(item["path"], row["frames"])[row["prefix"]:]
            base = m.load(anchor["path"], 639674)[353024:]
            assert values.shape == base.shape == (286650, 2)
            secondary.append({"role": role, "key": row["key"], "prefix": row["prefix"],
                "repeat": row["repeat"], "arm": row["arm"],
                "construction_defined_suffix_correspondence_only": True,
                "full_suffix": m.pair(values, base), "first20ms": m.pair(values[:882], base[:882]),
                "first100ms": m.pair(values[:4410], base[:4410]),
                "live243_both_channels_fs": values[243].astype(float).tolist()})
    dump(OUT/"SECONDARY-KNOWN-SUFFIX.json", {"rows": secondary,
         "primary_written_before_secondary_sha256": sha(primary),
         "not_alignment_estimation_or_replacement_primary_score": True})
    compact = []
    for row in rows:
        raw = row["raw"]
        out = {k: row[k] for k in ("role", "key", "prefix", "repeat", "arm")}
        for name, region in [("full", raw["full"])] + list(raw["fixed_windows"].items()):
            if "pooled_stereo" in region:
                score = region["pooled_stereo"]
                out[name] = {k: score[k] for k in ("max_absolute_error_fs", "error_rms_fs", "word_exact", "different_float32_word_count")}
                out[name]["peak_absolute_coordinate"] = region["pooled_stereo_witnesses"]["first_maximum_absolute_error"]
            else: out[name] = region
        compact.append(out)
    dump(OUT/"CONDITION-METRICS-COMPACT.json", {"all96_condition_role_pairs": compact})
    after = check()
    assert before == after
    dump(OUT/"COMPLETE.json", {"all_controls_pass": True, "source_freeze_sha256": sha(OUT/"SOURCE-FROZEN.json"),
         "Root_GO_sha256": sha(OUT/"ROOT-GO.json"), "runtime_before": before, "runtime_after": after,
         "primary_pairs": 96, "H0_H2_pairs": 48, "secondary_suffix_pairs": len(secondary),
         "files": {str(p): sha(p) for p in (primary, OUT/"H0-H2-COMPLETE-EQUALITY.json",
                      OUT/"SECONDARY-KNOWN-SUFFIX.json", OUT/"CONDITION-METRICS-COMPACT.json")},
         "STOPPED_AFTER_ANALYSIS_NO_NEW_MODEL_OR_EXECUTION": True})
    print("closed neutral analysis PASS; all96 primary pairs retained", flush=True)


if __name__ == "__main__":
    try: main()
    except BaseException as error:
        dump(OUT/"FAILURE.json", {"error": repr(error), "all_partial_outputs_retained_no_retry": True})
        raise
