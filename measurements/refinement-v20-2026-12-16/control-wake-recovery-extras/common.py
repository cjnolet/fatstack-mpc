"""Root-gated extras contracts; imports standard-library metadata tools only."""
from pathlib import Path
import hashlib
import importlib.metadata
import json
import platform
import struct
import subprocess
import sys

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
CANONICAL = Path("/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK")
PYTHON = "/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python"
STAGES = ("native-h0", "native-h2", "build-stage-guards", "run-stage-guards", "analyze")
DEPENDENCIES = {"native-h0": (), "native-h2": ("native-h0",), "build-stage-guards": (),
                "run-stage-guards": ("build-stage-guards",),
                "analyze": ("native-h0", "native-h2", "run-stage-guards")}
TIMEOUT = 1200


def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def dump(path, value):
    with Path(path).open("x") as stream:
        stream.write(json.dumps(value, indent=2, allow_nan=False) + "\n")


def verify(files):
    for path, digest in files.items():
        assert sha(path) == digest, path


def refs():
    return read(OUT / "REFERENCES.json")


def rows():
    data = read(OUT / "RECORDS.json")
    result = data["records"]
    assert len(result) == data["count"] == 152 and len({r["key"] for r in result}) == 152
    assert len({r["group"] for r in result}) == data["groups"] == 23
    assert {s: sum(r["suite"] == s for r in result) for s in ("gain42", "quiet2", "latency54")} == {
        "gain42": 42, "quiet2": 2, "latency54": 108}
    assert sum(r.get("held_must_remain_exact", False) for r in result) == 42
    assert sum(r.get("original_live_must_remain_exact", False) for r in result) == 39
    pins = read(OUT / "AUDIO-PINS.json")["files"]
    for row in result:
        assert row["warmup_cycles"] == 0 and row["frames"] > 0 and len(row["initial"]) == 4
        for name in ("input", "golden", "reference"):
            value = row[name]
            assert pins[value["path"]] == value["sha256"]
        assert all(len(e["values"]) == 4 for e in row["events"])
        events = [e["frame"] for e in row["events"]]
        assert events == sorted(set(events)) and all(0 < v < row["frames"] for v in events)
    return result


def product_runtime_check(expected_head):
    old = read(refs()["accepted_runtime_baseline"]["path"])
    accepted = {r["path"]: r for r in old["unchanged_runtime_files"]}
    assert len(accepted) == 57
    def git(*args):
        return subprocess.check_output(["/usr/bin/git", "-C", str(CANONICAL), *args], timeout=60)
    def protected(name):
        return not name.endswith(".md") and (name.startswith("plugins/Fatstack/") or name.startswith("desktop/")
            or name.startswith("mpc-skin/plugins/Fatstack/") or name in {"mpc-skin/build_skin.py", "mpc-skin/sync_core.py", "mpc-skin/CORE-SYNC.json"})
    assert git("rev-parse", "HEAD").decode().strip() == expected_head
    tree = {}
    for entry in git("ls-tree", "-rz", "HEAD").split(b"\0"):
        if not entry:
            continue
        meta, name = entry.split(b"\t", 1)
        name = name.decode()
        mode, kind, oid = meta.decode().split()
        if protected(name):
            assert kind == "blob"
            tree[name] = (mode, oid)
    assert set(tree) == set(accepted)
    assert {p for p in git("ls-files", "-z").decode().split("\0") if p and protected(p)} == set(accepted)
    for name, row in accepted.items():
        path = CANONICAL / name
        assert tree[name] == (row["git_mode"], row["git_blob_oid"])
        assert path.is_file() and not path.is_symlink() and sha(path) == row["sha256"]
        assert ("100755" if path.stat().st_mode & 0o111 else "100644") == row["git_mode"]


