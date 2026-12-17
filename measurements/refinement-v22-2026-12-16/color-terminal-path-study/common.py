"""Fixed H2 terminal-Color study utilities; no work on import."""
from pathlib import Path
import hashlib
import importlib.util
import io
import json
import subprocess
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
    assert len(rows) == 3 and {r["name"] for r in rows} == {
        "original_cache_control", "initial25_conditioned", "descend100_to25_conditioned"}
    return rows
def output(role, case, repeat):
    assert role in ("native", "reference") and repeat in REPEATS
    return OUT / "renders" / role / repeat / case["name"] / "probe.wav"
def input_path(case): return OUT / "inputs" / case["input_group"] / "probe.wav"


def source_check():
    if sys.flags.optimize:
        raise RuntimeError("This controlled study requires assertions; Python -O/-OO is forbidden.")
    verify(read(OUT / "SOURCE-LOCK.json")["files"])
    refs = read(OUT / "REFERENCES.json")
    frozen = read(OUT / "FROZEN-BEFORE.json")
    assert frozen["source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
    assert frozen["protocol_sha256"] == sha(OUT / "PROTOCOL.json")
    assert frozen["head_binding_sha256"] == sha(OUT / "HEAD-BINDING.json")
    assert frozen["canonical_H2_checkpoint"] == refs["canonical_H2_checkpoint"]
    pin = frozen["independent_review"]; assert sha(pin["path"]) == pin["sha256"]
    review = read(pin["path"])
    assert review["all_required_source_controls_pass"] is True
    assert review["source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
    return refs


def passed(stage):
    receipt = read(OUT / ("RECEIPT-" + stage + ".json"))
    runtime = read(OUT / ("RUNTIME-" + stage + ".json"))
    assert receipt["all_pass"] is True
    assert runtime["all_pass"] is True and runtime["call_error"] is None and runtime["post_error"] is None
    for obj in (receipt, runtime):
        assert obj["source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
        assert obj["source_freeze_sha256"] == sha(OUT / "FROZEN-BEFORE.json")
    verify(receipt["files"])
    return receipt


def authorize(stage):
    assert stage in ("inputs", "native", "reference", "analysis")
    refs = source_check(); go = read(OUT / ("ROOT-GO-" + stage + ".json"))
    assert go["stage"] == stage and go["authorized"] is True
    assert go["source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
    assert go["source_freeze_sha256"] == sha(OUT / "FROZEN-BEFORE.json")
    assert go["protocol_sha256"] == sha(OUT / "PROTOCOL.json")
    for name in ("RECEIPT-", "RUNTIME-", "FAILURE-"):
        assert not (OUT / (name + stage + ".json")).exists()
    previous = {"inputs": (), "native": ("inputs",), "reference": ("inputs", "native"),
                "analysis": ("inputs", "native", "reference")}[stage]
    assert set(go["prerequisites"]) == set(previous)
    for name in previous:
        assert go["prerequisites"][name] == {
            "receipt_sha256": sha(OUT / ("RECEIPT-" + name + ".json")),
            "runtime_sha256": sha(OUT / ("RUNTIME-" + name + ".json"))}
        receipt = passed(name)
        if name == "native":
            assert receipt["outputs"] == 6 and receipt["predictions_frozen_before_reference"] is True
            assert receipt["late_condition_and_complete_suffix_cross_path_words_exact"] is True
        if name == "reference": assert receipt["outputs"] == 6
    if stage in ("inputs", "native"):
        assert not (OUT / "renders/reference").exists()
        assert not (OUT / "RECEIPT-reference.json").exists()
    return refs


def environment_check():
    refs = source_check(); head = read(OUT / "HEAD-BINDING.json")
    assert head["canonical_head"] == refs["canonical_H2_checkpoint"]
    observed = subprocess.run(["/usr/bin/git", "-C", head["canonical"], "rev-parse", "HEAD"],
                              capture_output=True, text=True, check=True).stdout.strip()
    assert observed == head["canonical_head"]
    verify(head["canonical_files"])
    for path, mode in head["canonical_modes"].items(): assert Path(path).stat().st_mode == mode
    legacy = module(refs["legacy_control"])
    host, admission = legacy.host_check(legacy.read(legacy.OUT / "CONTROL-FROZEN.json"))
    assert host["binary"] == refs["host_binary"]
    runtime = legacy.runtime_check()  # Full 2343-file interpreter/package audit.
    build = read(refs["H2_compile_receipt"]["path"])
    assert sha(refs["H2_compile_receipt"]["path"]) == refs["H2_compile_receipt"]["sha256"]
    assert build["source_sha256"] == refs["H2_source_sha256"]
    assert build["returncode"] == 0 and build["compiled_before_any_load_or_render"] is True
    verify(refs["H2_immutable_compile_dependencies"])
    assert sha(build["source_file"]) == build["source_sha256"]
    assert sha(build["bridge_file"]) == build["bridge_sha256"]
    assert build["library_file"] == refs["native_library"]["path"]
    assert sha(build["library_file"]) == build["library_sha256"] == refs["native_library"]["sha256"]
    return {"canonical_head": observed, "canonical_files": len(head["canonical_files"]),
            "runtime": runtime, "host_admission": admission, "host_binary": host["binary"],
            "native_library": refs["native_library"]}


def environment_finish(stage, before, error):
    after = None; post_error = None
    try:
        after = environment_check(); assert before == after
    except BaseException as exception: post_error = repr(exception)
    dump(OUT / ("RUNTIME-" + stage + ".json"), {
        "source_lock_sha256": sha(OUT / "SOURCE-LOCK.json"),
        "source_freeze_sha256": sha(OUT / "FROZEN-BEFORE.json"),
        "before": before, "after": after, "call_error": error,
        "post_error": post_error, "all_pass": post_error is None})
    assert post_error is None, "Post-stage source/HEAD/runtime/artifact control failed."


def load(path, case, digest=None):
    import numpy as np
    from scipy.io import wavfile
    data = Path(path).read_bytes()
    if digest is not None: assert hashlib.sha256(data).hexdigest() == digest, path
    rate, values = wavfile.read(io.BytesIO(data))
    assert rate == 96000 and values.dtype == np.float32 and values.shape == (case["frames"], 2)
    assert np.isfinite(values).all()
    return np.ascontiguousarray(values)
