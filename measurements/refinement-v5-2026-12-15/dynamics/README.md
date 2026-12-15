# v5 isolated attack/release discriminator

Keep the production double peak envelope and attack unchanged. New step probes
strongly reject squared-power detection and gain-domain smoothing, but the locked
float arithmetic alternative does not improve independent validation overall.
No product, core, skin, Git, or device edits were made.

## New discriminator and freeze

`tools/research_dynamics_v5.py` first renders alternating-polarity amplitude
plateaus with quiet start/end guards, a quiet measurement channel, and off-grid
Fatness .41/.67/.89 at 44.1/48/96 kHz. Guards and carriers stay above the 1e-5
activity threshold, avoiding the separate idle-state question. The F0 control
never reaches the limiter; its complete recorded waveform supplies detector input.
No filter coefficients are fitted. All tests retain accepted measured-coordinate
P² normalization and use the public fastapprox gain/power helper.

Domain models receive independent attack/release fits using only the 96 kHz
training recording. Arithmetic candidates keep the accepted float-rounded
32.9 ms release and fit attack only. Selection uses complete training quiet-channel
RMS. `model-lock.json` freezes every candidate, coefficients, helper/script/source
hashes, and selected model before validation is generated.

Training seed:2026121521. Independent validation seed:2026121522. Validation uses
new amplitudes, durations, opposite-channel burst keys, and unseen Fatness
.46/.73/.94 at all three rates. `validation-frozen-before.json` freezes those new
inputs/plans before rendering. There is no output alignment, trimming, level fit,
or post-validation model change. Production source remains SHA256
8de1be7ed587027b1a3bdaaaf58b375cc8b8641b9a28ba2f8c24ce0529b8c056.

## Topology result

Mean complete quiet-channel RMS on the 18 independent validation cases:

| Domain | Mean quiet RMS | Worst quiet sample | Mean stereo RMS |
|---|---:|---:|---:|
| Production peak follower | 5.708e-8 | 1.080e-6 | 5.271e-7 |
| Squared-power follower | 2.459e-4 | .01101 | .001467 |
| Log-gain smoothing | 2.864e-4 | .006597 | .004227 |
| Linear-gain smoothing | 3.288e-4 | .006602 | .005531 |

This identifies peak-envelope behavior; it does not establish the exact attack
coefficient or every finite-precision operation.

## Locked arithmetic candidate is rejected

The training winner used float alpha FMA after converting measured F0 level into
pre-makeup coordinates (`scale=1/(P*fast_db(1))`), fitted attack
.00839442573740637, and fixed release .0006889700889587402. Its small training
advantage did not generalize:

| Independent validation | Production | Locked float candidate |
|---|---:|---:|
| Mean quiet RMS | 5.708e-8 | 5.748e-8 |
| Mean stereo RMS | 5.271e-7 | 5.364e-7 |
| Worst stereo sample | 4.417e-5 | 4.417e-5 |
| Quiet cases passing 1e-6 | 15/18 | 16/18 |
| Stereo cases passing 1e-6 | 6/18 | 6/18 |

The candidate improves quiet RMS in9 cases, regresses in7, ties2; stereo maximum
improves in1, regresses in8, ties9. The extra tolerance pass does not override the
worse aggregate and regressions. No alternative was chosen after observing these
results. The fitted free-release peak model also generalized worse than production.

## Scope and evidence

These are isolated research prototypes using the actual reference F0 filter path,
not complete production-plugin renders. Complete raw stereo metrics apply the
independently measured C0 limiter to that reference-derived path. They must not
be presented as whole-plugin sample equality. Full recordings, including guards,
are compared; the quiet channel is fixed per file and no sample mask is used.

`training-results.json` and `validation-results.json` retain all models and raw
metrics. `selected-comparison.json` lists every selected-candidate regression.
`evidence-manifest.json` inventories input, plan, reference WAV, report, script and
helper provenance. The 24 independent validation WAV hashes were rechecked after
the run. No reference source or binary inspection was performed.