def runtime_check():
    metadata = refs()["python_runtime"]
    assert sha(metadata["path"]) == metadata["sha256"]
    r = read(metadata["path"])
    verify(r["files"])
    observed = {"executable": str(Path(sys.executable).resolve()), "version": sys.version,
                "machine": platform.machine(), "pointer_bits": struct.calcsize("P") * 8,
                "numpy_version": importlib.metadata.version("numpy"), "scipy_version": importlib.metadata.version("scipy")}
    assert observed == r["identity"] and not sys.flags.optimize and sys.dont_write_bytecode
    for folder, expected in r["package_file_sets"].items():
        actual = sorted(str(p.resolve()) for p in Path(folder).rglob("*")
                        if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc")
        assert actual == expected
    return {"manifest_sha256": metadata["sha256"], "files": len(r["files"]), "identity": observed}


def source_check():
    lock = read(OUT / "SOURCE-LOCK.json")
    verify(lock["files"])
    r = refs()
    verify(r["source_metadata_files"])
    frozen = read(OUT / "SOURCE-FROZEN.json")
    assert frozen["source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
    assert frozen["source_preparation_sha256"] == sha(OUT / "SOURCE-PREPARATION.json")
    review = frozen["independent_source_review"]
    assert sha(review["path"]) == review["sha256"]
    source_review = read(review["path"])
    assert source_review["all_required_source_controls_pass"] is True
    assert source_review["source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
    for key, name in (("known930_result", "known930"), ("fresh32_result", "fresh32")):
        value = frozen[key]
        assert value["path"] == r["eligibility_paths_future_Root_bound"][name]
        assert sha(value["path"]) == value["sha256"]
    known = read(frozen["known930_result"]["path"])
    fresh = read(frozen["fresh32_result"]["path"])
    assert known["records"] == len(known["rows"]) == 930 and known["raw_stereo_words"] == 1310264056
    assert known["all_initial930_gates_pass"] is True and all(v is True for v in known["gates"].values())
    assert fresh["known930_gates_pass"] is True and fresh["all_fresh32_gates_pass"] is True
    assert len(fresh["rows"]) == 32 and all(v is True for v in fresh["gates"].values())
    assert fresh["eligible_for_later_separately_frozen_extra_checks"] is True
    assert fresh["known930_results_sha256"] == frozen["known930_result"]["sha256"]
    h2_compile = r["candidate_compile"]
    assert sha(h2_compile["path"]) == h2_compile["sha256"]
    assert known["candidate_compile_receipt_sha256"] == h2_compile["sha256"]
    compile_record = read(h2_compile["path"])
    old_freeze = Path(h2_compile["path"]).parent / "SOURCE-FROZEN.json"
    old_freeze_sha = sha(old_freeze)
    assert compile_record["source_freeze_sha256"] == known["source_freeze_sha256"] == fresh["source_freeze_sha256"] == old_freeze_sha
    for path, digest in read(old_freeze)["files"].items():
        assert Path(path).suffix not in {".wav", ".npy"}
        if Path(path).suffix == ".dylib":
            assert path == r["accepted_library"]["path"] and digest == r["accepted_library"]["sha256"]
        assert sha(path) == digest
    assert compile_record["returncode"] == 0 and compile_record["compiled_before_any_load_or_render"] is True
    assert compile_record["source_sha256"] == sha(compile_record["source_file"]) == "677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6"
    assert compile_record["bridge_sha256"] == sha(compile_record["bridge_file"]) == "cb6e63770045f65b4cbe4b551c151840b9006af7799c85cfddd9302585e734f9"
    for binding in (r["accepted_library"], r["candidate_library"]):
        assert sha(binding["path"]) == binding["sha256"]
    assert compile_record["library_file"] == r["candidate_library"]["path"]
    assert compile_record["library_sha256"] == r["candidate_library"]["sha256"]
    stage_adapter = read(OUT / "STAGE-ADAPTER.json")
    assert sha(stage_adapter["source_lock"]["path"]) == stage_adapter["source_lock"]["sha256"]
    verify(read(stage_adapter["source_lock"]["path"])["files"])
    product_runtime_check(frozen["canonical_head"])
    rows()
    return frozen


def receipt(stage):
    assert stage in STAGES
    return OUT / ("RECEIPT-" + stage + ".json")


def verify_receipt(stage):
    value = read(receipt(stage))
    assert value["source_freeze_sha256"] == sha(OUT / "SOURCE-FROZEN.json")
    assert value["stage"] == stage and value["all_pass"] is True
    verify(value["files"])
    runtime = read(OUT / ("RUNTIME-" + stage + ".json"))
    assert runtime["all_pass"] is True and runtime["call_error"] is None and runtime["runtime_error"] is None
    assert runtime["source_freeze_sha256"] == sha(OUT / "SOURCE-FROZEN.json")
    if stage == "native-h0":
        assert value["records"] == 152 and value["all152_full_words_exact_original_accepted_cache"] is True
    return value


def go(stage, snapshot=False):
    assert stage in STAGES
    frozen = source_check()
    a = read(OUT / ("ROOT-GO-" + stage + ".json"))
    assert a["stage"] == stage and a["authorized"] is True
    assert a["source_freeze_sha256"] == sha(OUT / "SOURCE-FROZEN.json")
    assert a["source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
    assert a["independent_source_review"] == frozen["independent_source_review"]
    assert set(a["dependency_receipt_sha256"]) == set(DEPENDENCIES[stage])
    for dep in DEPENDENCIES[stage]:
        assert a["dependency_receipt_sha256"][dep] == sha(receipt(dep))
        verify_receipt(dep)
    if stage in ("build-stage-guards", "run-stage-guards"):
        adapter = read(OUT / "STAGE-ADAPTER.json")
        assert a["stage_adapter_source_lock_sha256"] == adapter["source_lock"]["sha256"]
        action = "build" if stage == "build-stage-guards" else "run"
        assert a["stage_adapter_allowed"] == [action + ":" + role + ":" + kind for role in ("h0", "h2") for kind in ("baseline", "edge-and-own-wake")]
    before = runtime_check()
    if snapshot:
        with (OUT / ("AUTHORIZATION-" + stage + ".json")).open("xb") as stream:
            stream.write((OUT / ("ROOT-GO-" + stage + ".json")).read_bytes())
    return before


def finish_runtime(stage, before, destination, call_error=None):
    after = error = None
    try:
        source_check()
        after = runtime_check()
    except BaseException as caught:
        error = repr(caught)
    passed = error is None and before == after
    dump(destination, {"stage": stage, "source_freeze_sha256": sha(OUT / "SOURCE-FROZEN.json"),
         "before": before, "after": after, "call_error": call_error, "runtime_error": error, "all_pass": passed})
    assert passed, ("Post-attempt source/runtime verification failed", error)


def output_path(role, row):
    assert role in ("h0", "h2")
    return (OUT / "renders" / role / row["key"]).with_suffix(".npy")
