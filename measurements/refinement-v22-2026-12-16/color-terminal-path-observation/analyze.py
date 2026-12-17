"""Root-gated public terminal-Color observation; adopted native carryover remains explicit."""
from pathlib import Path
import sys

sys.dont_write_bytecode = True
ROLES = ("native", "reference")
REPEATS = ("A", "B")
CONTROL = "original_cache_control"
INITIAL = "initial25_conditioned"
DESCENDING = "descend100_to25_conditioned"
SUFFIX_BEGIN, SUFFIX_END = 864000, 1488000
LATE_BEGIN, FIRST100_END = 672000, 873600
CRITICAL = ("last2s_conditioning", "original_suffix")


def snapshot(common, cases):
    paths = [Path(common.output(role, case, repeat))
             for role in ROLES for case in cases for repeat in REPEATS]
    assert len(paths) == len(set(paths)) == 12
    return {str(path): common.sha(path) for path in paths}


def analyze(common, refs, pins, cases, partial):
    import numpy as np
    from scipy.io import wavfile
    legacy = common.module(refs["legacy_analysis"])
    legacy.NP, legacy.WAV = np, wavfile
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

    legacy.metric = metric  # Preserve inherited scores; add numeric locations alongside word locations.
    group, scores = legacy.group, legacy.scores
    folder = common.OUT / "analysis"; folder.mkdir(exist_ok=False)
    by_name = {case["name"]: case for case in cases}
    assert len(cases) == len(by_name) == 3 and set(by_name) == {CONTROL, INITIAL, DESCENDING}
    assert by_name[CONTROL]["frames"] == 624000
    expected = {"last2s_conditioning": [LATE_BEGIN, SUFFIX_BEGIN],
                "original_suffix": [SUFFIX_BEGIN, SUFFIX_END]}
    for name in (INITIAL, DESCENDING):
        assert by_name[name]["frames"] == SUFFIX_END
        assert all(by_name[name]["fixed_analysis_intervals"][key] == interval
                   for key, interval in expected.items())
    cross_windows = dict(by_name[INITIAL]["fixed_analysis_intervals"])
    for name, interval in by_name[DESCENDING]["fixed_analysis_intervals"].items():
        key = "descending_" + name if name in cross_windows and cross_windows[name] != interval else name
        cross_windows[key] = interval
    cross_case = {"frames": SUFFIX_END, "fixed_analysis_intervals": cross_windows}
    data = {}
    primary = partial["primary_native_reference"] = []
    repeats = partial["AB_complete_controls"] = []
    cross = partial["conditioned_cross_path"] = []
    secondary = partial["construction_suffix_control_correspondence"] = []
    for case in cases:
        for repeat in REPEATS:
            for role in ROLES:
                path = Path(common.output(role, case, repeat))
                data[role, case["name"], repeat] = common.load(path, case, digest=pins[str(path)])
            primary.append({"case": case["name"], "repeat": repeat,
                "difference": "native minus reference; complete original recording",
                "scores": scores(data["native", case["name"], repeat],
                                 data["reference", case["name"], repeat], case)})
        for role in ROLES:
            repeats.append({"role": role, "case": case["name"], "difference": "A minus B",
                "scores": scores(data[role, case["name"], "A"], data[role, case["name"], "B"], case)})
    for role in ROLES:
        for repeat in REPEATS:
            a, b = data[role, DESCENDING, repeat], data[role, INITIAL, repeat]
            cross.append({"role": role, "repeat": repeat,
                "difference": "descend100_to25_conditioned minus initial25_conditioned",
                "scores": scores(a, b, cross_case),
                "source_first100ms": group(a[SUFFIX_BEGIN:FIRST100_END], b[SUFFIX_BEGIN:FIRST100_END], SUFFIX_BEGIN),
                "source_post100ms": group(a[FIRST100_END:], b[FIRST100_END:], FIRST100_END),
                "identical_terminal_controls_do_not_assert_equal_private_audio_state": True})
            for name in (INITIAL, DESCENDING):
                suffix = data[role, name, repeat][SUFFIX_BEGIN:SUFFIX_END]
                control = data[role, CONTROL, repeat]
                assert suffix.shape == control.shape == (624000, 2)
                windows = {}
                for key, (lo, hi) in by_name[CONTROL]["fixed_analysis_intervals"].items():
                    windows[key] = {
                        "conditioned_absolute_frames": [SUFFIX_BEGIN + lo, SUFFIX_BEGIN + hi],
                        "control_absolute_frames": [lo, hi],
                        "scores": group(suffix[lo:hi], control[lo:hi], lo, "source_relative_frame")}
                secondary.append({"role": role, "conditioned_case": name, "repeat": repeat,
                    "difference": "conditioned suffix minus same-role original control",
                    "conditioned_absolute_frames": [SUFFIX_BEGIN, SUFFIX_END],
                    "control_absolute_frames": [0, 624000],
                    "full_corresponding_suffix": group(suffix, control, 0, "source_relative_frame"),
                    "original_control_declared_windows": windows,
                    "construction_defined_coordinates_not_fitted_alignment": True,
                    "secondary_not_a_replacement_raw_score_or_cross_duration_improvement": True})
    assert len(primary) == len(repeats) == 6 and len(cross) == 4 and len(secondary) == 8
    ab_exact = all(row["scores"]["full"]["stereo"]["word_exact"] for row in repeats)
    native_late_exact = all(row["scores"]["windows"][name]["stereo"]["word_exact"]
        for row in cross if row["role"] == "native" for name in CRITICAL)
    controls_pass = ab_exact and not native_late_exact  # Fixed adopted data retain the FAILED old isolation gate.
    reference = [row for row in cross if row["role"] == "reference"]

    def count(part, numeric):
        return sum((row[part]["stereo"]["peak_FS"] > 0 if numeric else
                    not row[part]["stereo"]["word_exact"]) for row in reference)

    counts = {}
    for name in ("full", *CRITICAL):
        rows = [row["scores"]["full"] if name == "full" else row["scores"]["windows"][name]
                for row in reference]
        counts[name] = {"word_sensitive_pairs": sum(not r["stereo"]["word_exact"] for r in rows),
                        "numeric_sensitive_pairs": sum(r["stereo"]["peak_FS"] > 0 for r in rows)}
    for name in ("source_first100ms", "source_post100ms"):
        counts[name] = {"word_sensitive_pairs": count(name, False), "numeric_sensitive_pairs": count(name, True)}
    if not controls_pass:
        disposition = "HOLD_OBSERVATION_REQUIRED_AB_OR_ADOPTION_FACT_CONTROL_FAILED"
    elif counts["original_suffix"]["numeric_sensitive_pairs"]:
        disposition = "OBSERVATIONAL_REFERENCE_TERMINAL_C25_ORIGINAL_SUFFIX_NUMERIC_PATH_DIFFERENCE"
    elif counts["last2s_conditioning"]["numeric_sensitive_pairs"]:
        disposition = "OBSERVATIONAL_REFERENCE_LATE_CONDITIONING_NUMERIC_PATH_DIFFERENCE_WITH_NUMERIC_SUFFIX_EQUAL"
    elif any(counts[name]["word_sensitive_pairs"] for name in CRITICAL):
        disposition = "OBSERVATIONAL_REFERENCE_CRITICAL_WINDOW_WORD_ONLY_DIFFERENCE_WITHOUT_NUMERIC_AMPLITUDE_CLAIM"
    elif counts["full"]["numeric_sensitive_pairs"]:
        disposition = "OBSERVATIONAL_REFERENCE_EARLIER_CONDITIONING_DIFFERENCE_ONLY_CRITICAL_WINDOWS_WORD_EXACT"
    elif counts["full"]["word_sensitive_pairs"]:
        disposition = "OBSERVATIONAL_REFERENCE_WORD_ONLY_DIFFERENCE_OUTSIDE_CRITICAL_WINDOWS"
    else:
        disposition = "OBSERVATIONAL_REFERENCE_CONDITIONED_ARMS_COMPLETE_WORD_EQUAL_IN_THIS_PROTOCOL"
    result = {"prior_exact_isolation_gate_remains_FAILED": True,
        "known_native_carryover_not_subtracted_from_primary_scores": common.read(common.OUT / "ADOPTION.json")["native_stereo_fixed_window_summaries"],
        "observational_only_no_isolated_control_coefficient_or_private_state_inference": True,
        **partial, "all6_AB_pairs_complete_word_exact": ab_exact,
        "native_both_critical_windows_both_repeats_stereo_word_exact": native_late_exact,
        "all_required_observational_controls_pass": controls_pass,
        "reference_cache_metadata_postruntime_and_exact_native_adoption_bound_by_authorize": True,
        "reference_path_sensitivity": counts, "disposition": disposition,
        "raw_full_stereo_per_channel_and_declared_windows_are_primary": True,
        "word_only_and_numeric_path_differences_are_separate": True,
        "conditioning_only_and_original_suffix_differences_are_separate": True,
        "no_private_coefficients_topology_clock_state_or_model_inference": True,
        "no_fit_alignment_gain_normalization_cancellation_or_cross_duration_RMS_improvement": True,
        "no_sonic_identity_or_production_change_claim": True}
    common.dump(folder / "RESULTS.json", result)
    common.dump(folder / "INTERPRETATION.json", {
        "disposition": disposition, "reference_path_sensitivity": counts,
        "prior_exact_isolation_gate_remains_FAILED": True,
        "known_native_stereo_residuals": common.read(common.OUT / "ADOPTION.json")["native_stereo_fixed_window_summaries"],
        "null_scope": "Only these two public terminal-C25 paths, this input and declared windows; not universal history independence or sonic identity.",
        "difference_scope": "Observed public path-conditioned output with known native carryover; ordinary private carryover remains possible at any magnitude. No isolated control/coefficient cause, private state or algorithm is identified.",
        "full_native_reference_failures_remain_primary": True})
    assert controls_pass, "Observational repeat or fixed-adoption fact control failed; observation held."
    return result


