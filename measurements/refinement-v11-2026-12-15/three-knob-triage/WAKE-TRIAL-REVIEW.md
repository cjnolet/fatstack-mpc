# Own first Color wake: bounded distinctness and causal review

A diagnostic single-mechanism trial is warranted. No exact prior trial of canonical209 double targets, absolute double coefficient interpolation and double Color audio with **only** its first snap moved from raw activation to Color-stage activation was found in the bounded audit. This is not proof that every historical semantic equivalent was searched.

`tools/trial_color_ramp_v6.py` explicitly introduces `measuredColourHasRun` and stage2 first-wake handling, but jointly changes target formula/precision, coefficient accumulation, zero-gain identity behavior and float DFI/FMA audio. Its rejected outcome does not isolate own-wake timing. `tools/trial_color_precision_v6.py` changes only Color audio precision and keeps the earlier snap. The v8 static-color H1/H2 trials retain their baseline first snap. Earlier `research_sample_color_schedule.py` compares global versus per-host-call32 phase on inputs that wake in their first chunk; it is a different mechanism. The independent mechanism auditor also found no direct counterexample: v7 first-active-clock resets the global clock, and v7 first-color-wake removes first snap rather than relocating it.

Current209 constructs every sample's Color coefficients during the raw control preparation loop. Its `newActivation` tests raw stereo input. In a fragmented44100 HP startup, raw input can activate before HP output wakes Color. Rapid initial requests can therefore make that raw snap occur at different controls from the first actual Color processing. Moving the unchanged snap to Color's own first active stage chunk can plausibly change this startup trajectory.

The narrow source contract is:

- Continue all control smoothing and all Color coefficient target/interpolation updates through silence. Capture each sample's smoothed Color frequency/gain, original global32phase, and old raw-first-activation indicator before advancing the frame counter.
- Prepare Color coefficients exactly once in stage2 before either channel uses them. Baseline refactor uses the captured old raw activation and must be bit-identical before any variant result is interpreted.
- Variant changes only the snap predicate to `awake && !colorHasRun` at n0 of the first Color-active chunk, matching the existing chunk-based idle gate. Set the flag once; reset it only with DSP reset. Ordinary sleep/reactivation retains it.
- Preserve global32phase, no first-wake clock reset, phase0target-before-snap ordering, target formula/BW, all float/double choices, interpolation/FMA order, gates, HP preparation, unity-aware Color kernel, scalar graph, parameter mapping and artifact bridge.

Absolute interpolation overwrites the initial coefficient-snap difference after subsequent current-setting target updates. This mechanism can still change an audio-state startup trajectory, especially during rapid automation; it cannot by itself explain a literal indefinitely retained coefficient endpoint at settled controls. It should not be presented as solving the persistent96k Color25 transfer issue.

Root selected822 existing non-holdout training conditions:786main grid/automation plus36odd-block automation, with all full raw stereo startup/prefix/tail samples. This is sufficient for a bounded existing-data mechanism screen; repeated copies are not independent additional evidence. First require the baseline refactor to match current209 native goldens byte for byte on all822. Any failure invalidates the refactor and stops variant interpretation.

For the single own-wake variant, freeze source and all822 input/plan/reference/golden bindings before builds and outputs. Retain per-record max/RMS, pass counts, every strict regression and ties. Root's gate requires no >1e-6FS increase in maximum or RMS per recording, no loss of existing1e-6 passes, nonincreasing full cohort mean RMS, and strict complete maximum/RMS improvement in the44100 delayed main jump record. Keep first100ms, post100ms and both block sizes as diagnostics, not alternative primary gates. Do not require cross-block or own-static equality where the reference differs. Do not retune if rejected.

This review is proposal/source inspection only. It adds no model, build, audio or production change.
