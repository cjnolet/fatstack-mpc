# Sonic matching investigation — iteration 11

Production remains raw/Desktop **0.2.9** and MPC **0.2.21**. No iteration-11
algorithm is accepted. The separate-log compressor graphs are rejected, and the
isolated first-Color-wake candidate fails its original complete selection gates.
The installed MPC is unchanged.

This investigation uses public audio/parameter interaction with the installed
reference and owned/licensed source. Complete raw stereo recordings retain
prefixes, startup, automation, idle and tails, without alignment, normalization,
fitted output gain or sample corrections. Identification and old-data selection
are not independent validation or proof of whole-plugin sonic identity.

## Reconciled joint-control benchmark and largest gaps

The other chat's pushed benchmark, `bd746486e69636740600146e968adc0b4ec8069c`,
is reconciled as the direct successor of the previous investigation checkpoint.
It changes measurements only; runtime source/UI bytes are unchanged. Its
[complete report](../three-knob-benchmark-2026-12-15/REPORT.md) retains 2,100
actual renders and all failures. Only 84 of 978 primary comparisons meet the
1e-6 FS whole-record peak limit; that count is not a sonic-similarity percentage.

The separately frozen [triage](three-knob-triage/REPORT.md) analyzes all 786 main
grid/automation scores and independently rereads 84 complete raw pairs. No
off-grid holdout data enters its calculations or probe selection.

- All 27 static grid cases above .01 FS error have Color 25%. At 96 kHz,
  Fatness 100%/Color 25%/Gain +36 dB has complete peak/RMS error
  `.116742864/.0142405064` FS with immediate audio, versus
  `.003855795/.0002877816` FS after the fixed silence prefix. Large error remains
  late in the recording. Fatness-zero controls retain this Color concentration.
- A separate 44.1 kHz delayed rapid-jump case reaches `.967933502` FS peak
  error. Its first 100 ms accounts for 99.9667% of squared error. Host-block
  segmentation changes both products under some histories, so universal
  block-invariance would be an incorrect reference contract.

These observations prioritize retained Color behavior and startup/automation
interaction alongside the smaller compressor numerical mismatch. They do not
identify a proprietary mechanism or justify a setting-indexed correction.

## New silent-first Color isolation: declared gate fails

The [preparation](color-silent-first/PROTOCOL.json) prepends exactly 768,000
positive-zero stereo frames to the first 256,421 frames of each retained
96 kHz C1 isolation input. Guard/probe words, exact quarter/eighth public Gain
bins and relative timing are preserved; the same-Gain event shifts to frame
936,000. Five zero/signed/full/half inputs at two scalar settings produce ten
new reference recordings and ten actual unchanged-H2 recordings. Native
predictions were frozen first.

The [independent audit](color-silent-first-audit/REPORT.md) verifies all
**20,488,420 actual/native sample words exactly**. All ten complete raw
H2/reference comparisons pass 1e-6 FS, with worst peak `2.4400651454925537e-7`
FS; none is wholly bitwise exact. Quiet tolerance passes do not establish
sample identity.

The extraction-eligibility conjunction remains **false**. Four signed contrasts
after matched-zero subtraction exceed the declared `2e-17` limit at seven
shared offsets, reaching `2.417787719127171e-17`. Each failed residual equals
`-2*matched_zero/known_gain` exactly; raw positive and negative values themselves
cancel there. Half-level and quarter/eighth controls pass. Prefix floor words
are approximately ±1e-18 and alternate sign by 128-frame host call. This is
descriptive evidence of a nonadditive float/floor interaction, not a recovered
forcing law.

The [finite coefficient family](color-silent-first-kernel/README.md) was frozen
before outputs but **not executed** after the failed gate. No new coefficient
endpoint, target law or model lock is selected. A frozen-auditor duplicate-key
reporting error overwrote intervention probe labels; the original source and
results are preserved, with a separate independently checked label supplement.
Eligibility and numerical metrics are unaffected.

