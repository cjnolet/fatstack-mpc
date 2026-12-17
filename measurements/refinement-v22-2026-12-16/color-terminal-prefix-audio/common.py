"""Five-case external-prefix-audio observation utilities; no work on import."""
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
def cases():
    rows = read(OUT / "CASES.json")["cases"]
    assert len(rows) == 5 and [r["name"] for r in rows] == ["original_cache_control", "initial25_conditioned",
        "descend100_to25_conditioned", "initial25_silent_prefix", "descend100_to25_silent_prefix"]
    return rows
def prior(): return Path(read(OUT / "REFERENCES.json")["prior_study"])
def input_path(case):
    folder = OUT if case["prefix_kind"] == "silent" else prior()
    return folder / "inputs" / case["input_group"] / "probe.wav"
def output(role, case, repeat):
    assert role in ("native", "reference") and repeat in REPEATS
    return OUT / "renders" / role / repeat / case["name"] / "probe.wav"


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
    refs = read(OUT / "REFERENCES.json"); p = Path(refs["prior_observation"])
    assert sha(p / "FROZEN-BEFORE.json") == a["prior_observation_freeze_sha256"]
    assert sha(p / "SOURCE-LOCK.json") == a["prior_observation_source_lock_sha256"]
    legacy = module(refs["prior_common"])
    legacy.adopted(); legacy.passed_reference()
    complete = read(p / "COMPLETE-analysis.json")
    assert complete["all_required_observational_controls_pass"] is True
    assert complete["prior_exact_isolation_gate_remains_FAILED"] is True
    assert complete["source_freeze_sha256"] == a["prior_observation_freeze_sha256"]
    assert a["prior_exact_isolation_gate_remains_FAILED"] is True
    assert len(a["existing_inputs"]) == 2
    assert set(a["cached_outputs"]) == {"native", "reference"}
    for role in ("native", "reference"):
        assert set(a["cached_outputs"][role]) == {x["name"] for x in cases() if x["cache_case_name"] is not None}
        for records in a["cached_outputs"][role].values():
            assert set(records) == set(REPEATS)
            for pin in records.values(): assert a["files"][pin["path"]] == pin["sha256"]
    return a


def passed(stage):
    receipt = read(OUT / ("RECEIPT-" + stage + ".json")); runtime = read(OUT / ("RUNTIME-" + stage + ".json"))
    assert receipt["all_pass"] is True
    assert runtime["all_pass"] is True and runtime["call_error"] is None and runtime["post_error"] is None
    for obj in (receipt, runtime):
        assert obj["source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
        assert obj["source_freeze_sha256"] == sha(OUT / "FROZEN-BEFORE.json")
        assert obj["adoption_sha256"] == sha(OUT / "ADOPTION.json")
    verify(receipt["files"])
    if stage in ("native", "reference"):
        assert receipt["outputs"] == 10 and receipt["all6_cache_controls_exact_before_silent_arms"] is True
        activity = read(OUT / ("ACTIVITY-" + stage + ".json"))
        assert activity["all_pass"] is True and activity["role"] == stage
        assert activity["protocol"] == read(OUT / "ADOPTION.json")["prior_activity_protocol"]
    if stage == "inputs":
        assert receipt["all1728000_silent_prefix_words_positive_zero"] is True
        assert receipt["all1248000_suffix_words_exact_original"] is True
    return receipt


def authorize(stage):
    assert stage in ("inputs", "native", "reference", "analysis")
    refs = source_check(); go = read(OUT / ("ROOT-GO-" + stage + ".json"))
    assert go["stage"] == stage and go["authorized"] is True
    for key, name in (("source_lock_sha256", "SOURCE-LOCK.json"), ("source_freeze_sha256", "FROZEN-BEFORE.json"),
                      ("protocol_sha256", "PROTOCOL.json"), ("adoption_sha256", "ADOPTION.json")):
        assert go[key] == sha(OUT / name)
    for name in ("RECEIPT-", "RUNTIME-", "FAILURE-", "COMPLETE-"):
        assert not (OUT / (name + stage + ".json")).exists()
    previous = {"inputs": (), "native": ("inputs",), "reference": ("inputs", "native"),
                "analysis": ("inputs", "native", "reference")}[stage]
    assert set(go["prerequisites"]) == set(previous)
    for name in previous:
        assert go["prerequisites"][name] == {"receipt_sha256": sha(OUT / ("RECEIPT-" + name + ".json")),
                                           "runtime_sha256": sha(OUT / ("RUNTIME-" + name + ".json"))}
        receipt = passed(name)
        if name == "native": assert receipt["predictions_frozen_before_reference"] is True
    if stage in ("inputs", "native"):
        assert not (OUT / "renders/reference").exists() and not (OUT / "RECEIPT-reference.json").exists()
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
