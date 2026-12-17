"""GO-gated, fixed all-pair RIGHT-sign study; no acquisition or fitting.

Only main() imports the pinned numerical runtime, after common.authorize and
environment_check.  The exact common.py and legacy metric source must belong
to the final source freeze before any input is opened.
"""
from pathlib import Path
import sys

sys.dont_write_bytecode = True

ROLES = ("native", "reference")
REPEATS = ("A", "B")
VARIANTS = ("original", "right_sign_flip")
HISTORIES = ("cold", "silent-first")
PROBES = ("zero.wav", "positive_full.wav", "negative_full.wav")
SIGNED_PROBES = PROBES[1:]
RELATIVE_BEGIN = -128
RELATIVE_END = 16421


def declared_outputs(common, cases):
    """Snapshot only outputs already verified against admitted receipts."""
    paths = [Path(common.output(role, case, repeat, variant))
             for role in ROLES for case in cases for repeat in REPEATS
             for variant in VARIANTS]
    assert len(paths) == len(set(paths)) == 48
    return {str(path): common.sha(path) for path in paths}


def save_array(common, np, folder, name, values):
    path = folder / (name + ".npy")
    with path.open("xb") as stream:
        np.save(stream, values, allow_pickle=False)
    return {"path": str(path), "sha256": common.sha(path),
            "dtype": values.dtype.str, "shape": list(values.shape)}


