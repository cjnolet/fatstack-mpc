"""Independent fixtures only after synthetic GO; no file audio or DSP access."""


def run():
    import numpy as np
    import common as c
    import metrics as m
    import input_recipe
    checks = {}
    zero = np.zeros((8, 2), np.float32)
    signed = zero.copy(); signed[2, 1] = np.float32(-0.)
    score = m.metric(signed, zero)
    checks["signedzero_numeric_equal_word_distinct"] = score["numeric_nonzero_error_count"] == 0 and score["different_float32_word_count"] == 1 and score["signed_zero_only_difference_count"] == 1 and not score["word_exact"]
    pulse = zero.copy(); pulse[4, 1] = 1.
    score = m.metric(pulse, zero)
    checks["full_stereo_denominator_peak_and_mean"] = score["sample_word_count"] == 16 and score["error_rms_fs"] == .25 and score["max_absolute_error_fs"] == 1. and score["mean_signed_error_fs"] == .0625
    checks["zero_dB_undefined_retained"] = m.metric(zero, zero)["h0_rms_dbfs"] == {"value": None, "undefined_reason": "zero_linear_value"}
    checks["reference_cache_threshold_inclusive_not_word_gate"] = m.reference_cache_pass({"pooled_stereo": {"max_absolute_error_fs": 1e-9}}) and not m.reference_cache_pass({"pooled_stereo": {"max_absolute_error_fs": 1.000001e-9}})
    bad = zero.copy(); bad[0, 0] = np.nan
    try: m.metric(bad, zero)
    except AssertionError: checks["nonfinite_metric_rejected"] = True
    else: checks["nonfinite_metric_rejected"] = False
    context = {"native_initial_values": [.8, .1, .2, .3], "events": [{"frame": 3, "native_values": [.8, .4, .5, .6]}]}
    witness = m.witnesses(pulse, zero, zero, 0, context, [0, 1])["first_maximum_absolute_error"]
    checks["witness_original_absolute_coordinate_and_setter_context"] = witness["absolute_frame"] == 4 and witness["channel"] == 1 and witness["most_recent_declared_event"] == {"index_one_based": 1, "frame": 3, "offset_frames": 1}
    tie = pulse.copy(); tie[4, 0] = -1.; tie[5, 0] = 1.
    witness = m.witnesses(tie, zero, zero, 0, context, [0, 1])["first_maximum_absolute_error"]
    checks["ties_earliest_frame_then_channel"] = witness["absolute_frame"] == 4 and witness["channel"] == 0
    try: c.same_parameters({"Color": .2, "Fatness": .1}, {"Fatness": .1, "Color": .2})
    except AssertionError: checks["reordered_setter_objects_rejected"] = True
    else: checks["reordered_setter_objects_rejected"] = False
    # A finite synthetic array of the required dimensions; no input/cache opened.
    original = np.zeros((c.OLD_FRAMES, 2), np.float32)
    original[c.OLD_PREFIX] = [.125, -.25]
    original[c.OLD_PREFIX + 243] = [-.5, .25]
    original[-2] = [np.float32(-0.), .0625]
    original[-1] = [-.03125, .015625]
    suffix = original[c.OLD_PREFIX:].tobytes()
    rows = []
    for prefix in c.PREFIXES:
        new = input_recipe.construct(original, prefix)
        ok = new.shape == (prefix + 286650, 2) and new.dtype == np.float32 and new[prefix:].tobytes() == suffix and np.all(new[:prefix].view(np.uint32) == 0)
        rows.append({"prefix": prefix, "literal_full_suffix_and_positivezero_prefix": bool(ok)})
    checks["eight_input_construction_fixtures"] = all(r["literal_full_suffix_and_positivezero_prefix"] for r in rows)
    original[0, 0] = np.float32(-0.)
    try: input_recipe.construct(original, 0)
    except AssertionError: checks["negativezero_old_prefix_rejected"] = True
    else: checks["negativezero_old_prefix_rejected"] = False
    checks["all24_two_case_role_plans_exact"] = c.validate_plans()
    cuts = [1, 31, 63, 64, 65, 16317, 40131, 76293, 124803, 192717, 229761]
    schedule_pass = True
    for prefix in c.PREFIXES:
        calls = c.callback_schedule(prefix)
        schedule_pass = schedule_pass and calls[0]["begin"] == 0 and calls[-1]["end"] == c.frames(prefix)
        schedule_pass = schedule_pass and all(a["end"] == b["begin"] for a, b in zip(calls, calls[1:]))
        schedule_pass = schedule_pass and all(0 < row["end"] - row["begin"] <= 128 for row in calls)
        schedule_pass = schedule_pass and [row["begin"] - prefix for row in calls if row["events_applied_before_call"]] == cuts
    checks["eight_all11_event_schedules_original_call_order"] = bool(schedule_pass)
    checks["fixed_population_32_outputs_16_pairs"] = len(c.PREFIXES) * len(c.ARMS) * len(c.REPEATS) == 32 and len(c.PREFIXES) * len(c.ARMS) == 16
    return {"checks": checks, "input_fixtures": rows, "all_pass": bool(all(checks.values())),
            "synthetic_arrays_only_no_PCM_DSP_host_or_cache_access": True}
