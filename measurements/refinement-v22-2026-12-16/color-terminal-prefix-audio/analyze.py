"""Root-gated external-prefix-audio public observation; no acquisition or work on import."""
from pathlib import Path
import sys

sys.dont_write_bytecode = True
ROLES = ("native", "reference")
REPEATS = ("A", "B")
PAIRS = (("active", "initial25_conditioned", "descend100_to25_conditioned"),
         ("silent", "initial25_silent_prefix", "descend100_to25_silent_prefix"))


def snapshot(common, cases):
    paths = [Path(common.output(role, case, repeat)) for role in ROLES for case in cases for repeat in REPEATS]
    assert len(paths) == len(set(paths)) == 20
    return {str(p): common.sha(p) for p in paths}


def analyze(common, refs, pins, cases, partial):
    import numpy as np
    from scipy.io import wavfile
    legacy = common.module(refs["legacy_analysis"]); legacy.NP, legacy.WAV = np, wavfile
    inherited_metric = legacy.metric

    def metric(a, b, begin, channel=None, frame_label="absolute_frame"):
            result = inherited_metric(a, b, begin, channel, frame_label)
            difference = a.astype(np.float64) - b.astype(np.float64)
            nonzero = np.flatnonzero(difference.ravel(order="C") != 0)
            result["numeric_nonzero_count"] = int(len(nonzero))
            result["first_numeric_difference"] = None
            if len(nonzero):
                index = int(nonzero[0]); channels = a.shape[1] if a.ndim == 2 else 1
                word_type = np.uint32 if a.dtype.itemsize == 4 else np.uint64
                result["first_numeric_difference"] = {
                    "word_index_in_scored_window": index, frame_label: begin + index // channels,
                    "channel": index % channels if channel is None else channel,
                    "a_word": f"0x{int(a.view(word_type).ravel(order='C')[index]):0{a.dtype.itemsize*2}x}",
                    "b_word": f"0x{int(b.view(word_type).ravel(order='C')[index]):0{b.dtype.itemsize*2}x}",
                    "a_float_hex": float(a.ravel(order="C")[index]).hex(),
                    "b_float_hex": float(b.ravel(order="C")[index]).hex()}
            return result

    legacy.metric = metric
    scores = legacy.scores
    folder = common.OUT / "analysis"; folder.mkdir(exist_ok=False)
    by_name = {case["name"]: case for case in cases}; assert len(by_name) == len(cases) == 5
    original = by_name["original_cache_control"]; assert original["frames"] == 624000
    for _, initial, descending in PAIRS:
        assert by_name[initial]["frames"] == by_name[descending]["frames"] == 1488000
        assert by_name[initial]["fixed_analysis_intervals"] == by_name[descending]["fixed_analysis_intervals"]
    assert by_name[PAIRS[0][1]]["fixed_analysis_intervals"] == by_name[PAIRS[1][1]]["fixed_analysis_intervals"]
    data = {}; primary = partial["primary_native_reference"] = []; repeats = partial["AB_complete_controls"] = []
    for case in cases:
        for repeat in REPEATS:
            for role in ROLES:
                p = common.output(role, case, repeat)
                data[role, case["name"], repeat] = common.load(p, case, pins[str(p)])
            primary.append({"case": case["name"], "repeat": repeat,
                "difference": "native minus reference; complete raw recording",
                "scores": scores(data["native", case["name"], repeat], data["reference", case["name"], repeat], case)})
        for role in ROLES:
            repeats.append({"role": role, "case": case["name"], "difference": "A minus B",
                "scores": scores(data[role, case["name"], "A"], data[role, case["name"], "B"], case)})
    path = partial["same_prefix_Color_path_contrasts"] = []
    prefix = partial["same_Color_path_prefix_audio_contrasts"] = []
    interaction = partial["prefix_audio_by_Color_path_interactions_Float64_diagnostic"] = []
    for role in ROLES:
        for repeat in REPEATS:
            for kind, initial, descending in PAIRS:
                path.append({"role": role, "repeat": repeat, "prefix_kind": kind,
                    "difference": descending + " minus " + initial,
                    "scores": scores(data[role, descending, repeat], data[role, initial, repeat], by_name[initial]),
                    "same_terminal_controls_do_not_imply_equal_private_audio_state": True})
            for active, silent in zip(PAIRS[0][1:], PAIRS[1][1:]):
                prefix.append({"role": role, "repeat": repeat, "active_case": active, "silent_case": silent,
                    "difference": "active-prefix output minus silent-prefix output, common original coordinates",
                    "scores": scores(data[role, active, repeat], data[role, silent, repeat], by_name[active]),
                    "input_prefix_intentionally_differs_fullstream_not_accuracy_score": True})
            da = data[role, PAIRS[0][2], repeat].astype(np.float64) - data[role, PAIRS[0][1], repeat].astype(np.float64)
            ds = data[role, PAIRS[1][2], repeat].astype(np.float64) - data[role, PAIRS[1][1], repeat].astype(np.float64)
            interaction.append({"role": role, "repeat": repeat,
                "difference": "RN64(desc_active-initial_active) minus RN64(desc_silent-initial_silent)",
                "scores": scores(da, ds, by_name[PAIRS[0][1]]),
                "derived_Float64_words_not_original_Float32_audio_or_exact_rational_cancellation": True,
                "secondary_diagnostic_never_subtracted_from_primary_accuracy": True})
    assert len(primary) == len(repeats) == 10 and len(path) == len(prefix) == 8 and len(interaction) == 4
    ab_exact = all(r["scores"]["full"]["stereo"]["word_exact"] for r in repeats)
    ref = [r for r in path if r["role"] == "reference"]
    observed = {kind: {name: {
        "numeric_sensitive_pairs": sum(r["scores"]["windows"][name]["stereo"]["peak_FS"] > 0 for r in ref if r["prefix_kind"] == kind),
        "word_sensitive_pairs": sum(not r["scores"]["windows"][name]["stereo"]["word_exact"] for r in ref if r["prefix_kind"] == kind)}
        for name in by_name[PAIRS[0][1]]["fixed_analysis_intervals"]} for kind in ("active", "silent")}
    if not ab_exact:
        disposition = "HOLD_OBSERVATION_REQUIRED_COMPLETE_AB_CONTROL_FAILED"
    elif observed["silent"]["original_suffix"]["numeric_sensitive_pairs"]:
        disposition = "NONZERO_EXTERNAL_PREFIX_AUDIO_NOT_NECESSARY_FOR_OBSERVED_REFERENCE_SUFFIX_PATH_CONTRAST_HERE"
    elif observed["silent"]["original_suffix"]["word_sensitive_pairs"]:
        disposition = "OBSERVED_REFERENCE_SILENT_PREFIX_SUFFIX_PATH_DIFFERENCE_WORD_ONLY_NO_NUMERIC_AMPLITUDE_CLAIM"
    else:
        disposition = "OBSERVED_REFERENCE_SUFFIX_NUMERIC_AND_WORD_PATH_CONTRAST_ABSENT_AFTER_SILENT_PREFIX_HERE"
    result = {"prior_exact_isolation_gate_remains_FAILED": True,
        "known_prior_native_stereo_residuals_never_subtracted": common.read(common.OUT / "ADOPTION.json")["known_native_stereo_residuals"],
        "new_native_path_equality_not_required_or_inferred": True,
        "silent_input_prefix_does_not_assert_zero_plugin_output_or_private_inactivity": True,
        **partial, "all10_AB_pairs_complete_word_exact": ab_exact,
        "all_required_observational_controls_pass": ab_exact,
        "original_and_active_exact_cache_input_activity_metadata_and_postruntime_controls_bound_by_authorize": True,
        "reference_path_sensitivity_by_prefix_kind": observed, "disposition": disposition,
        "complete_raw_stereo_perchannel_fixedwindow_scores_primary": True,
        "no_fit_alignment_gain_normalization_or_residual_subtraction_from_primary": True,
        "no_private_control_coefficient_or_stage_ownership_inference": True,
        "no_sonic_identity_candidate_acceptance_or_production_change_claim": True}
    common.dump(folder / "RESULTS.json", result)
    common.dump(folder / "INTERPRETATION.json", {"disposition": disposition,
        "reference_path_sensitivity_by_prefix_kind": observed,
        "prior_exact_isolation_gate_remains_FAILED": True,
        "known_prior_native_stereo_residuals": result["known_prior_native_stereo_residuals_never_subtracted"],
        "scope": "Necessity of nonzero externally supplied prefix audio in these fixed public histories only; a silent prefix does not prove zero private inputs/states or control-only causality. Internal forcing, filters, envelopes, lifecycle and control carryover remain possible.",
        "all_complete_primary_accuracy_failures_retained": True,
        "interaction_is_labeled_rounded_Float64_diagnostic_not_private_component_extraction": True})
    assert ab_exact, "Complete AB control failed; observation held."
    return result


