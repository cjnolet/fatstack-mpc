"""Static owned carrier contracts. Standard-library metadata/source operations only."""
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
HISTORIES = ("cold", "silent-first")
MODES = ("off", "on")
SENTINEL = 0x7ff8a0b1c2d3e4f5
TIMEOUT = 1200
COLUMNS = 76
CANONICAL = Path("/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK")


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def dump(path, value):
    text = json.dumps(value, indent=2, allow_nan=False) + "\n"
    with Path(path).open("x") as stream:
        stream.write(text)


def verify(files):
    for path, digest in files.items():
        assert sha(path) == digest, path


def refs():
    return read(OUT / "REFERENCES.json")


def plan():
    return read(OUT / "TRACE-PLAN.json")


def columns():
    return read(refs()["trace_columns"]["path"])["columns_fixed_order"]


def validate_plan():
    p = plan(); rows = read(refs()["static_metadata"]["path"])["records"]
    source = {r["key"]: r for r in rows}
    assert len(p["cases"]) == len(source) == 20 and p["ON_records"] == p["OFF_records"] == 20
    assert p["repeats"] == ["A"] and p["modes"] == list(MODES)
    assert {c["key"] for c in p["cases"]} == set(source)
    word = lambda v: struct.pack("<f", v)
    for case in p["cases"]:
        old = source[case["key"]]
        assert case["history"] == old["history"] and case["rate"] == 96000 and case["block"] == 128
        assert case["scalar"] == old["scalar"] and case["probe"] == old["probe"] and case["onset"] == old["onset"]
        assert case["warmup_cycles"] == 0
        assert case["frames"] == old["frames"] and case["prefix"] == old["prefix"]
        assert case["trace_begin"] == old["onset"]-128 and case["trace_end"] == old["frames"]
        assert case["rows"] == case["trace_end"]-case["trace_begin"] == 16549
        assert [word(v) for v in case["initial"]] == [word(v) for v in old["initial_Output_Fatness_Color_Gain"]]
        assert case["initial"][1:3] == [0., .25]
        assert case["event_frames"] == [old["prefix"]+168000] and case["event_values"] == [case["initial"]]
        assert case["input"] == {"path": old["input"]["path"], "sha256": old["input"]["declared_sha256"]}
        assert case["cache_by_repeat"] == {"A": {"path": old["actual_h0"]["path"], "sha256": old["actual_h0"]["declared_sha256"]}}
    assert len(columns()) == COLUMNS and [r["index"] for r in columns()] == list(range(COLUMNS))
    return p


