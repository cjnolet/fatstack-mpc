# Frozen 0.2.6 candidate native sanitizer validation

**PASS.** The actual frozen candidate passes the unchanged established native
suite at `-O1` and the complete suite plus block-edge/own-wake/public-fixture
checks at `-O3`, both with AddressSanitizer and UndefinedBehaviorSanitizer.

Candidate SHA-256:
`c6f67baa4009195b02f52ef749c23173df394e5e8076b35b53e7954ca5ac9167`.

Unchanged `FastApproxMath.h` SHA-256:
`045045860b5fbb610c57577b8781e4450ddf5c80eace18657dce2f45b2df6ed4`.

## Established and block-edge coverage

Each optimization run retains all 3,726,800 finite/bounded stress sample checks
and 304,920 separate/in-place comparisons from `tools/test_model_v2.py`, with
maximum alias error zero. Existing math golden values, lookup boundaries,
Color limiter checks, nonfinite audio/parameter/rate cases, reset and negative
input-gain settling checks remain intact. Peak stress output is
1.972420692443848, below the existing 2.0 limit.

The O3 extension also retains the prior 44 rate/I/O combinations, 5,050,660
edge frames, 7,575,990 output comparisons, 2,829,312 buffer-canary checks and
484 zero-frame null-buffer calls. Frame counts include 0, 1, 31, 63, 64, 65,
several odd sizes and sizes above the prepared block. Mono/stereo, inactive
output preservation, in-place use, moving controls, reset and one-second idle
timeout/reentry checks pass. Edge alias error is zero.

## New independent per-stage wake checks

Nine 44.1 kHz cases delay HP2's first wake by 1, 7, 31, 32, 33, 63, 64, 65 or
79 samples after HP1's wake. A recovered right-channel ramp keeps HP1 awake
while HP2 sleeps; a later left pulse wakes HP2. Its first output must use HP2's
independently recovered initial b0, with HP1 at its own corresponding phase.
All 18 first-feedthrough checks (including reset/in-place replay) match exactly.
This would fail if HP2's startup phase advanced on HP1's or a global clock.
The full reset/alias trajectories add 1,920 exact comparisons.

Thirty-five direct activity contracts check strict threshold equality versus
the next float above it, independent gate state, a hot final sample in partial
chunks, zero-frame timeout behavior, output tails retaining activity and the
exact one-second sleep boundary for counts 1, 31, 63, 64 and 65.

## Frozen public-audio fixtures through the actual source

The sanitizer-instrumented candidate processes 32 previously frozen independent
reference fixtures at their original rates, blocks and warmups, then repeats
them in-place after reset. These include 44.1 kHz HP1 and delayed/cold two-HP
fixtures plus the exact 48/96 kHz HP1 and paired-HP fresh probes.

All 734,476 complete raw sample checks pass; 728,064 samples are bitwise equal.
Maximum raw error is 1.000000045813705e-18 FS, confined to the previously
documented 44.1 kHz preactivation antidote floor. The complete fixture allowance
there is 2e-18; the 48/96 kHz fixtures require zero error. No samples are masked,
trimmed, aligned or gain-adjusted. All 367,238 fixture alias comparisons are
bitwise equal. No new reference audio was rendered.

## Stability, provenance and limits

`MODEL-LOCK.json` names the exact candidate hash. All 70 rows in the associated
stability record independently pass strict Jury inequalities and pole-radius
checks, covering both 33-phase 44.1 kHz ramps and the static 48/96 kHz pairs.
This is a coefficient stability check, not a general time-varying gain proof.

Candidate/header/model-lock/stability hashes and every fixture input/reference
hash remain unchanged. Exact harnesses, snapshot sources, binaries, compiler
commands, stdout/stderr, source hashes and reports are retained in `results/`;
`MANIFEST.json` hashes every owned artifact except itself. Sanitizer stderr has
no diagnostics. Leak detection is disabled because macOS ASan does not support
it; memory-bounds and undefined-behavior checks remain active, with recovery
disabled.

This runtime validation does not override the candidate's separately documented
whole-plugin audio tradeoffs or acceptance gate. No candidate/root product,
wrapper, skin, Git, device or deployment operation was performed.
