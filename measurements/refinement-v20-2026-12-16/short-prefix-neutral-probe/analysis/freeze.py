"""Metadata/source-only preparation, before neutral response PCM analysis."""
from pathlib import Path
import hashlib
import json

OUT = Path(__file__).resolve().parent
STUDY = OUT.parent
V20 = STUDY.parent


def read(path): return json.loads(Path(path).read_text())
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def dump(path, value):
    with Path(path).open("x") as stream: stream.write(json.dumps(value, indent=2, allow_nan=False)+"\n")


plan = {
    "Root_delegated_GO_received_before_preparation": True,
    "scope": "Closed analysis only; no new native/reference runs, fit, graph, source change, ramp or threshold choice.",
    "primary": "All48 H0/reference and all48 H2/reference, complete recordings first; unchanged Q primary() math, stereo/channels, original fixed windows/event intervals, absolute witnesses.",
    "focus": "All16 neutral records at all8prefixes and both repeats; full/first20ms/first100ms; complete H0/H2 Float32 word equality for all48 records including neutral16.",
    "fixed_windows": {"prefix": "[0,prefix)", "first20ms": "[prefix,prefix+882)",
                      "first100ms": "[prefix,prefix+4410)", "post100ms": "[prefix+4410,EOF)"},
    "secondary_after_primary_persisted": "All3 roles H0/H2/reference, all48 records, construction-defined suffix against prefix353024 with same repeat/arm; full suffix, first882/4410, two channel words at live243. No estimated shift.",
    "interpretation_limits": "Neutral baseline constrains public-control interventions; it does not uniquely identify private Gain/HP/state, internal latency, or filter coefficients. Complete raw scores stay primary.",
    "all_failures_repeats_and_controls_retained": True,
    "STOP_after_analysis_Root_owns_source_promotion_commit": True,
}
dump(OUT/"PLAN.json", plan)
files = [OUT/"run.py", Path(__file__).resolve(), OUT/"PLAN.json", STUDY/"RECORDS.json",
         STUDY/"REFERENCES.json", STUDY/"DECLARED-DATA-PINS.json", STUDY/"SOURCE-LOCK.json",
         STUDY/"execution/run.py", STUDY/"execution/SOURCE-FROZEN.json", STUDY/"execution/COMPLETE-CONTROLS.json",
         V20/"gain-wake-probe/metrics.py", V20/"gain-wake-probe/common.py",
         V20/"color-notification-control/acquire.py", V20/"control-wake-recovery-control/COLOR-HOST-ADMISSION.json"]
for stage in ("adoption", "native-neutral", "predictions-lock", "actual", "reference"):
    files += [STUDY/"execution"/("RECEIPT-"+stage+".json"), STUDY/"execution"/("RUNTIME-"+stage+".json")]
locks = {role: {"path": str(STUDY/"execution"/("PREDICTIONS-"+role+".json")),
                "sha256": sha(STUDY/"execution"/("PREDICTIONS-"+role+".json"))}
         for role in ("native-h0", "native-h2")}
files += [Path(item["path"]) for item in locks.values()]
frozen = {"files": {str(p): sha(p) for p in files}, "prediction_locks": locks,
          "Q_common": {"path": str(V20/"gain-wake-probe/common.py"), "sha256": sha(V20/"gain-wake-probe/common.py")},
          "Q_metrics": {"path": str(V20/"gain-wake-probe/metrics.py"), "sha256": sha(V20/"gain-wake-probe/metrics.py")},
          "frozen_before_new_neutral_response_PCM_analysis": True,
          "unmodified_Q_metrics": True}
assert frozen["Q_metrics"]["sha256"] == "b5c14ef9896d441ac720a91eb1bb29cf3541e3a1f613e36cb05d009eb26747cf"
dump(OUT/"SOURCE-FROZEN.json", frozen)
rt = read(STUDY/"execution/RUNTIME-reference.json")
assert rt["all_pass"] is True and rt["call_error"] is None and rt["post_error"] is None
dump(OUT/"ROOT-GO.json", {"authorized": True, "Root_delegated_analysis_GO": True,
     "Root_instruction": "Freeze then execute once exact unchanged Q full raw metrics for all48 each H0/ref and H2/ref; stop after analysis; no new graph/model/fit/latency decision.",
     "source_freeze_sha256": sha(OUT/"SOURCE-FROZEN.json"), "plan_sha256": sha(OUT/"PLAN.json"),
     "passed_controls_sha256": sha(STUDY/"execution/COMPLETE-CONTROLS.json"),
     "acquisition_source_freeze_sha256": sha(STUDY/"execution/SOURCE-FROZEN.json"),
     "prediction_lock_sha256": {role: item["sha256"] for role,item in locks.items()},
     "runtime_manifest_sha256": rt["after"]["runtime"]["manifest_sha256"],
     "current_host_sha256": rt["after"]["host_binary"]["sha256"],
     "host_admission": rt["after"]["approved_host_admission"],
     "scope": plan["scope"]})
print("analysis source freeze", sha(OUT/"SOURCE-FROZEN.json"))
print("analysis Root GO", sha(OUT/"ROOT-GO.json"))
