# V23: Color arithmetic, tiny signals and processing clocks

No Color DSP correction is accepted. Canonical production remains H2,
`677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6`.
The generated core, 58 protected runtime files, approved UI, 17 parameter
IDs/order, defaults, state and presets remain unchanged. No installation,
restart, version change or release accompanies this research checkpoint.
Sonic identity is not established; the large held low-Color errors remain.

## Three rejected corrections

All screens first build fresh H2 and reproduce every corresponding cached
stereo Float32 word and every original full/channel/window metric dictionary.
All baseline controls and final source/runtime audits pass. Candidate scientific
failures remain failures. Primary scores always retain complete original
stereo frames, levels, startup, events, callback cuts and tails.

| New graph | Targeted finding | Disposition |
| --- | --- | --- |
| Raw-six Float dot then raw-a0 output division, `02347bd1` | Improves all three Color25 targets, but all three Color100 RMS scores regress | Rejected |
| Normalized-five Float current/audio plus Color-only control no-snap, `e5d59919` | All six complete peak and RMS scores regress | Rejected |
| Callback ingress plus active filter feedback floor, `bef0df08` | Greatly improves zero-LEFT C0 recordings, but worsens active C0 and two old Color25 RMS controls | Rejected |

The first two use the unchanged six known 96 kHz/immediate/block128/
Gain-normalized1 records: Color25/100 at Fatness0/50/100. Each Color25 peak and
RMS must improve at least 1%; none of the six full peak/RMS scores or prior
passes may regress. No gate is waived.

For Fatness100/Color25, H2 full peak/RMS is
`.11674286425113678 / .014240506440888165 FS`.
The raw-dot graph changes it to `.040673911571502686 / .0011958444124518877`;
the no-snap composition changes it to `.24538871459662914 / .02961070668008337`.
The large improvement in one graph does not override its Color100 regressions.

The raw-dot original baseline compiled successfully, then the outer tool timed
out during verification. That attempt remains incomplete, with no stage audit
or audio. The explicitly named environment-only continuation preserves every
DSP, executor, data, compiler and gate byte, rebases output paths and increases
the outer time budget. It compiles its own baseline; the incomplete library is
never adopted. Both original evidence and continuation are retained.

The third graph asks a distinct missing-component question. It keeps the fixed
`1.e-18f` literal and callback phase from the already rejected V13 ingress-only
model, adding one declared signed bias after each active HP recurrence and
non-unity Color recurrence. Its per-stage sign alternates every 32 awake
stereo frames. Targets, controls, other processing and unknown-rate fallback
remain inherited. This is a parametric signal deliberately added to the DSP;
no measured output trace or setting-specific correction is inserted.

Its twelve-record screen adds the six fresh C0 polarity records as targets
(each needs at least 1% full peak/RMS improvement), retaining the six old
Color25/100 controls and strict nonregression across all twelve. This does not
reclassify or relax any earlier Color25 screen. All twelve baseline controls
pass exactly. The two zero-LEFT C0 recordings improve from peak/RMS
`6.324694220227137e-15 / 2.1501653028428264e-16 FS` to
`7.763056961585663e-18 / 3.1845397814440857e-19 FS`.
However, both negative-input recordings worsen in peak and RMS, both positive
recordings worsen in peak, and the old Fatness0/50 Color25 RMS scores regress.
All fourteen failed gate instances are preserved. Approximate agreement with
a zero-input trace does not identify the active-audio implementation.

Independent audits reproduce every baseline/candidate container and raw hash,
complete/channel/window metric and gate for all three graphs: 12, 12 and 24
output buffers respectively. No rejected graph receives a product build,
promotion, installation or a stability claim.

## Effective EQ descriptions

The real-biquad diagnostic retains all 36 admitted rate/history/Color groups,
all 96 bins and all eight period/level/channel curves per group. It fits one
unrestricted real equation-error least-squares representative to the fixed
period0/full/LEFT curve and evaluates every retained curve without refitting.
Existing observational failures remain recorded.

Color25 worst magnitude residuals across all eight curves range from about
`.000327` to `.001661 dB` across the six rate/history contexts. These are close
effective descriptions in these windows, not recovered private coefficients,
a stationarity proof, a globally optimal transfer fit or a production table.
All selected representatives are stable. Color0 is structurally nonunique
and has rank3; the nonzero Color representatives have rank5.

A separate predeclared algebraic diagnostic maps all existing representatives
to descriptive ideal peaking coordinates and retains both coupling residuals.
It performs no new fit, projection, rounding search, PCM read or product edit.
C0/nonunique representatives are not physically inverted. DC and Nyquist are
explicitly **unmeasured extrapolations**, not measured endpoint responses.
A retrospective independent review verifies the algebra and these limits.

## Full positive, negative and zero-input comparisons