def analyze(common, refs, pins, cases, partial):
    import numpy as np
    from scipy.io import wavfile

    legacy = common.module(refs["legacy_analysis"])
    legacy.NP, legacy.WAV = np, wavfile
    scores, group, metric = legacy.scores, legacy.group, legacy.metric
    folder = common.OUT / "analysis"
    folder.mkdir(exist_ok=False)
    derived = folder / "derived"
    derived.mkdir()
    indexed = {(case["history"], case["probe"]): case for case in cases}
    assert len(cases) == len(indexed) == 6
    assert set(indexed) == {(history, probe)
                            for history in HISTORIES for probe in PROBES}
    for case in cases:
        assert case["frames"] - case["onset"] == RELATIVE_END
        assert case["onset"] + RELATIVE_BEGIN >= 0

    variant_pairs = partial["raw_variant_pairs"] = []
    benchmarks = partial["native_reference_same_variant"] = []
    oddness = partial["RIGHT_sign_oddness_diagnostics"] = []
    repeat_controls = partial["AB_complete_word_controls"] = []
    data = {}
    for case in cases:
        for repeat in REPEATS:
            for role in ROLES:
                for variant in VARIANTS:
                    path = Path(common.output(role, case, repeat, variant))
                    data[role, case["history"], case["probe"], repeat, variant] = common.load(
                        path, case, digest=pins[str(path)])
                original = data[role, case["history"], case["probe"], repeat, "original"]
                flipped = data[role, case["history"], case["probe"], repeat, "right_sign_flip"]
                variant_pairs.append({"role": role, "case": case["name"],
                    "repeat": repeat, "difference": "right_sign_flip minus original",
                    "scores": scores(flipped, original, case)})
                # Numeric oddness is diagnostic only.  XOR includes every
                # zero word; no output-zero canonicalization is permitted.
                expected_right = np.ascontiguousarray(original[:, 1]).copy()
                expected_right.view(np.uint32)[:] ^= np.uint32(0x80000000)
                oddness.append({"role": role, "case": case["name"],
                    "repeat": repeat, "difference": "flipped RIGHT minus original RIGHT with sign bit XORed",
                    "full": metric(flipped[:, 1], expected_right, 0, 1),
                    "windows": {name: metric(flipped[lo:hi, 1], expected_right[lo:hi], lo, 1)
                                for name, (lo, hi) in case["fixed_analysis_intervals"].items()},
                    "diagnostic_only_signed_zero_mismatches_retained": True,
                    "does_not_relax_LEFT_word_exact_control": True})
            for variant in VARIANTS:
                benchmarks.append({"case": case["name"], "repeat": repeat,
                    "variant": variant, "difference": "native minus reference, same input variant",
                    "scores": scores(data["native", case["history"], case["probe"], repeat, variant],
                                     data["reference", case["history"], case["probe"], repeat, variant], case)})
        for role in ROLES:
            for variant in VARIANTS:
                repeat_controls.append({"role": role, "case": case["name"],
                    "variant": variant, "difference": "A minus B",
                    "scores": scores(data[role, case["history"], case["probe"], "A", variant],
                                     data[role, case["history"], case["probe"], "B", variant], case)})
    assert len(variant_pairs) == len(benchmarks) == len(oddness) == len(repeat_controls) == 24

    # All secondary arithmetic is fixed float64 subtraction, at the original
    # relative coordinates.  The complete raw comparisons above stay primary.
    d_values = {}
    d_rows = partial["matched_zero_D"] = []
    d_variant = partial["matched_zero_D_variant_comparisons"] = []
    d_benchmark = partial["matched_zero_D_native_reference"] = []
    for role in ROLES:
        for repeat in REPEATS:
            for variant in VARIANTS:
                for history in HISTORIES:
                    zero_case = indexed[history, "zero.wav"]
                    zero_start = zero_case["onset"] + RELATIVE_BEGIN
                    zero = data[role, history, "zero.wav", repeat, variant][zero_start:].astype(np.float64)
                    for probe in PROBES:
                        case = indexed[history, probe]
                        start = case["onset"] + RELATIVE_BEGIN
                        signal = data[role, history, probe, repeat, variant][start:].astype(np.float64)
                        value = signal - zero
                        assert value.shape == (RELATIVE_END - RELATIVE_BEGIN, 2)
                        key = role, history, probe, repeat, variant
                        d_values[key] = value
                        name = "--".join((role, history, Path(probe).stem, repeat, variant, "D"))
                        d_rows.append({"role": role, "history": history, "probe": probe,
                            "repeat": repeat, "variant": variant,
                            "relative_window_half_open": [RELATIVE_BEGIN, RELATIVE_END],
                            "absolute_signal_window_half_open": [start, case["frames"]],
                            "absolute_zero_window_half_open": [zero_start, zero_case["frames"]],
                            "array": save_array(common, np, derived, name, value),
                            "stats_against_zero": group(value, np.zeros_like(value), RELATIVE_BEGIN, "relative_to_pulse"),
                            "secondary_not_replacement_for_raw_primary": True})
    assert len(d_rows) == 48
    for history in HISTORIES:
        for probe in PROBES:
            for repeat in REPEATS:
                for role in ROLES:
                    d_variant.append({"role": role, "history": history, "probe": probe,
                        "repeat": repeat, "difference": "D right_sign_flip minus D original",
                        "scores": group(d_values[role, history, probe, repeat, "right_sign_flip"],
                                        d_values[role, history, probe, repeat, "original"],
                                        RELATIVE_BEGIN, "relative_to_pulse")})
                for variant in VARIANTS:
                    d_benchmark.append({"history": history, "probe": probe,
                        "repeat": repeat, "variant": variant,
                        "difference": "D native minus D reference, same input variant",
                        "scores": group(d_values["native", history, probe, repeat, variant],
                                        d_values["reference", history, probe, repeat, variant],
                                        RELATIVE_BEGIN, "relative_to_pulse")})
    assert len(d_variant) == len(d_benchmark) == 24

    delta_values = {}
    delta_rows = partial["history_DeltaD"] = []
    delta_variant = partial["history_DeltaD_variant_comparisons"] = []
    delta_benchmark = partial["history_DeltaD_native_reference"] = []
    for role in ROLES:
        for repeat in REPEATS:
            for probe in SIGNED_PROBES:
                for variant in VARIANTS:
                    value = (d_values[role, "silent-first", probe, repeat, variant]
                             - d_values[role, "cold", probe, repeat, variant])
                    delta_values[role, probe, repeat, variant] = value
                    name = "--".join((role, Path(probe).stem, repeat, variant, "DeltaD"))
                    delta_rows.append({"role": role, "probe": probe, "repeat": repeat,
                        "variant": variant, "difference": "D silent-first minus D cold",
                        "relative_window_half_open": [RELATIVE_BEGIN, RELATIVE_END],
                        "array": save_array(common, np, derived, name, value),
                        "stats_against_zero": group(value, np.zeros_like(value), RELATIVE_BEGIN, "relative_to_pulse"),
                        "secondary_not_replacement_for_raw_primary": True})
                delta_variant.append({"role": role, "probe": probe, "repeat": repeat,
                    "difference": "history DeltaD right_sign_flip minus history DeltaD original",
                    "scores": group(delta_values[role, probe, repeat, "right_sign_flip"],
                                    delta_values[role, probe, repeat, "original"],
                                    RELATIVE_BEGIN, "relative_to_pulse")})
    for repeat in REPEATS:
        for probe in SIGNED_PROBES:
            for variant in VARIANTS:
                delta_benchmark.append({"probe": probe, "repeat": repeat, "variant": variant,
                    "difference": "history DeltaD native minus history DeltaD reference, same input variant",
                    "scores": group(delta_values["native", probe, repeat, variant],
                                    delta_values["reference", probe, repeat, variant],
                                    RELATIVE_BEGIN, "relative_to_pulse")})
    assert len(delta_rows) == 16 and len(delta_variant) == len(delta_benchmark) == 8

    native_left_exact = all(row["scores"]["full"]["per_channel"][0]["word_exact"]
                            for row in variant_pairs if row["role"] == "native")
    ab_exact = all(row["scores"]["full"]["stereo"]["word_exact"] for row in repeat_controls)
    native_derived_left_exact = all(row["scores"]["per_channel"][0]["word_exact"]
        for row in d_variant + delta_variant if row["role"] == "native")
    controls_pass = native_left_exact and ab_exact and native_derived_left_exact
    raw_left_changes = [row for row in variant_pairs if row["role"] == "reference"
                        and not row["scores"]["full"]["per_channel"][0]["word_exact"]]
    delta_left_changes = [row for row in delta_variant if row["role"] == "reference"
                          and not row["scores"]["per_channel"][0]["word_exact"]]
    raw_left_numeric_changes = [row for row in variant_pairs if row["role"] == "reference"
                               and row["scores"]["full"]["per_channel"][0]["peak_FS"] > 0]
    delta_left_numeric_changes = [row for row in delta_variant if row["role"] == "reference"
                                 and row["scores"]["per_channel"][0]["peak_FS"] > 0]
    if not controls_pass:
        disposition = "HOLD_CAUSAL_INTERPRETATION_REQUIRED_ANALYSIS_CONTROL_FAILED"
    elif delta_left_numeric_changes:
        disposition = "RIGHT_POLARITY_CHANGES_MEASURED_NUMERIC_LEFT_HISTORY_CONTRAST"
    elif raw_left_numeric_changes:
        disposition = "RAW_LEFT_NUMERIC_RIGHT_POLARITY_SENSITIVE_WITH_UNCHANGED_NUMERIC_TINY_HISTORY_CONTRAST"
    elif raw_left_changes or delta_left_changes:
        disposition = "LEFT_WORD_ONLY_RIGHT_POLARITY_SENSITIVITY_NO_NUMERIC_AMPLITUDE_OR_HISTORY_CONTRAST_CHANGE"
    else:
        disposition = "NULL_ONLY_FOR_SIGN_SENSITIVE_LEFT_COMPONENT_IN_THIS_EXACT_PROTOCOL"
    result = dict(partial)
    result.update({"native_all12_complete_LEFT_variant_pairs_word_exact": native_left_exact,
        "all24_complete_AB_pairs_word_exact": ab_exact,
        "native_all_derived_LEFT_variant_pairs_word_exact": native_derived_left_exact,
        "acquisition_receipts_cache_controls_and_original_tiny_guard_checked_by_common_authorize": True,
        "all_required_analysis_controls_pass": controls_pass,
        "reference_raw_LEFT_variant_sensitive_pairs": len(raw_left_changes),
        "reference_LEFT_history_DeltaD_variant_sensitive_pairs": len(delta_left_changes),
        "existing_variant_sensitive_pair_counts_are_word_sensitivity_counts": True,
        "reference_raw_LEFT_variant_word_sensitive_pairs": len(raw_left_changes),
        "reference_LEFT_history_DeltaD_variant_word_sensitive_pairs": len(delta_left_changes),
        "reference_raw_LEFT_variant_numeric_sensitive_pairs": len(raw_left_numeric_changes),
        "reference_LEFT_history_DeltaD_variant_numeric_sensitive_pairs": len(delta_left_numeric_changes),
        "causal_raw_LEFT_variant_word_sensitivity_established": controls_pass and bool(raw_left_changes),
        "LEFT_history_DeltaD_word_sensitivity_established": controls_pass and bool(delta_left_changes),
        "causal_raw_LEFT_variant_numeric_sensitivity_established": controls_pass and bool(raw_left_numeric_changes),
        "change_in_tiny_LEFT_history_numeric_contrast_established": controls_pass and bool(delta_left_numeric_changes),
        "causal_raw_LEFT_variant_sensitivity_established": controls_pass and bool(raw_left_numeric_changes),
        "change_in_tiny_LEFT_history_contrast_established": controls_pass and bool(delta_left_numeric_changes),
        "numeric_sensitivity_requires_peak_FS_strictly_greater_than_zero": True,
        "signed_zero_only_LEFT_word_changes_are_not_numeric_amplitude_or_history_contrast_changes": True,
        "disposition": disposition,
        "raw_full_stereo_per_channel_and_fixed_windows_are_primary": True,
        "RIGHT_oddness_is_diagnostic_signed_zero_words_retained": True,
        "null_excludes_only_measured_sign_sensitive_component": True,
        "no_private_state_topology_coefficient_or_sonic_identity_claim": True,
        "no_fit_shift_delay_normalization_retune_model_or_source_change": True})
    common.dump(folder / "RESULTS.json", result)
    common.dump(folder / "INTERPRETATION.json", {"disposition": disposition,
        "raw_LEFT_sensitivity_is_separate_from_DeltaD_change": True,
        "word_sensitivity_is_separate_from_numeric_sensitivity": True,
        "signed_zero_only_word_differences_do_not_establish_sonic_amplitude_or_history_contrast_change": True,
        "a_null_does_not_exclude_magnitude_based_linked_dynamics_or_control_history": True,
        "a_difference_does_not_identify_a_private_Color_coefficient_or_replacement_graph": True,
        "all_raw_errors_and_both_channels_are_retained": True})
    assert controls_pass, "Mandatory LEFT/A-B control failed; causal interpretation held."
    return result


