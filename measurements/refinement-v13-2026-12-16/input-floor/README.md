# One callback input-floor program — source preparation

This is one unexecuted full-source hypothesis. It adds the prior silence-derived
Float literal `1.e-18f` to finite Float input before the existing raw DSP graph.
Call zero is negative, and every valid outer process invocation flips the shared
stereo sign. Existing prepare/reset restores the negative first phase. The
internal 64-frame chunks share the callback sign. No amplitude, location, clock,
precision, state or coefficient variants are included.

The unchanged native209 bridge represents positive processing intervals exactly,
including event/no-op splits. Valid zero-frame calls count in this candidate;
no-input/no-output calls return without a phase update. Those lifecycle cases
are explicitly unvalidated by the positive-sized 846-record test cohort.
Nonfinite input retains its original positive-zero fallback. The Float addition
occurs only in the existing finite branch, under the inherited SDK FP scope.

Prior observations identify the rounded silence word and callback pattern, not
the reference's private insertion point or precision. A Float-input addition
changed no input words in three earlier quiet nonzero recordings; that
non-explanation remains. V12's empty stationary/unforced Float family remains
empty, and its rejected denominator is not reused. This program may improve
silence and near-zero tails; no audible Color fix follows from its plausibility.

`prepare.py prepare` copies exact canonical209 source, the accepted native bridge,
headers and licenses, then creates the single source diff and all 846 condition
records. It uses only source and metadata operations. The production staging
root is stale and never used. `prepare.py freeze` hash-binds source, every input,
actual baseline/reference recording, manifests, current canonical source,
prior reports, toolchain metadata and inherited instrument predicate source.
It must run before a compiler, DSP load or model prediction.

After source review, root must write `ROOT-GO.json` with the exact
`frozen_before_build_sha256` and an explicit `stages` list. No GO is created by
this preparation. After build, root must also pin `compiled_lock_sha256` before
parity. Before variant and assessment, root must additionally pin the completed
`baseline_parity_sha256`; source authorization alone cannot bypass those reviews.
Allowed execution stages are separate:

1. `run.py build`: compile byte-identical canonical source and the one candidate;
   retain commands, stdout/stderr, source and library hashes before loading.
2. `run.py parity`: accepted pinned native209 and the new canonical artifact
   must reproduce all 822 broad actual H2 recordings and all 24 Color25/Color0
   recordings word for word. Candidate output is blocked by any failure.
3. `run.py variant`: render every full candidate WAV and score the complete
   stereo recording, both channels, fixed windows, exact words, ordered-Float
   distances and all regression cohorts. The complete output set is hash-locked.
4. `run.py assessment`: use the unchanged V12 causal/finite-precision predicates
   in a separate interpreter, applying the fixed reference-floor predicate to
   the candidate. These are instrument checks, not private-state observations.

Use the existing SDK zigenv Python with `-B`; the shell's Python lacks NumPy:

```
"/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python" -B run.py build
```

The source fixes all gates before execution: all 846 per-record regression
limits and no former 1e-6 peak pass loss; overall, each suite and every cohort
mean RMS must not increase. All four Color0 negative stereo probe regions,
including all 16,384 measurement frames plus 37 extra frames, must match the
reference exactly. Each of the eight complete zero-left control records must
retain or gain exact sample words; their full aggregate must strictly gain
exact words, with no aggregate hiding an individual control's loss. All ten inherited instrument
gates must pass. Complete prefixes/prime/tail failures remain failures even if
the probe control succeeds. The old timing-specific delayed44.1k strict peak/RMS
target is reported as a different hypothesis, never claimed to have passed.

Known-data success alone does not permit promotion. Root must separately lock
fresh block127/128, coprime timing and continuous/binary/chirp validation inputs
and predictions before new reference output, and complete the actual artifact
and common-core checks if a general change is justified. No new reference
render, live runtime, Git, UI or device action is authorized by these files.
