"""Bounded analysis/control fixtures; source only until synthetic-stage GO."""
import numpy as np
import common as c
import metrics as m


def run():
    checks = {}
    zero = np.zeros((8, 2), np.float32)
    negative_zero = zero.copy()
    negative_zero[2, 1] = np.float32(-0.0)
    signed = m.metric(negative_zero, zero)
    checks["sign_zero_numeric_equal_word_distinct"] = (
        signed["numeric_nonzero_error_count"] == 0 and
        signed["different_float32_word_count"] == 1 and
        signed["signed_zero_only_difference_count"] == 1 and not signed["word_exact"])
    checks["zero_db_is_explicitly_undefined"] = (
        m.metric(zero, zero)["h0_rms_dbfs"] ==
        {"value": None, "undefined_reason": "zero_linear_value"})
    pulse = zero.copy()
    pulse[4, 1] = np.float32(1.0)
    q = m.metric(pulse, zero, zero)
    checks["full_stereo_rms_denominator_and_peak"] = (
        q["sample_word_count"] == 16 and q["error_rms_fs"] == .25 and
        q["max_absolute_error_fs"] == 1.0 and q["mean_signed_error_fs"] == .0625)
    checks["zero_reference_ratio_undefined"] = (
        q["error_to_reference_rms_db_when_defined"] ==
        {"value": None, "undefined_reason": "zero_reference_rms"})
    arm = {"native_initial_values": [.8, .1, .2, .3], "events": [
        {"frame": 3, "native_values": [.8, .4, .5, .6]},
        {"frame": 6, "native_values": [.8, .7, .8, .9]}]}
    witness = m.witnesses(pulse, zero, zero, 0, arm, [0, 1])
    peak = witness["first_maximum_absolute_error"]
    checks["absolute_peak_channel_and_event_context"] = (
        peak["absolute_frame"] == 4 and peak["channel"] == 1 and
        peak["most_recent_declared_event"] ==
        {"index_one_based": 1, "frame": 3, "offset_frames": 1} and
        peak["public_normalized_vector_Output_Fatness_Color_Gain"] == [.8, .4, .5, .6])
    tie = pulse.copy()
    tie[4, 0] = np.float32(-1.0)
    tie[5, 0] = np.float32(1.0)
    tw = m.witnesses(tie, zero, zero, 0, arm, [0, 1])["first_maximum_absolute_error"]
    checks["ties_first_frame_then_channel"] = tw["absolute_frame"] == 4 and tw["channel"] == 0
    pc = m.partition(pulse, zero, zero, 3, 6, arm)
    checks["window_original_absolute_coordinates"] = (
        pc["pooled_stereo_witnesses"]["first_maximum_absolute_error"]["absolute_frame"] == 4 and
        pc["per_channel"][1]["witnesses"]["first_maximum_absolute_error"]["channel"] == 1)
    tiny = zero.copy()
    tiny[1, 0] = np.float32(1e-10)
    too_large = zero.copy()
    too_large[1, 0] = np.float32(2e-9)
    checks["cache_floor_is_raw_numeric_gate_not_word_gate"] = (
        m.reference_cache_pass(m.pair(tiny, zero)) and
        not m.pair(tiny, zero)["pooled_stereo"]["word_exact"] and
        not m.reference_cache_pass(m.pair(too_large, zero)))
    checks["cache_floor_inclusive_exact_threshold"] = (
        m.reference_cache_pass({"pooled_stereo": {"max_absolute_error_fs": 1e-9}}) and
        not m.reference_cache_pass({"pooled_stereo": {"max_absolute_error_fs": 1.000001e-9}}))
    nan = zero.copy()
    nan[0, 0] = np.float32(np.nan)
    try:
        m.metric(nan, zero)
    except AssertionError:
        checks["nonfinite_rejected"] = True
    else:
        checks["nonfinite_rejected"] = False
    try:
        c.same_parameters({"Color": .2, "Fatness": .1}, {"Fatness": .1, "Color": .2})
    except AssertionError:
        checks["reordered_setter_objects_rejected"] = True
    else:
        checks["reordered_setter_objects_rejected"] = False
    plans = c.validate_plans()
    checks["three_exact_role_plans"] = set(plans) == set(c.ROLES)
    calls = c.callback_schedule()
    cuts = c.proposal()["schedule"]["event_frames"]
    checks["eleven_event_cuts_all_preserved"] = (
        calls[0]["begin"] == 0 and calls[-1]["end"] == c.FRAMES and
        all(a["end"] == b["begin"] for a, b in zip(calls, calls[1:])) and
        all(0 < call["end"] - call["begin"] <= c.BLOCK for call in calls) and
        [call["begin"] for call in calls if call["events_applied_before_call"]] == cuts)
    analyses = c.proposal()["analysis"]
    windows = analyses["fixed_windows_half_open"][:4]
    events = analyses["fixed_event_intervals_half_open"]
    def cover(parts):
        return (parts[0]["begin"] == 0 and parts[-1]["end"] == c.FRAMES and
                all(a["end"] == b["begin"] for a, b in zip(parts, parts[1:])))
    checks["fixed_partitions_cover_full_original_record"] = cover(windows) and cover(events)
    return {"checks": checks, "all_pass": all(checks.values()),
            "fixtures_are_synthetic_analysis_arrays_only": True,
            "no_audio_input_cache_DSP_or_plugin_read": True}