## Compressor laws and exact current-source coordinates

The [separate-log scalar study](compressor-law/REPORT.md) rejects all three
alternative public-log graphs. All 7,662 H0 controls pass; independent Python
reconstructs all 30,648 C++ words. None of the alternatives closes an active
current-F0 constraint, and historical positive-F constraints mostly regress.
No full DSP candidate follows from that screen.

The [joint-coordinate screen](compressor-law-feasibility/REPORT.md) found a
conditional historical conflict, then a separately frozen
[current209 replay](current209-positiveF/REPORT.md) checked its portability.
The read-only instrument reproduces all nine complete current-source audio
outputs over **1,728,306 sample words exactly** before state interpretation.
All guards, 7,992 individual and 2,664 common own-source inverse controls pass.
All 2,664 recomputed reference unions restricted to the old domain reproduce
the immutable historical constraints. The independent scalar auditor checks
15,984 individual inverses and 5,328 common unions.

Only 18 historical envelope values equal current209 exactly, while all 2,664
threshold and reduction words agree. Rechecking rather than assuming portable
envelopes was necessary. The important conflict survives: F100 frames 24011
and 24027 have the same current float32 ratio/branch, but disjoint singleton
reference reduction sets, words `1050962560` and `1050962432`.

Under the documented common-path/envelope coordinates, changing only a helper
or exponent consuming that fixed rounded ratio cannot close both. Different
state/coordinate precision or a joint general law remains open; these are
conditional inferences, not observations of private reference state. All three
F0 replay recordings are wholly reference-word-exact; six positive-F recordings
retain worst peak `3.0249357223510742e-6` FS and RMS approximately
`6.51517e-8…6.55206e-8` FS. Every raw score is retained.

## Isolated first Color wake trial

`color-own-wake/` freezes one general state-transition hypothesis: snap initial
Color coefficients when its own stage first wakes, instead of initial raw-input
activation. Targets, absolute interpolation, double Color audio, all other
arithmetic, control clocks, gates and parameters remain unchanged. A separately
compiled refactor must first reproduce unchanged native/current actual H2 on
all **822** selected grid/automation/block cases. No off-grid holdout is used.

The complete selection gates require no per-record peak/RMS regression above
1e-6 FS, no peak-pass loss, nonincreasing overall and all 18 cohort mean RMS,
and strict full-record peak/RMS improvement for the large 44.1 kHz delayed jump
case. All candidate recordings and every failure/tie remain local with hashes.
Even passing this existing-data screen would require fresh validation and
actual-artifact proof before a production change.

**Rejected.** All 822 unchanged/native/refactor recordings first matched the actual
H2 goldens over **1,082,388,776 sample words exactly**. The candidate then
failed 4 of its five original gates. Complete mean RMS changes
from `0.000338114800311` to `0.000338114830461` FS.
The targeted delayed-jump peak changes from `0.967933502048`
to `0.967933502048` FS; its RMS changes from
`0.018129300643` to `0.0181293272547` FS.

See [the complete trial report](color-own-wake/REPORT.md) and
[independent score audit](color-own-wake-audit/REPORT.md) for every cohort,
regression, tie and gate. No candidate source is synchronized into the raw
plugin, desktop or MPC wrapper; no release follows from this trial.

## Evidence and unchanged product

All original freezes, failed preparation attempts, scripts, public licenses,
input/artifact/output hashes and complete scores are preserved. Large textual
JSON is stored losslessly as deterministic gzip at check-in, with original-path
aliases and exact-byte roundtrip verification. Audio, compiled libraries,
arrays and caches remain local; they are not removed from the research archive.

Canonical raw source remains
`094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b`.
The accepted −36…+36 dB Gain mapping, Gain–Fatness–Color layout, all 17 MPC IDs
and current wrapper behavior are preserved. No new device action, Mac plugin
installation, package publication or release occurs in this investigation.
