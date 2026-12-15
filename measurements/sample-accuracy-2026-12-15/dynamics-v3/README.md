# Dynamics and Color-dependent limiter, v3

All measurements use generated audio and black-box renders through the user's
licensed reference plugin. No reference binary/source inspection is performed.

## Confirmed missing behavior: Color controls limiter softness

The reference limiter ceiling is `C = .9885520935058594`. Its normalized knee
runs from .9 at Color0 to1 at Color100. Color100 is a hard clip. The knee has its
own float smoother, separate from the EQ gain/frequency states:

```cpp
float limiterKneeState = .9f;
float target = .9f + .1f * float(rawColor);
float next = std::fma(controlDecay, limiterKneeState - target, target);
if (next == limiterKneeState) next = target;
limiterKneeState = next;

double knee = C * double(limiterKneeState);
double span = C - knee;
if (abs(value) <= knee) return value;
if (span <= 0) return copysign(C, value);
return copysign(knee + span * tanh((abs(value)-knee)/span), value);
```

Use the independently recovered control decays (44.1k 0x3f7f6b80, 48k
0x3f7f77c0, 96k 0x3f7fbc00). The existing tanh lookup table is usable with the
dynamic knee/span; the zero-span hard-clip branch is necessary.

This is isolated from all compressor and filter assumptions. A loud Left channel
and quiet Right channel receive the same linked gain. An F0 baseline with the
**identical Color trajectory** gives the actual filtered Left and Right signals.
For every sample whose quiet Right remains linear:

```
preLimiterLeft = baselineLeft * processedRight / baselineRight
```

This algebra cancels makeup, input Gain, compressor gain, filter response,
filter scheduling, and control timing in those paths. Baseline Right values too
close to zero are excluded to bound division error.

Discovery was C50, where the fitted curve had knee .95C and span .05C. This
explained the repeated .0117839 FS Gain-only residual. The law above was then
validated without fitted parameters on **new C25/C75/C100 noise and tone
references**, maximum error <=3.47e-7 FS. New dynamic0→100→25→75 Color steps give
maximum <=3.10e-7 and mean window RMS3.84e-8 using the normalized-knee float
smoother. Reusing smoothed ColorGain/8 is close but worse (max6.84e-6). Smoothing
absolute knee is also worse (2.98e-6); using raw Color fails at .02048 FS.

Files: `limiter_color_study.py`, `limiter-color-validation.json`,
`limiter_gain_check.py`, and the corresponding reference/plan folders. The
reconstructed samples are also saved as NPZ files for independent inspection.

Correcting the knee in the existing fixed-C50 Gain automation shadow model,
with all envelope constants unchanged, reduces maximum loud noise error
.0117834→4.646e-5 FS and tones .0117822→5.335e-5. Mean RMS errors reduce
.001468→8.70e-6 and .001981→9.89e-6 respectively. This validates the improvement
on both44.1/96k and all three Gain directions. See
`color-knee-gain-validation.json` and `color_knee_gain_check.py`.

## Warmed envelope arithmetic

`tools/research_sample_dynamics_v3.py` generates three fresh stereo-key probes
at44.1/48/96k, F0/F50/F100, with one complete warmup cycle. Training uses only the
96k amplitude ladder; all other rates and irregular/swapped stereo-key probes
are held out. Quiet measurement channels avoid the limiter. The measured F0
waveform supplies the actual filtered detector signal.

A common double-state calibration fits:

```
attack alpha = .008394291624571972
release alpha = .0006889700852827647
threshold scale = .9999715148659677
```

It improves held-out mean quiet-channel RMS1.645e-7→1.932e-8; maximum improves
4.54e-6→1.84e-6. Float-state/FMA/weighted-sum variants are consistently worse.
The release is essentially exactly `1 - float(.9993110299110413)`; the attack
is close to `1 - float(.9916056990623474)`. This is calibration evidence, not a
claim to have derived the actual coefficient formulas.

Applying that calibration unchanged to the independent corrected-knee C50 Gain
suite further reduces RMS to1.57e-6 noise /2.08e-6 tones and max2.13e-5. The common
threshold factor may be explained by the separately investigated base-gain
normalization, so it should not be added blindly as another independent constant.
Reports: `state-arithmetic-fits.json`, `production-envelope-comparator.json`, and
`calibrated-envelope-gain-validation.json`.

## Rejected topology alternatives

`stereo-link-validation.json` confirms the current detector order:
`follower(max(abs(L),abs(R)))`. Taking the maximum of separate followers worsens
loud noise maximum to .186FS; average/RMS variants are worse still.

`color-detector-validation.json` confirms Color EQ belongs in the detector path.
Using a separate pre-Color F0 recording for detector input worsens tones to
.277FS and noise to .040FS. All these comparisons retain the actual reference
linear audio path, avoiding filter-model error as the explanation.

These files do not certify sample equality of the complete candidate. Filter
coefficient arithmetic, filter activity, and other control paths require their
own validation and actual compiled builds.

An additional independent44.1k validation uses nonaligned event frames33091,
66189,99221. The normalized-knee FMA/snap model gives dynamic maximum2.827e-7 FS
and mean RMS3.85e-8, versus3.32e-6 for reusing ColorGainState and .01963 for raw
Color. StaticC25/C75/C100 maximum is <=3.71e-7. See
`limiter-color-validation-44100-odd.json` and `limiter_color_44100_odd_study.py`.
No coefficients were changed for this rate or scheduling validation.
