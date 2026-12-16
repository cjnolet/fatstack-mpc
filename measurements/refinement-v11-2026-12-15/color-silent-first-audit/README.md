# Independent C1 silent-first gate and raw-score auditor

`audit.py` reads prepared inputs, locks, manifests and supplied recordings only.
It has no renderer, compiler, DSP import or coefficient-extraction path. It
never changes production source, an input, a prior failure, Git, UI or a device.

Run `selfcheck` once to check the metric implementation using in-memory scalar
arrays only, then `freeze` after the sibling preparation lock exists and before
any native or actual output. `freeze` independently verifies the exact new
positive-zero prefix and retained old input suffix, public parameter words,
events, source/artifact dependency hashes, old reference operands and root's
separate finite kernel-family lock. Any preparation error is retained and stops
the auditor freeze. It checks that all output paths and the renders directory
are absent. `score` is read-only with respect to the experiment; it creates its
receipts here and refuses to overwrite them.

The top-level `eligible_for_extraction` is the exact conjunction frozen in
`FROZEN-BEFORE-OUTPUT.json`, including fresh format/manifests, unchanged
dependencies, full native/actual baseline equality, right-channel scalar and
causal checks, quarter probe headroom, declared left scalar/sign/half residual
limits and conditional guard/timeout evidence. No old pass is copied as a new
gate result. Any failed gate remains failed. Complete baseline/reference raw
accuracy is reported independently and cannot rescue a failed isolation gate;
quiet1e-6 passes are not evidence of exact coefficients.

The activity trace divides the observed right output by the declared exact
quarter/eighth scalar. Calling that the pre-Gain signal assumes the inherited
stage-order/public-scalar/sleep model. The recording does not directly observe
private state. The auditor labels this inference and separately reports
observed quarter output being below the threshold for one second before the
probe. This scope does not freshly rerun the historical C0, LF, midpoint or
late-Gain negative controls, and it does not claim all old preflight predicates
were re-proven. Both potential falsifying quiet runs and nonzero zero-history
traces remain visible.

Primary metrics cover every sample of all ten complete stereo actual
baseline/reference recordings, including the eight-second prefix, guard prime,
probe and37 trailing frames. No trim, gain fit, alignment, normalization or
zero-trace injection is available. Literal float-word equality, a monotonic
ordered-float distance, subnormal/near-zero differences and signed-zero
differences remain in the scores. The two signed zeros have adjacent ordered
ranks, distance1; they still have zero numerical error.

Only named identification diagnostics use the known4/8 inverse scalar and2x
half-level relationships. Odd/even responses retain the matched zero and do not
replace raw comparisons. Old reference suffix comparisons use the declared
input-history correspondence and are labelled interventions, not aligned
primary scores. Their role is descriptive and no own-static equality is
required. Outputs are hashed before and after scoring, and the gate receipt
binds every exact recorded file for the parent to verify before extraction.
