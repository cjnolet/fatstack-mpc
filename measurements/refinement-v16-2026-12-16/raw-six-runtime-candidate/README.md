# Raw-six Color control candidate — source only

This prepares exactly one reviewable runtime source candidate. Nothing here has
been compiled, loaded, rendered or measured. Scalar eligibility is pending. Any
future build requires its eligible scalar result, Root review and a separate
pre-output source/toolchain freeze and authorization. A structural scalar pass
would be a capability screen, not evidence of a sonic match.

`canonical209/model.cpp` is copied from the canonical worktree, with raw source
SHA-256 `094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b`.
The stale staging product source is never used. `raw-six/model.cpp` contains the
single candidate. Both use the unchanged accepted-native209 bridge, headers,
framework and licenses. [SOURCE-DIFF.patch](SOURCE-DIFF.patch) retains the full
change; [SOURCE-PREPARATION.json](SOURCE-PREPARATION.json) binds original/copied
files, compiler/header context and the57 unchanged production runtime files.

Only Color's coefficient-control realization at the existing measured-rate
predicate (`identifiedHpPair!=0`) changes. That predicate identifies the existing
44.1/48/96 kHz neighborhoods; its definition is unmodified. Unidentified rates
keep the original Double target/absolute-interpolation branch. All Biquad audio
methods, exact-unity shortcut, HP kernels, controls, activity gates, Gain,
parameters, programs, UI and version remain unchanged.

The graph follows the frozen sibling scalar `raw_target()` and `RawSix.sample()`:

- Raw tuple order is `(b0,b1,b2,a0,a1,a2)`. The canonical Double RBJ prefix,
  alpha/amplitude division and explicit numerator FMAs produce its six targets.
  No target normalization precedes retention.
- Current raw coefficients are six Floats. Target, previous target and delta
  are six Doubles each. Reset uses the raw identity `(1,0,0,1,0,0)` and positive
  zero deltas.
- After the unchanged per-sample control updates, global phase32 zero computes
  `delta=(target-previous)/32` in Double and stores the new Double previous.
  Controls and coefficient updates continue through silence.
- The unchanged first-raw-activation condition snaps all current values to
  Float(target), stores target/previous in Double and clears delta. When phase
  update and activation coincide, phase update precedes this overwrite.
- Emit five coefficients by direct Double division of the retained Float raw
  numerator/feedback values by retained Float raw a0, each rounded once to
  Float and promoted exactly into the existing Double `Coefficients` fields.
  Emit all five before adding any delta.
- Finally, each raw current receives a Double addition with its Double delta,
  followed by exactly one Float conversion. There is no reciprocal variant,
  endpoint snap, coupled identity repair or newly invented safety fallback.

The exact unity shortcut remains in the original audio code and sees the emitted
coefficients naturally. Source preparation verifies that reversing the four
declared Color-control edits recovers the entire canonical source byte for byte.
This static check does not establish compiler/FP parity with the scalar program
or predict audio correctness; neither has run.

The copied [scalar contract](scalar-contract/scalar.py) has source SHA-256
`b0f257bd9a96a320691ade5a486dfe76e5ac872f1acec9dde5bef1abac8da5a8` and source-freeze
SHA-256 `808d07c6016527b39ab28ce61c6a287dfd90e2778b7ac7aadaa36ae092ae0d38`.
It is a source/operation-order reference, not an eligibility result. No target,
formula, rate, history or normalization variant is selected after outcomes.

[BUILD-COMMANDS.json](BUILD-COMMANDS.json) records the accepted explicit CLT
compiler/sysroot/C++-header recipe, with no-fast-math, contraction disabled and
no associative-math flags, separately for the control and one candidate. The
commands are data only and have not executed. Existing licenses and notices
remain under `source209/`; no proprietary source or binary inspection is used.

No production source, index, worktree, Git history, version, plugin installation,
MPC device, UI or publication is changed by this preparation. The failed V12/V15
kernel, V13 floor and V15 Float-audio candidates remain rejected. The V16 stable
local translation and tiny closure result do not identify this new mechanism.