def source_check():
    lock = read(OUT / "SOURCE-LOCK.json"); verify(lock["files"])
    r = refs()
    for value in r.values():
        if isinstance(value, dict) and "path" in value:
            assert sha(value["path"]) == value["sha256"]
    verify(read(r["instrumentation_preparation"]["path"])["files"])
    verify(read(r["original_references"]["path"])["toolchain_files"])
    assert not (Path(r["instrumented_model"]["path"]).parent / "OwnedStartupTrace.h").exists()
    assert sha(r["canonical_model"]["path"]) == "094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b"
    validate_plan()
    freeze = read(OUT / "FROZEN-BEFORE.json")
    assert freeze["source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
    assert freeze["canonical_head"] == lock["Root_supplied_current_HEAD"]
    product_runtime_check(freeze["canonical_head"])
    review = freeze["independent_source_review"]
    assert sha(review["path"]) == review["sha256"]
    data = read(review["path"])
    assert data["all_required_source_controls_pass"] is True and data["source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
    assert data["zero_state_source_argument_accepted"] is True
    return freeze


def product_runtime_check(expected_head):
    """Future read-only audit; source preparation does not call this function."""
    reference = refs()["accepted_runtime_baseline"]
    old = read(reference["path"])
    accepted = {r["path"]: r for r in old["unchanged_runtime_files"]}; assert len(accepted) == 57
    def git(*args):
        return subprocess.check_output(["/usr/bin/git", "-C", str(CANONICAL), *args])
    def protected(name):
        return not name.endswith(".md") and (name.startswith("plugins/Fatstack/") or name.startswith("desktop/")
            or name.startswith("mpc-skin/plugins/Fatstack/") or name in {"mpc-skin/build_skin.py", "mpc-skin/sync_core.py", "mpc-skin/CORE-SYNC.json"})
    assert git("rev-parse", "HEAD").decode().strip() == expected_head
    tree = {}
    for entry in git("ls-tree", "-rz", "HEAD").split(b"\0"):
        if not entry: continue
        meta, name = entry.split(b"\t", 1); name = name.decode(); mode, kind, oid = meta.decode().split()
        if protected(name):
            assert kind == "blob"; tree[name] = (mode, oid)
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
    r = read(metadata["path"]); verify(r["files"])
    observed = {"executable": str(Path(sys.executable).resolve()), "version": sys.version,
                "machine": platform.machine(), "pointer_bits": struct.calcsize("P")*8,
                "numpy_version": importlib.metadata.version("numpy"), "scipy_version": importlib.metadata.version("scipy")}
    assert observed == r["identity"] and not sys.flags.optimize
    for folder, expected in r["package_file_sets"].items():
        actual = sorted(str(p.resolve()) for p in Path(folder).rglob("*")
                        if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc")
        assert actual == expected
    return {"manifest_sha256": metadata["sha256"], "files": len(r["files"]), "identity": observed}


def compile_receipt(history):
    assert history in HISTORIES
    return OUT / ("COMPILE-"+history+".json")


def model_lock(history):
    value = read(compile_receipt(history)); ref = refs()
    assert value["source_freeze_sha256"] == sha(OUT / "FROZEN-BEFORE.json")
    assert value["history"] == history and value["returncode"] == 0 and value["compile_only"] is True
    assert value["command"] == read(OUT / "BUILD-COMMANDS.json")["commands"][history]
    assert value["model_sha256"] == ref["instrumented_model"]["sha256"]
    assert value["bridge_sha256"] == ref["instrumented_bridge"]["sha256"]
    assert value["range_header_sha256"] == sha(OUT / "ranges" / history / "OwnedStartupTrace.h")
    assert value["library_file"] == str(OUT / "build" / history / "render.dylib")
    assert sha(value["library_file"]) == value["library_sha256"] and sha(value["log_file"]) == value["log_sha256"]
    return value


def go(stage, snapshot=False):
    assert stage in ("build", "render", "compare")
    frozen = source_check(); a = read(OUT / ("ROOT-GO-"+stage+".json"))
    assert a["stage"] == stage and a["authorized"] is True
    assert a["source_freeze_sha256"] == sha(OUT / "FROZEN-BEFORE.json")
    assert a["source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
    assert a["independent_source_review"] == frozen["independent_source_review"]
    if stage in ("render", "compare"):
        assert set(a["compile_receipt_sha256"]) == set(HISTORIES)
        for h in HISTORIES:
            assert a["compile_receipt_sha256"][h] == sha(compile_receipt(h)); model_lock(h)
        assert a["build_runtime_receipt_sha256"] == sha(OUT / "RUNTIME-build.json")
        build_runtime = read(OUT / "RUNTIME-build.json")
        assert build_runtime["all_pass"] is True and build_runtime["call_error"] is None
        assert build_runtime["source_freeze_sha256"] == sha(OUT / "FROZEN-BEFORE.json")
    if stage == "compare":
        assert a["render_receipt_sha256"] == sha(OUT / "RECEIPT-render.json")
        result = read(OUT / "RECEIPT-render.json"); verify(result["files"])
        assert result["source_freeze_sha256"] == sha(OUT / "FROZEN-BEFORE.json")
        assert len(result["rows"]) == 40 and result["ON_records"] == result["OFF_records"] == 20
        assert result["all20_ON_fullrecord_cache_words_exact"] is True
        assert result["all20_OFF_fullrecord_cache_words_exact"] is True
        assert result["all20_ON_OFF_fullaudio_word_exact"] is True
        assert result["all_instrumentation_controls_pass"] is True and result["all_pass"] is True
        assert a["render_runtime_receipt_sha256"] == sha(OUT / "RUNTIME-render.json")
        render_runtime = read(OUT / "RUNTIME-render.json")
        assert render_runtime["all_pass"] is True and render_runtime["call_error"] is None
        assert render_runtime["source_freeze_sha256"] == sha(OUT / "FROZEN-BEFORE.json")
    before = runtime_check()
    if snapshot:
        with (OUT / ("AUTHORIZATION-"+stage+".json")).open("xb") as stream:
            stream.write((OUT / ("ROOT-GO-"+stage+".json")).read_bytes())
    return before


def finish_runtime(stage, before, destination, call_error=None):
    after = None; error = None
    try:
        source_check(); after = runtime_check()
    except BaseException as exception:
        error = repr(exception)
    passed = error is None and before == after
    dump(destination, {"stage": stage, "source_freeze_sha256": sha(OUT / "FROZEN-BEFORE.json"),
         "before": before, "after": after, "call_error": call_error, "runtime_error": error, "all_pass": passed})
    assert passed, ("Post-attempt source/runtime verification failed", error)


def expected_timing(case):
    rows = []; offset = event = 0; events = case["event_frames"]
    while offset < case["frames"]:
        while event < len(events) and events[event] == offset:
            event += 1
        end = min(offset+case["block"], case["frames"])
        if event < len(events):
            end = min(end, events[event])
        assert end > offset
        for chunk in range(offset, end, 64):
            length = min(64, end-chunk)
            for frame in range(max(chunk, case["trace_begin"]), min(chunk+length, case["trace_end"])):
                rows.append([frame, offset, end-offset, chunk, length, frame-chunk])
        offset = end
    assert len(rows) == case["rows"]
    return rows
