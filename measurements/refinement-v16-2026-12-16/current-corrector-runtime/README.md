# Normalized current corrector — one source candidate, not built

This is one concrete whole-runtime source preparation authorized after the
bounded prior inventory. It reuses the existing V12
`CoefficientProgram.double_target_minus_float_current` graph with current209's
unchanged Double audio and exact-unity shortcut. Its old exact scalar failures
remain failures. A closer known scalar component motivates testing this complete
composition; it is not evidence of improved whole-plugin sound.

No compiler, native library, DSP, plugin, prediction or renderer has run here.
The prepared commands require Root's final source/toolchain freeze and separate
build/execution authorizations. Production and installed devices are untouched.

`canonical209/model.cpp` comes from the canonical worktree, never the stale
staging product source. Its SHA-256 remains
`094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b`.
`current-corrector/model.cpp` contains the single candidate. The bridge, math/Gain
headers, framework and licenses are copied exactly from accepted native209.

The three edited blocks add/reset coefficient-control state, replace the
measured-rate Color coefficient-control branch, and declare its members. Reverse
projection recovers the complete canonical source byte for byte. The original
target function, numerator FMAs, parameters, versions, controls, high-pass code,
activity gates, Gain and every Biquad/audio method remain unchanged. Unidentified
rates retain the original Double absolute-interpolation branch.

The existing measured-rate predicate uses `identifiedHpPair!=0`, with its
unchanged 44.1/48/96 kHz neighborhoods. Within that branch only:

1. Five Float current coefficients start at normalized identity `(1,0,0,0,0)`.
   A Double target retains canonical `colorFilter()` output. Delta is an all-zero
   `std::array<double,5>`, never a default `Coefficients` identity.
2. After the unchanged Float control updates, each global32-sample epoch computes
   the canonical Double target, then each Double delta as
   `(target-Double(FloatCurrent))/32`.
3. The original first-raw-activation condition snaps current to Float(target)
   and explicitly fills all five Double deltas with positive zero. If epoch
   update and first activation coincide, the epoch update precedes this overwrite.
4. Emit all five current Floats, promoted exactly to the existing Double
   `Coefficients` fields, before adding any delta.
5. For each current independently, add its Double delta to its promoted Double
   current and convert the result exactly once to Float. No endpoint snap,
   reciprocal, alternate target, coupled repair or new safety fallback is added.

V12's unused previous-target field serves its scalar diagnostic/fixed-state
inspection and is not consumed in this current-origin recurrence. The runtime
does not need that observational field. Delta's zero initialization, reset and
first-activation fill are explicitly checked during source preparation.

The exact-unity audio shortcut remains untouched and operates naturally on the
emitted coefficients. This is distinct from the rejected raw-six program, which
is archived separately and stays unbuilt. Neither that rejection nor the stable
local pulse translation selects another normalization variant here.

[SOURCE-DIFF.patch](SOURCE-DIFF.patch), [SOURCE-PREPARATION.json](SOURCE-PREPARATION.json)
and [BUILD-COMMANDS.json](BUILD-COMMANDS.json) retain the full change, original/copy
hashes, all57 unchanged runtime pins, and explicit accepted CLT/sysroot/C++-header
commands with no-fast-math, contraction disabled and no-associative-math flags.
The command records are data, not executed builds. `scalar-contract/` retains
the existing V12 source, original report/failures and control result. License
and framework notices remain under `source209/`.

Source inspection does not establish compiled scalar parity, stability over
arbitrary histories, broad audio improvement, exact matching, or measured
latency. Root owns the separately prepared full930-record raw comparison and
subsequent evidence. No candidate promotion, Git/index change, runtime edit,
installation, restart, UI change or publication is performed by this preparation.
