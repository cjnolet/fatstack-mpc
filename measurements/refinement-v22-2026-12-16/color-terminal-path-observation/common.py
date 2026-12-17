"""Fixed public-response observation of adopted terminal Color paths; no work on import."""
from pathlib import Path
import hashlib
import importlib.util
import json
import sys

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
REPEATS = ("A", "B")


def read(path): return json.loads(Path(path).read_text())
def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for part in iter(lambda: stream.read(1 << 20), b""): h.update(part)
    return h.hexdigest()
def dump(path, obj):
    with Path(path).open("x") as stream:
        stream.write(json.dumps(obj, indent=2, allow_nan=False) + "\n")
def verify(files):
    for path, digest in files.items(): assert sha(path) == digest, path
def inventory(folder):
    return {str(p): sha(p) for p in sorted(Path(folder).rglob("*")) if p.is_file()}
def module(pin):
    assert sha(pin["path"]) == pin["sha256"]
    spec = importlib.util.spec_from_file_location("pinned_" + pin["sha256"], pin["path"])
    value = importlib.util.module_from_spec(spec); spec.loader.exec_module(value)
    return value
def cases(): return read(OUT / "CASES.json")["cases"]
def prior(): return Path(read(OUT / "REFERENCES.json")["prior_study"])
def input_path(case): return prior() / "inputs" / case["input_group"] / "probe.wav"
def output(role, case, repeat):
    assert role in ("native", "reference") and repeat in REPEATS
    folder = prior() if role == "native" else OUT
    return folder / "renders" / role / repeat / case["name"] / "probe.wav"


def source_check():
    if sys.flags.optimize:
        raise RuntimeError("This observation requires assertions; Python -O/-OO is forbidden.")
    verify(read(OUT / "SOURCE-LOCK.json")["files"])
    frozen = read(OUT / "FROZEN-BEFORE.json")
    assert frozen["source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
    assert frozen["protocol_sha256"] == sha(OUT / "PROTOCOL.json")
    assert frozen["adoption_sha256"] == sha(OUT / "ADOPTION.json")
    pin = frozen["independent_review"]; assert sha(pin["path"]) == pin["sha256"]
    review = read(pin["path"])
    assert review["all_required_source_controls_pass"] is True
    assert review["source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
    return read(OUT / "REFERENCES.json")


def adopted():
    a = read(OUT / "ADOPTION.json"); verify(a["files"])
    old = prior(); f = read(old / "FAILURE-native.json"); c = read(old / "CONTROLS-native.json")
    assert sha(old / "FROZEN-BEFORE.json") == a["prior_freeze_sha256"]
    assert sha(old / "SOURCE-LOCK.json") == a["prior_source_lock_sha256"]
    assert f["error"] == a["prior_native_call_error"]
    assert f["retained_files"] == a["retained_prior_file_hashes_declared_from_frozen_failure_not_PCM_rehashed_in_preparation"]
    assert c["all_pass"] is False and c["late_condition_and_complete_suffix_cross_path_words_exact"] is False
    assert len(c["rows"]) == 6 and all(r["original_complete_cache_words_exact"] is True
        for r in c["rows"] if r["case"] == "original_cache_control")
    assert len(c["AB_controls"]) == 3 and all(r["all_complete_words_exact"] for r in c["AB_controls"])
    assert len(c["native_late_cross_path_controls"]) == 4
    for row in c["native_late_cross_path_controls"]:
        assert row["stereo_words_exact"] is (row["window"] == "last2s_conditioning")
    runtime = read(old / "RUNTIME-native.json")
    assert runtime["all_pass"] is True and runtime["post_error"] is None
    assert runtime["call_error"] == a["prior_native_call_error"]
    assert not (old / "RECEIPT-native.json").exists() and not (old / "renders/reference").exists()
    inputs = read(old / "RECEIPT-inputs.json"); assert inputs["all_pass"] is True
    inputs_runtime = read(old / "RUNTIME-inputs.json")
    assert inputs_runtime["all_pass"] is True and inputs_runtime["call_error"] is None and inputs_runtime["post_error"] is None
    pin = a["native_residual_runtime"]; assert sha(pin["path"]) == pin["sha256"]
    d_runtime = read(pin["path"]); assert d_runtime["all_pass"] is True and d_runtime["error"] is None
    pin = a["native_residual_diagnostic"]; assert sha(pin["path"]) == pin["sha256"]
    d = read(pin["path"])
    assert d["failed_original_word_invariance_not_relaxed_or_reclassified"] is True
    rows = [r for r in d["rows"] if r["channel"] is None and r["window"] in
            ("last2s_conditioning", "original_suffix", "suffix_first100ms")]
    assert rows == a["native_stereo_fixed_window_summaries"]
    return a


def passed_reference():
    receipt = read(OUT / "RECEIPT-reference.json"); runtime = read(OUT / "RUNTIME-reference.json")
    assert receipt["all_pass"] is True and receipt["outputs"] == 6
    assert runtime["all_pass"] is True and runtime["call_error"] is None and runtime["post_error"] is None
    for obj in (receipt, runtime):
        assert obj["source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
        assert obj["source_freeze_sha256"] == sha(OUT / "FROZEN-BEFORE.json")
        assert obj["adoption_sha256"] == sha(OUT / "ADOPTION.json")
    verify(receipt["files"])
    for role in ("native", "reference"):
        activity = read(OUT / ("ACTIVITY-" + role + ".json"))
        assert activity["all_pass"] is True and activity["role"] == role
        assert activity["protocol"] == read(OUT / "ADOPTION.json")["prior_activity_protocol"]
    return receipt


def authorize(stage):
    assert stage in ("reference", "analysis")
    refs = source_check(); go = read(OUT / ("ROOT-GO-" + stage + ".json"))
    assert go["stage"] == stage and go["authorized"] is True
    for key, name in (("source_lock_sha256", "SOURCE-LOCK.json"), ("source_freeze_sha256", "FROZEN-BEFORE.json"),
                      ("protocol_sha256", "PROTOCOL.json"), ("adoption_sha256", "ADOPTION.json")):
        assert go[key] == sha(OUT / name)
    for name in ("RECEIPT-", "RUNTIME-", "FAILURE-", "COMPLETE-"):
        assert not (OUT / (name + stage + ".json")).exists()
    if stage == "reference": assert go["prerequisites"] == {}
    else:
        assert go["prerequisites"] == {"reference": {
            "receipt_sha256": sha(OUT / "RECEIPT-reference.json"),
            "runtime_sha256": sha(OUT / "RUNTIME-reference.json")}}
        passed_reference()
    adopted()
    return refs


def environment_check():
    refs = source_check(); adopted()
    return module(refs["prior_common"]).environment_check()


def environment_finish(stage, before, error):
    after = None; post_error = None
    try:
        after = environment_check(); assert before == after
    except BaseException as exception: post_error = repr(exception)
    dump(OUT / ("RUNTIME-" + stage + ".json"), {
        "source_lock_sha256": sha(OUT / "SOURCE-LOCK.json"),
        "source_freeze_sha256": sha(OUT / "FROZEN-BEFORE.json"), "adoption_sha256": sha(OUT / "ADOPTION.json"),
        "before": before, "after": after, "call_error": error,
        "post_error": post_error, "all_pass": error is None and post_error is None})
    assert post_error is None, "Post-stage source/HEAD/runtime/adoption control failed."


def load(path, case, digest=None):
    refs = read(OUT / "REFERENCES.json")
    return module(refs["prior_common"]).load(path, case, digest)
