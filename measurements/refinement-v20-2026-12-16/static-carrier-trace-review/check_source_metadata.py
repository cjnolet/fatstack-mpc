"""Independent source/metadata review; never imports the prepared experiment."""
from pathlib import Path
import ast
import hashlib
import json
import struct

OUT = Path(__file__).resolve().parent
PACKET = OUT.parent / "static-carrier-trace"
EXPECTED_PREPARATION = "3fd25e564accaea02eeba799e2e6e3fb258a24e09659d33d4f67b2da81cd8770"
EXPECTED_LOCK = "b1dcece4f8364421a7560828976e8a9b8d7e930ac44f5a414a741914679c4321"


def sha(path):
    path = Path(path)
    assert path.suffix.lower() not in {".wav", ".npy", ".npz", ".dylib", ".so"}, path
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def read(path):
    path = Path(path)
    assert path.suffix == ".json"
    return json.loads(path.read_text())


def dump(path, value):
    with Path(path).open("x") as stream:
        stream.write(json.dumps(value, indent=2, allow_nan=False) + "\n")


def main():
    assert sha(PACKET / "SOURCE-PREPARATION.json") == EXPECTED_PREPARATION
    assert sha(PACKET / "SOURCE-LOCK.json") == EXPECTED_LOCK
    prep = read(PACKET / "SOURCE-PREPARATION.json")
    lock = read(PACKET / "SOURCE-LOCK.json")
    expected_map = dict(prep["files"])
    expected_map[str(PACKET / "SOURCE-PREPARATION.json")] = EXPECTED_PREPARATION
    assert lock["files"] == expected_map and len(expected_map) == 14
    for path, digest in lock["files"].items():
        assert sha(path) == digest, path
    refs = read(PACKET / "REFERENCES.json")
    checked_refs = {}
    for key, value in refs.items():
        if isinstance(value, dict) and "path" in value:
            assert sha(value["path"]) == value["sha256"], key
            checked_refs[key] = value
    original_prep = read(refs["instrumentation_preparation"]["path"])
    assert len(original_prep["files"]) == 39
    for path, digest in original_prep["files"].items():
        assert sha(path) == digest, path
    original_refs = read(refs["original_references"]["path"])
    assert len(original_refs["toolchain_files"]) == 3
    for path, digest in original_refs["toolchain_files"].items():
        assert sha(path) == digest, path
    assert refs["canonical_model"]["sha256"] == "094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b"
    assert refs["instrumented_model"]["sha256"] == "728a9ed3faf0df6e0e54b31ea60754ab4c3c27cd8dd886cd67d6eae55cb014e4"
    assert refs["instrumented_bridge"]["sha256"] == "40a76571f641e6ad12ecda02e68fa286f8d6faab046d3b95bc89160bafbf09d4"
    assert lock["Root_supplied_current_HEAD"] == prep["Root_supplied_current_HEAD"] == "3eb5d09601d5eebfab872996935c2fed640585ee"
    ast_results = {}
    texts = {}
    for name in ("common.py", "worker.py", "run.py"):
        text = (PACKET / name).read_text()
        texts[name] = text
        tree = ast.parse(text, filename=name)
        imports = [ast.unparse(node) for node in tree.body if isinstance(node, (ast.Import, ast.ImportFrom))]
        assert not any(term in "\n".join(imports) for term in ("numpy", "scipy", "ctypes"))
        ast_results[name] = {"sha256": sha(PACKET / name), "AST_parse_pass": True, "top_level_imports": imports}
    plan = read(PACKET / "TRACE-PLAN.json")
    rows = read(refs["static_metadata"]["path"])["records"]
    old = {r["key"]: r for r in rows}
    assert len(plan["cases"]) == len(old) == 20
    assert plan["repeats"] == ["A"] and plan["modes"] == ["off", "on"]
    assert plan["ON_records"] == plan["OFF_records"] == 20
    assert {r["key"] for r in plan["cases"]} == set(old)
    assert len({r["name"] for r in plan["cases"]}) == 20
    pairs = set()
    windows = {"cold": (239872, 256421), "silent-first": (1007872, 1024421)}
    for case in plan["cases"]:
        row = old[case["key"]]
        assert (case["history"], case["scalar"], case["probe"], case["onset"], case["frames"], case["prefix"]) == (
            row["history"], row["scalar"], row["probe"], row["onset"], row["frames"], row["prefix"])
        assert case["rate"] == 96000 and case["block"] == 128 and case["warmup_cycles"] == 0
        assert tuple((case["trace_begin"], case["trace_end"])) == windows[case["history"]]
        assert case["trace_begin"] == case["onset"] - 128 and case["trace_end"] == case["frames"]
        assert case["rows"] == case["trace_end"] - case["trace_begin"] == 16549
        assert [struct.pack("<f", v) for v in case["initial"]] == [struct.pack("<f", v) for v in row["initial_Output_Fatness_Color_Gain"]]
        assert case["initial"][1:3] == [0., .25]
        assert case["event_frames"] == [case["prefix"] + 168000]
        assert case["event_values"] == [case["initial"]]
        assert case["input"] == {"path": row["input"]["path"], "sha256": row["input"]["declared_sha256"]}
        assert case["cache_by_repeat"] == {"A": {"path": row["actual_h0"]["path"], "sha256": row["actual_h0"]["declared_sha256"]}}
        pairs.add((case["history"], case["scalar"], case["probe"]))
    assert pairs == {(h, s, p) for h in windows for s in ("quarter", "eighth") for p in (
        "zero.wav", "positive_full.wav", "negative_full.wav", "positive_half.wav", "negative_half.wav")}
    columns = read(refs["trace_columns"]["path"])["columns_fixed_order"]
    assert len(columns) == 76 and [r["index"] for r in columns] == list(range(76))
    assert len({r["name"] for r in columns}) == 76
    original_header = Path(refs["original_range_header"]["path"]).read_text()
    model = Path(refs["instrumented_model"]["path"])
    assert not (model.parent / "OwnedStartupTrace.h").exists()
    assert model.read_text().startswith('#include "OwnedStartupTrace.h"\n')
    commands = read(PACKET / "BUILD-COMMANDS.json")["commands"]
    original_command = read(refs["original_build_commands"]["path"])["commands"]["instrumented"]
    assert set(commands) == set(windows)
    for history, window in windows.items():
        actual_header = (PACKET / "ranges" / history / "OwnedStartupTrace.h").read_text()
        expected_header = original_header.replace("beginFrame=353024, endFrame=357434", f"beginFrame={window[0]}, endFrame={window[1]}")
        assert actual_header == expected_header and actual_header != original_header
        expected = list(original_command)
        at = expected.index("-I")
        expected[at:at] = ["-I", str(PACKET / "ranges" / history)]
        expected[-1] = str(PACKET / "build" / history / "render.dylib")
        assert commands[history] == expected
    for key in ("build", "render", "compare"):
        assert not (PACKET / ("ROOT-GO-" + key + ".json")).exists()
        assert not (PACKET / ("RUNTIME-" + key + ".json")).exists()
    for relative in ("FROZEN-BEFORE.json", "build", "renders", "attempts", "comparison", "RECEIPT-render.json"):
        assert not (PACKET / relative).exists(), relative
    worker, run, common = texts["worker.py"], texts["run.py"], texts["common.py"]
    assert worker.index('open_memmap(root / "audio.npy"') < worker.index('open_memmap(root / "trace-with-guards.npy"') < worker.index("ctypes.CDLL(lock")
    assert 'TIMEOUT = 1200' in common and 'timeout=c.TIMEOUT' in run
    assert 'for mode in c.MODES:' in run and 'for case in c.plan()["cases"]:' in run
    assert 'all20_ON_fullrecord_cache_words_exact' in common and 'all20_OFF_fullrecord_cache_words_exact' in common
    assert 'all20_ON_OFF_fullaudio_word_exact' in common and 'all_instrumentation_controls_pass' in common
    assert run.index('before = c.go(stage, snapshot=True)') < run.index('{"build": build, "render": render, "compare": compare}[stage]()')
    checks = {
        "status": "INDEPENDENT_SOURCE_METADATA_CHECKS_PASS_NO_EXECUTION_AUTHORITY",
        "all_source_metadata_checks_pass": True,
        "source_preparation_sha256": EXPECTED_PREPARATION,
        "source_lock_sha256": EXPECTED_LOCK,
        "locked_packet_source_files_verified": len(lock["files"]),
        "reused_instrumentation_source_files_verified": len(original_prep["files"]),
        "reused_toolchain_hashes_verified_without_execution": len(original_refs["toolchain_files"]),
        "references_verified": checked_refs,
        "AST_parse_only_no_prepared_imports": ast_results,
        "20_original_case_metadata_bindings_and_initial_Float32_words_verified": True,
        "PCM_and_trace_files_not_opened_even_for_hashing": True,
        "two_header_deltas_exact_range_only": True,
        "two_strict_build_commands_exact_overlay_and_output_only": True,
        "all_76_columns_retained": True,
        "future_stage_outputs_absent": True,
        "no_prepared_import_compile_DSP_PCM_trace_Git_or_device_execution": True,
    }
    dump(OUT / "SOURCE-CHECKS.json", checks)
    print(json.dumps({"all_source_metadata_checks_pass": True, "checks_sha256": sha(OUT / "SOURCE-CHECKS.json")}, indent=2))


if __name__ == "__main__":
    main()
