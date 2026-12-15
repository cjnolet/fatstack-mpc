# Attempted causal Color isolation: gate preflight

The frozen preflight passes seven of eight declared checks. The direct
coefficient experiment is stopped: a left DC response differs from the assumed
unity-DC Color path by 45 float ULP, exceeding the declared 16-ULP limit. No
Color .04 impulse experiment or isolated-coefficient claim was made.

Public helper arithmetic alone selected normalized Gain .3327597677707672
(float bits 1051352957) for exact .25, and .2491404414176941 for exact .125.
Both outputs remain exact under three plausible float implementations of the
measured 72 dB normalized mapping. Selection uses the middle of the first
longest contiguous hit run; no reference output selects the bins.

At 96 kHz, a right .03125 sine primes the path for .25 seconds, then falls to
9.8e-6, below the exact activity boundary. HF6720 should retain Color1 activity
through its boosted output; LF40 and Color0 provide negative controls. Five
settings cross constant quarter/eighth/midpoint Gain, midpoint-to-quarter at
1.75 seconds, and Color0/quarter. A left 2^-18 DC step from 3.9 to 4.3 seconds
tests surviving high-pass rejection and the terminal scalar. Ten public
reference recordings use a frozen 128-frame host plan with no warmup.

The late observations are:

- Color0/HF and Color1/LF become raw input within 1e-18 FS.
- Color1/HF remains colored with quarter Gain: right peak 6.1538963e-6 FS,
  below the activity threshold, versus 2.7617400e-5 at midpoint Gain.
- Quarter/eighth right output has exact power-of-two equality. Late quarter
  Gain converges to constant-quarter output with identical audio bits.
- Left DC remains flat, ruling out ordinary active HP DC rejection. Its quarter
  result is 9.536794323139475e-7 versus the assumed 9.5367431640625e-7:
  +5.11591e-12 FS, +5.36442 ppm, or 45 ULP. That fails the frozen test.

The failed test assumes Color's own DC gain is unity; it does not by itself
prove the physical isolation failed. An analysis of these existing recordings
finds the same +5.36442 ppm factor with eighth Gain. The midpoint/quarter DC
ratio is 4.4877903520 versus 4*fast_db(1)*P = 4.4877904885, agreeing to 3.04e-8
relative. Under that independently measured public normalization law, inferred
quarter Gain is .2500000076, within float-output rounding. This supports a
non-unity finite-precision Color DC response as an explanation, but it does not
replace the declared criterion or establish exact coefficient bits.

preflight-results.json preserves every check, window and failure;
existing-DC-diagnostic.json keeps the later causal-ratio observation separate.
No criterion was relaxed, and no direct Color extraction followed the failure.

The first analyzer rejected decimal serialization (.332759767770767 versus
.3327597677707672) before scoring. ANALYSIS-RECOVERY.json preserves the reason
and hashes. The separate corrected analyzer compares exact intended float32
parameter bits and exact event frames; all audio, plans, DSP and numerical
isolation predicates remain unchanged. The original frozen analyzer is intact.

All work is confined to this research directory. No production/core/UI, Git,
installation or device action occurred. Source remains the frozen v0.2.5.