def main():
    import common

    refs = common.authorize("analysis")
    before = common.environment_check()
    partial = {}
    pins = {}
    error = None
    result = None
    try:
        cases = common.cases()
        pins = declared_outputs(common, cases)
        common.dump(common.OUT / "ANALYSIS-INPUTS.json", {
            "source_code_authorized_and_environment_verified_before_input": True,
            "outputs_previously_bound_by_passed_acquisition_receipts": True,
            "files": pins, "legacy_analysis": refs["legacy_analysis"]})
        result = analyze(common, refs, pins, cases, partial)
    except BaseException as exception:
        error = repr(exception)
        common.dump(common.OUT / "FAILURE-analysis.json", {"error": error,
            "partial_results": partial,
            "retained_files": common.inventory(common.OUT / "analysis"),
            "no_retry_retune_or_causal_interpretation_on_control_failure": True})
        raise
    finally:
        verify_error = None
        try:
            common.verify(pins)
        except BaseException as exception:
            verify_error = repr(exception)
        common.environment_finish("analysis", before, error or verify_error)
        if verify_error is not None:
            raise RuntimeError("Post-analysis input binding failed: " + verify_error)
    common.dump(common.OUT / "COMPLETE-analysis.json", {
        "source_lock_sha256": common.sha(common.OUT / "SOURCE-LOCK.json"),
        "source_freeze_sha256": common.sha(common.OUT / "FROZEN-BEFORE.json"),
        "Root_GO_sha256": common.sha(common.OUT / "ROOT-GO-analysis.json"),
        "results_sha256": common.sha(common.OUT / "analysis/RESULTS.json"),
        "interpretation_sha256": common.sha(common.OUT / "analysis/INTERPRETATION.json"),
        "analysis_inputs_sha256": common.sha(common.OUT / "ANALYSIS-INPUTS.json"),
        "runtime_sha256": common.sha(common.OUT / "RUNTIME-analysis.json"),
        "retained_analysis_files": common.inventory(common.OUT / "analysis"),
        "all_required_analysis_controls_pass": result["all_required_analysis_controls_pass"],
        "disposition": result["disposition"]})
    print(result["disposition"], flush=True)


if __name__ == "__main__":
    main()