def main():
    import common
    refs = common.authorize("analysis")
    before = common.environment_check(); partial = {}; pins = {}; error = None; result = None
    try:
        cases = common.cases(); pins = snapshot(common, cases)
        common.dump(common.OUT / "ANALYSIS-INPUTS.json", {
            "files": pins, "legacy_analysis": refs["legacy_analysis"],
            "receipt_bound_outputs_snapshotted_before_any_decode": True})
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
        "Root_GO_sha256": common.sha(common.OUT / "ROOT-GO-analysis.json"),
        "adoption_sha256": common.sha(common.OUT / "ADOPTION.json"),
        "analysis_inputs_sha256": common.sha(common.OUT / "ANALYSIS-INPUTS.json"),
        "results_sha256": common.sha(common.OUT / "analysis/RESULTS.json"),
        "interpretation_sha256": common.sha(common.OUT / "analysis/INTERPRETATION.json"),
        "runtime_sha256": common.sha(common.OUT / "RUNTIME-analysis.json"),
        "retained_analysis_files": common.inventory(common.OUT / "analysis"),
        "all_required_observational_controls_pass": result["all_required_observational_controls_pass"],
        "prior_exact_isolation_gate_remains_FAILED": True,
        "disposition": result["disposition"]})
    print(result["disposition"], flush=True)


if __name__ == "__main__":
    main()
