"""Record the independent manual source review; standard-library metadata only."""
from pathlib import Path
import hashlib
import json

OUT = Path(__file__).resolve().parent
PACKET = OUT.parent / "static-carrier-trace"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path, value):
    with Path(path).open("x") as stream:
        stream.write(json.dumps(value, indent=2, allow_nan=False) + "\n")


assert sha(PACKET / "SOURCE-PREPARATION.json") == "3fd25e564accaea02eeba799e2e6e3fb258a24e09659d33d4f67b2da81cd8770"
assert sha(PACKET / "SOURCE-LOCK.json") == "b1dcece4f8364421a7560828976e8a9b8d7e930ac44f5a414a741914679c4321"
assert sha(OUT / "check_source_metadata.py") == "3d11443443817b4017e9d231d96bbc1e8050204d317561c37b53ee399dbdd10e"
assert sha(OUT / "SOURCE-CHECKS.json") == "8fdba909242d4844cc548f2895136e1b93bfa08293b1f4c5f0a9a971c28bf756"
review = {
    "status": "INDEPENDENT_SOURCE_REVIEW_PASS_NO_EXECUTION_AUTHORITY",
    "source_preparation_sha256": sha(PACKET / "SOURCE-PREPARATION.json"),
    "source_lock_sha256": sha(PACKET / "SOURCE-LOCK.json"),
    "all_required_source_controls_pass": True,
    "zero_state_source_argument_accepted": True,
    "zero_state_source_argument_scope": "Owned Color LEFT preprobe memories only, conditional on full positive-zero preprobe input, valid static finite coefficient domain, nearest rounding, unchanged reset/order/source and fidelity premises. No memory observation.",
    "RIGHT_memories_and_linked_downstream_whole_plugin_carriers_not_excluded": True,
    "no_reference_internal_state_coefficient_or_topology_claim": True,
    "reviewed_controls": {
        "two_header_range_changes_only_reused_model_bridge_bytes": True,
        "two_strict_build_commands_overlay_and_output_delta_only": True,
        "all20_original_static_cases_initial_words_events_and_file_metadata": True,
        "40_fresh_OFF_then_ON_workers_no_repeat_claim": True,
        "file_backed_guarded_failure_buffers_before_CDLL": True,
        "native_timeout_nonzero_and_partial_evidence_retention_no_retry": True,
        "all40_full_cache_word_parities_and20_ON_OFF_equalities_before_compare": True,
        "all76_columns_both_channels_entire_window_and_pulse_comparison": True,
        "stage_GOs_compile_source_runtime_receipt_bindings": True,
        "post_attempt_source_runtime_and_protected57_file_guards": True,
        "limited_conditional_LEFT_source_induction": True,
    },
    "independent_source_metadata_checks": {"path": str(OUT / "SOURCE-CHECKS.json"), "sha256": sha(OUT / "SOURCE-CHECKS.json")},
    "review_text": {"path": str(OUT / "REVIEW.md"), "sha256": sha(OUT / "REVIEW.md")},
    "blockers": [],
    "producer_edits_requested": [],
    "no_prepared_import_compile_DSP_PCM_trace_Git_GO_or_device_execution": True,
}
dump(OUT / "SOURCE-REVIEW.json", review)
files = {str(OUT / name): sha(OUT / name) for name in (
    "check_source_metadata.py", "record_review.py", "SOURCE-CHECKS.json", "REVIEW.md", "SOURCE-REVIEW.json")}
dump(OUT / "FINAL-RECEIPT.json", {"status": "SOURCE_REVIEW_COMPLETE_PASS", "files": files,
    "source_preparation_sha256": review["source_preparation_sha256"], "source_lock_sha256": review["source_lock_sha256"],
    "no_execution_authority": True, "source_review_only": True})
print(json.dumps({"review_sha256": sha(OUT / "SOURCE-REVIEW.json"), "review_text_sha256": sha(OUT / "REVIEW.md"),
    "receipt_sha256": sha(OUT / "FINAL-RECEIPT.json")}, indent=2))