def main():
    import common
    refs = common.authorize("analysis"); before = common.environment_check(); partial = {}; pins = {}; error = None; result = None
    try:
        cases = common.cases(); pins = snapshot(common, cases)
        common.dump(common.OUT / "ANALYSIS-INPUTS.json", {"files": pins, "legacy_analysis": refs["legacy_analysis"],
            "all20_raw_outputs_snapshotted_before_decode": True})
        result = analyze(common, refs, pins, cases, partial)
    except BaseException as exception:
        error = repr(exception)
        common.dump(common.OUT / "FAILURE-analysis.json", {"error": error, "partial_results": partial,
            "retained_files": common.inventory(common.OUT / "analysis"), "no_retry_or_partial_result_rescue": True})
        raise
    finally:
        verify_error = None
        try: common.verify(pins)
        except BaseException as exception: verify_error = repr(exception)
        common.environment_finish("analysis", before, error or verify_error)
        if verify_error is not None: raise RuntimeError("Post-analysis output binding failed: " + verify_error)
    common.dump(common.OUT / "COMPLETE-analysis.json", {
        "source_lock_sha256": common.sha(common.OUT / "SOURCE-LOCK.json"),
        "source_freeze_sha256": common.sha(common.OUT / "FROZEN-BEFORE.json"),
        "adoption_sha256": common.sha(common.OUT / "ADOPTION.json"),
        "Root_GO_sha256": common.sha(common.OUT / "ROOT-GO-analysis.json"),
        "analysis_inputs_sha256": common.sha(common.OUT / "ANALYSIS-INPUTS.json"),
        "results_sha256": common.sha(common.OUT / "analysis/RESULTS.json"),
        "interpretation_sha256": common.sha(common.OUT / "analysis/INTERPRETATION.json"),
        "runtime_sha256": common.sha(common.OUT / "RUNTIME-analysis.json"),
        "retained_analysis_files": common.inventory(common.OUT / "analysis"),
        "all_required_observational_controls_pass": result["all_required_observational_controls_pass"],
        "prior_exact_isolation_gate_remains_FAILED": True, "disposition": result["disposition"]})
    print(result["disposition"], flush=True)


if __name__ == "__main__": main()
