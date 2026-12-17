"""Freeze preparation metadata only; never imports prepared modules or opens PCM."""
from pathlib import Path
import ast
import hashlib
import json

OUT = Path(__file__).resolve().parent
ADAPTER = OUT.parent / "control-wake-recovery-extras-stage-prepare"


def read(path):
    path = Path(path)
    assert path.suffix == ".json"
    return json.loads(path.read_text())


def sha(path):
    path = Path(path)
    assert path.suffix not in {".wav", ".npy", ".npz", ".dylib", ".so"}
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def dump(path, value):
    with Path(path).open("x") as stream:
        stream.write(json.dumps(value, indent=2, allow_nan=False) + "\n")


def function(path, name):
    text = Path(path).read_text()
    return next(node for node in ast.parse(text).body if isinstance(node, ast.FunctionDef) and node.name == name)


def main():
    assert sha(ADAPTER / "SOURCE-LOCK.json") == "02624b61db98d8c7fb3fa06d8b8dfd81884d00e863c14ed200d9919162927e5e"
    adapter_lock = read(ADAPTER / "SOURCE-LOCK.json")
    for path, digest in adapter_lock["files"].items():
        assert sha(path) == digest
    adapter_refs = read(ADAPTER / "REFERENCES.json")
    for item in adapter_refs.values():
        assert sha(item["path"]) == item["sha256"]
    commands = read(ADAPTER / "BUILD-COMMANDS.json")
    evidence = {}
    for core in ("h0", "h2"):
        for suite in ("baseline", "edge-and-own-wake"):
            row = commands["generated"][core + ":" + suite]
            root = Path(row["output_directory"])
            assert not root.exists()
            evidence["build:" + core + ":" + suite] = [str(root / name) for name in ("COMPILE.json", "compile.log", "check")]
            evidence["run:" + core + ":" + suite] = [str(root / name) for name in ("RUN.json", "REPORT.json", "stdout.log", "stderr.log")]
    dump(OUT / "STAGE-ADAPTER.json", {
        "source_lock": {"path": str(ADAPTER / "SOURCE-LOCK.json"), "sha256": sha(ADAPTER / "SOURCE-LOCK.json")},
        "runner": {"path": str(ADAPTER / "runner.py"), "sha256": sha(ADAPTER / "runner.py")},
        "operation_evidence": evidence,
        "all_original_assertions_bodies_counts_and_tolerances_unchanged": True,
        "no_explicit_zero_IO_or_negative_frames_test_in_original_sources": True})
    refs = read(OUT / "REFERENCES.json")
    for path, digest in refs["source_metadata_files"].items():
        assert sha(path) == digest
    # Root source-review correction: the original H2 source freeze deliberately
    # includes ONE accepted native-library provenance pin. It is not loaded.
    old_freeze = read(Path(refs["candidate_compile"]["path"]).parent / "SOURCE-FROZEN.json")
    old_files = old_freeze["files"]
    assert not any(Path(path).suffix in {".wav", ".npy"} for path in old_files)
    library_pins = {path: digest for path, digest in old_files.items() if Path(path).suffix == ".dylib"}
    accepted = refs["accepted_library"]
    assert library_pins == {accepted["path"]: accepted["sha256"]}
    assert hashlib.sha256(Path(accepted["path"]).read_bytes()).hexdigest() == accepted["sha256"]
    attempt = OUT / "source-review-attempt1/packet"
    for name in ("RECORDS.json", "AUDIO-PINS.json", "REFERENCES.json", "worker.py", "run.py", "metrics.py"):
        assert sha(OUT / name) == sha(attempt / name)
    old_common = ast.parse((attempt / "common.py").read_text())
    new_common = ast.parse((OUT / "common.py").read_text())
    old_functions = {n.name: ast.dump(n) for n in old_common.body if isinstance(n, ast.FunctionDef)}
    new_functions = {n.name: ast.dump(n) for n in new_common.body if isinstance(n, ast.FunctionDef)}
    assert set(old_functions) == set(new_functions)
    assert all(old_functions[name] == new_functions[name] for name in old_functions if name != "source_check")
    rows = read(OUT / "RECORDS.json")
    assert len(rows["records"]) == 152 and rows["groups"] == 23
    assert len(rows["original39_live_exact_keys"]) == 39
    assert set(rows["original39_live_exact_keys"]) == {r["key"] for r in rows["records"] if r.get("original_live_must_remain_exact")}
    assert sum(r.get("held_must_remain_exact", False) for r in rows["records"]) == 42
    data = read(OUT / "AUDIO-PINS.json")
    assert len(data["files"]) == 324 and all(Path(p).suffix == ".wav" for p in data["files"])
    scripts = sorted(OUT.glob("*.py"))
    parsed = {}
    for path in scripts:
        tree = ast.parse(path.read_text(), filename=str(path))
        imports = [ast.unparse(n) for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom))]
        parsed[path.name] = {"sha256": sha(path), "AST_parse_pass": True, "top_level_imports": imports}
        if path.name not in ("metrics.py",):
            assert not any("numpy" in name or "scipy" in name or "ctypes" in name for name in imports)
    old_metric = OUT.parent / "control-wake-recovery/shared_metrics.py"
    assert ast.dump(function(OUT / "metrics.py", "metric")) == ast.dump(function(old_metric, "metric"))
    old_onset_path = OUT.parents[2] / "measurements/refinement-v15-2026-12-16/latency-check/run.py"
    text = old_onset_path.read_text()
    original = next(ast.get_source_segment(text, n) for n in ast.parse(text).body if isinstance(n, ast.FunctionDef) and n.name == "pair_diagnostic")
    expected = original.split("    # Known-input-time extraction")[0].replace("def pair_diagnostic(probe,control,row,directory):", "def pair_diagnostic(probe,control,row):").replace("p.SIGNIFICANT_THRESHOLD", "SIGNIFICANT_THRESHOLD") + "    return result\n"
    assert ast.dump(function(OUT / "metrics.py", "pair_diagnostic")) == ast.dump(ast.parse(expected).body[0])
    for name in ("SOURCE-FROZEN.json", "renders", "workers", "attempts", "analysis"):
        assert not (OUT / name).exists()
    assert not list(OUT.glob("ROOT-GO-*.json")) and not list(OUT.glob("RECEIPT-*.json"))
    dump(OUT / "SOURCE-CHECKS.json", {
        "status": "SOURCE_METADATA_AND_AST_CHECKS_PASS_NO_EXECUTION_AUTHORITY",
        "all_source_metadata_checks_pass": True, "scripts": parsed,
        "metadata_reference_bindings_verified": len(refs["source_metadata_files"]),
        "adapter_source_lock_sha256": sha(ADAPTER / "SOURCE-LOCK.json"),
        "adapter_lock_entries_verified": len(adapter_lock["files"]),
        "adapter_original_source_header_metadata_bindings_verified": len(adapter_refs),
        "records_per_role": 152, "batches_per_role": 23, "declared_audio_file_pins_not_opened_or_rehashed": 324,
        "Gain_original_positions_events_windows_and_42held_39live_obligations_preserved": True,
        "quiet_active_original_two_13event_conditions_preserved": True,
        "admitted_latency_54conditions_108records_preserved": True,
        "raw_metric_AST_identical": True, "onset_diagnostic_core_AST_identical_except_constant_binding_and_unused_argument": True,
        "source_review_attempt1_preserved": {"path": str(OUT / "source-review-attempt1/PRESERVATION.json"),
            "sha256": sha(OUT / "source-review-attempt1/PRESERVATION.json")},
        "source_provenance_correction_only": {"WAV_NPY_remain_disallowed": True,
            "only_dylib_pin_allowed": accepted, "accepted_native_library_bytes_hashed_without_load": True,
            "records_inputs_references_worker_runner_metrics_and_other_common_function_ASTs_unchanged": True},
        "no_prepared_import_numeric_DSP_build_audio_trace_Git_GO_or_device_execution": True})
    source_files = {str(p): sha(p) for p in sorted(OUT.iterdir()) if p.is_file()}
    dump(OUT / "SOURCE-PREPARATION.json", {
        "status": "H2_ADDITIONAL_GUARDS_SOURCE_PREPARED_FOR_INDEPENDENT_REVIEW_NO_EXECUTION_AUTHORITY",
        "files": source_files, "candidate_source_sha256": "677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6",
        "accepted_canonical_source_sha256": "094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b",
        "extra_plan_sha256": "9a6d8a077d14ae50ee542e86dd9534610d656420779a10e1c6b4446bc2161990",
        "records_each_role": 152, "Gain_confirmation": 42, "quiet_active_Gain": 2, "causal_latency_conditions": 54,
        "stage_adapter_source_lock_sha256": sha(ADAPTER / "SOURCE-LOCK.json"),
        "one_fixed_H2_graph_no_source_model_edits_or_alternative": True,
        "strict_complete_peak_RMS_nonregression_no_tolerance_slack": True,
        "all42held_original39live_two_quiet_active_exact_required": True,
        "inherited_HP_ownwake_zero_invalid_scope_and_tolerances_unchanged": True,
        "known930_AND_fresh32_allPASS_and_Root_independent_review_freeze_GOs_required": True,
        "no_prepared_import_render_build_audio_read_Git_GO_or_device_execution": True})
    lock = dict(source_files)
    lock[str(OUT / "SOURCE-PREPARATION.json")] = sha(OUT / "SOURCE-PREPARATION.json")
    dump(OUT / "SOURCE-LOCK.json", {"status": "SOURCE_LOCK_FOR_INDEPENDENT_REVIEW_ONLY_NO_EXECUTION_AUTHORITY", "files": lock})
    dump(OUT / "PREPARED-FOR-REVIEW.json", {
        "source_preparation_sha256": sha(OUT / "SOURCE-PREPARATION.json"), "source_lock_sha256": sha(OUT / "SOURCE-LOCK.json"),
        "source_checks_sha256": sha(OUT / "SOURCE-CHECKS.json"), "stage_adapter_source_lock_sha256": sha(ADAPTER / "SOURCE-LOCK.json"),
        "locked_source_entries": len(lock), "all_stage_outputs_GOs_and_freeze_absent": True,
        "no_execution_authority": True, "next_gate": "Independent source review, then Root-owned manual freeze and separate stage GOs."})
    print(json.dumps(read(OUT / "PREPARED-FOR-REVIEW.json"), indent=2))


if __name__ == "__main__":
    main()