At 96 kHz/block128/Fatness0/Gain0 dB, three Color settings (0/25/100) receive
matched positive, negative or literal-zero LEFT input. RIGHT is the same
exact +/-1/64 square with a 96-frame half-period. Every complete recording has
192000 conditioning frames, 192000 stimulus frames and a 96037-frame tail.
Two fresh-process repeats produce 18 files per native/actual/reference role.
Every process handles exactly one file and one plugin instance.

The original source-only two-process draft is preserved, unexecuted. Review
found that processing multiple different files in one process could confound
polarity with process-global state. The successor removes that confound.

All 18 actual H2 VST3 recordings match native predictions word for word before
reference capture. All 27 A/B repeat pairs are word-exact. The reference's
zero-LEFT channel is nonzero throughout every 480037-frame recording; H2
returns numerical zero. Reference LEFT positive-plus-negative and its
matched-zero-adjusted contrast peak near `6.5e-12 FS`; H2's corresponding
contrasts are zero. These are secondary observations, never raw-score
corrections. RIGHT is not polarity-inverted, so its sum is not an oddness test.
The tiny traces do not explain the much larger `.0003289878368 FS` complete
Color25 error in this panel.

Independent audit checks all 54 WAVs, all 54 complete Float64 contrast arrays,
all primary/channel/window/observation/activity metrics and all metadata.
Every result agrees exactly.

## Clock and guard experiment

An existing-data diagnostic finds a sustained, structured zero-LEFT signal,
not simply a transient decaying to zero. After startup, C0 LEFT RMS stays near
`2.10e-16 FS` and C25 near `3.16e-16 FS`. Phase structure alone cannot identify
its cause: the original RIGHT period192 shares factors with 32/64/128 clocks.

A separately declared experiment uses three contexts at Color0/25, with two
fresh-process repeats and 12 files per role:

- A: original RIGHT half-period96 and host block128.
- B: RIGHT half-period97 and host block128.
- C: exactly the same input words as B, with host block64.

Every role first reproduces all four old A recordings word for word; only
then may it capture B/C. All 12 actual/native recordings match exactly before
reference acquisition. All repeats pass. Changing A to B leaves every
reference LEFT word identical. Changing B to C produces the first LEFT word
and numeric difference at frame64 in all four reference cases. The complete
LEFT contrasts peak at `6.54e-18 FS` for C0 and `6.83e-18 FS` for C25.
This identifies a public sensitivity to callback packing in this context;
it does not uniquely identify a private clock, noise source or insertion site.

A separate plan, frozen before acquisition, adds phase256 and fixed-lag
self-comparisons at 32/64/128/192/194/256 without choosing a best lag. These
are periodicity diagnostics, never alignment or latency estimates. Full
records and every overlapping sample remain represented. Independent audit
recomputes all 124704 rows across both phase tables, all fixed-lag/sign-flipped
metrics, context contrasts, first-difference witnesses, caches and receipts
with zero differences.

## Latency remains separate

The polarity study records 36 actual/reference latency reports; the clock
study records another 24. All report zero samples with compensation disabled.
All twelve excited LEFT recordings per role in the polarity panel first
differ significantly from their matched-zero response at the known input
frame192000 (fixed threshold1e-12 FS). No lag or shift is fitted or applied.
The clock study has literal-zero LEFT input, so no LEFT input onset is assumed.
These are hosted raw-plugin measurements, not MPC physical I/O measurements;
the approved wrapper's declared 32-frame latency is unchanged.

## Exact scope and preservation

The prior review confirms that V12 and V15 exclude complete **conditional**
unforced Float DFI and TDF2 families, rather than just a selected coefficient
vector. Their literal-input, observed-state, stationarity and no-forcing
premises remain unestablished. This new tiny-signal evidence must not be
silently treated as rounding slack inside those old proofs.

A source/symbolic review also closes a tempting untested combination: removing
Float normalization casts cannot rescue V16's previous-target raw-six graph.
Its retained negative strict-Jury margin is much larger than the maximum
possible normalization-rounding error. The old safety failure remains a real
blocker; no new candidate or numerical replay is prepared to bypass it.

All sources, failed source-preparation attempts, unexecuted drafts, compiler
and stage failures, metadata, independent audits and outcomes are retained.
The portable archive preserves text bytes directly or through documented
lossless gzip aliases; audio, arrays and compiled artifacts remain local with
full hashes. Root metadata-only execution helpers are preserved byte for byte.
Historical absolute paths and source/HEAD guards remain unchanged; reproducing
a historical run requires its context or an explicitly reviewed new binding.

There is no fitted audio gain/delay, alignment, normalization, floor-trace
correction, endpoint/history table, proprietary inspection or use of reserved,
off-grid or C.067 recordings. The next investigation is an exact conditional
instruction-family test with all feasible choices retained, not a best-error
fallback. This checkpoint records evidence and rejections; it does not claim
the remaining Color discrepancies are fixed.
