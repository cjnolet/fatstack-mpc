"""Source-prepared fixed RIGHT-polarity study. No work on import."""
from pathlib import Path
import hashlib
import importlib.util
import io
import json
import sys

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
VARIANTS = ("original", "right_sign_flip")
REPEATS = ("A", "B")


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


def inventory(folder):
    return {str(p.resolve()): sha(p) for p in sorted(Path(folder).rglob("*")) if p.is_file()}


def module(pin):
    assert sha(pin["path"]) == pin["sha256"]
    spec = importlib.util.spec_from_file_location("pinned_"+pin["sha256"], pin["path"])
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def cases():
    rows = read(OUT/"CASES.json")["cases"]
    assert len(rows) == 6
    assert {(c["history"], c["probe"]) for c in rows} == {
        (h, p) for h in ("cold", "silent-first")
        for p in ("zero.wav", "positive_full.wav", "negative_full.wav")}
    return rows


def output(role, case, repeat, variant):
    assert role in ("native", "reference") and repeat in REPEATS and variant in VARIANTS
    return OUT/"renders"/role/case["name"]/repeat/variant/case["probe"]


def input_path(case, variant):
    assert variant in VARIANTS
    return OUT/"inputs"/case["name"]/variant/case["probe"]


def source_check():
    assert not sys.flags.optimize
    verify(read(OUT/"SOURCE-LOCK.json")["files"])
    refs = read(OUT/"REFERENCES.json")
    assert refs["H2_source_sha256"] == "677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6"
    frozen = read(OUT/"FROZEN-BEFORE.json")
    assert frozen["source_lock_sha256"] == sha(OUT/"SOURCE-LOCK.json")
    assert frozen["protocol_sha256"] == sha(OUT/"PROTOCOL.json")
    assert frozen["canonical_H2_checkpoint"] == refs["canonical_H2_checkpoint_Root_supplied"]
    pin = frozen["independent_review"]
    assert sha(pin["path"]) == pin["sha256"]
    review = read(pin["path"])
    assert review["all_required_source_controls_pass"] is True
    assert review["source_lock_sha256"] == sha(OUT/"SOURCE-LOCK.json")
    return refs


def passed(stage):
    receipt = read(OUT/("RECEIPT-"+stage+".json"))
    runtime = read(OUT/("RUNTIME-"+stage+".json"))
    assert receipt["all_pass"] is True
    assert receipt["source_lock_sha256"] == sha(OUT/"SOURCE-LOCK.json")
    assert receipt["source_freeze_sha256"] == sha(OUT/"FROZEN-BEFORE.json")
    assert runtime["all_pass"] is True and runtime["call_error"] is None and runtime["post_error"] is None
    assert runtime["source_lock_sha256"] == sha(OUT/"SOURCE-LOCK.json")
    assert runtime["source_freeze_sha256"] == sha(OUT/"FROZEN-BEFORE.json")
    verify(receipt["files"])
    return receipt


def authorize(stage):
    assert stage in ("inputs", "native", "reference", "analysis")
    refs = source_check()
    go = read(OUT/("ROOT-GO-"+stage+".json"))
    assert go["stage"] == stage and go["authorized"] is True
    assert go["source_lock_sha256"] == sha(OUT/"SOURCE-LOCK.json")
    assert go["source_freeze_sha256"] == sha(OUT/"FROZEN-BEFORE.json")
    assert go["protocol_sha256"] == sha(OUT/"PROTOCOL.json")
    assert not (OUT/("RECEIPT-"+stage+".json")).exists()
    assert not (OUT/("RUNTIME-"+stage+".json")).exists()
    prerequisites = {"inputs": (), "native": ("inputs",),
                     "reference": ("inputs", "native"),
                     "analysis": ("inputs", "native", "reference")}[stage]
    assert set(go["prerequisites"]) == set(prerequisites)
    for name in prerequisites:
        assert go["prerequisites"][name] == {
            "receipt_sha256": sha(OUT/("RECEIPT-"+name+".json")),
            "runtime_sha256": sha(OUT/("RUNTIME-"+name+".json"))}
        receipt = passed(name)
        if name == "native":
            assert receipt["outputs"] == 24 and receipt["all12_LEFT_variant_words_exact"] is True
            assert receipt["predictions_frozen_before_reference"] is True
        if name == "reference":
            assert receipt["outputs"] == 24 and receipt["original_tiny_history_guard_exact"] is True
    if stage in ("inputs", "native"):
        assert not (OUT/"renders/reference").exists()
        assert not (OUT/"RECEIPT-reference.json").exists()
    return refs


def environment_check():
    refs = source_check()
    legacy = module(refs["legacy_control"])
    frozen = legacy.read(legacy.OUT/"CONTROL-FROZEN.json")
    host, admission = legacy.host_check(frozen)
    assert host["binary"] == refs["host_binary"]
    runtime = legacy.runtime_check()  # Actual full2343-file, identity/package-set audit.
    build = read(refs["H2_compile_receipt"]["path"])
    assert sha(refs["H2_compile_receipt"]["path"]) == refs["H2_compile_receipt"]["sha256"]
    assert build["source_sha256"] == refs["H2_source_sha256"]
    assert build["returncode"] == 0 and build["compiled_before_any_load_or_render"] is True
    assert build["library_file"] == refs["native_library"]["path"]
    assert build["library_sha256"] == refs["native_library"]["sha256"]
    verify(refs["H2_immutable_compile_dependencies"])
    assert sha(build["source_file"]) == build["source_sha256"]
    assert sha(build["bridge_file"]) == build["bridge_sha256"]
    assert sha(build["library_file"]) == build["library_sha256"]
    return {"runtime": runtime, "host_admission": admission,
            "host_binary": host["binary"], "native_library": refs["native_library"],
            "H2_compile_receipt_sha256": refs["H2_compile_receipt"]["sha256"]}


def environment_finish(stage, before, error):
    after = None
    post_error = None
    try:
        after = environment_check()
        assert after == before
    except BaseException as exception:
        post_error = repr(exception)
    dump(OUT/("RUNTIME-"+stage+".json"), {
        "source_lock_sha256": sha(OUT/"SOURCE-LOCK.json"),
        "source_freeze_sha256": sha(OUT/"FROZEN-BEFORE.json"),
        "before": before, "after": after, "call_error": error,
        "post_error": post_error, "all_pass": post_error is None})
    assert post_error is None, "Post-stage runtime/source/provenance failure; retained, no retry."


def load(path, case, digest=None):
    import numpy as np
    from scipy.io import wavfile
    data = Path(path).read_bytes()
    if digest is not None:
        assert hashlib.sha256(data).hexdigest() == digest, path
    rate, values = wavfile.read(io.BytesIO(data))
    assert rate == 96000 and values.dtype == np.float32 and values.shape == (case["frames"], 2)
    assert np.isfinite(values).all(), path
    return np.ascontiguousarray(values)
