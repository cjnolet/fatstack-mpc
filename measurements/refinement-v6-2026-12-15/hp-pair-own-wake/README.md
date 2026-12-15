# Private HP pair integration with independent wake clocks

The complete processor now reproduces all 18 targeted first-HP2-wake samples
exactly using independent HP startup clocks. The frozen shared-clock control
matches none. Both HP sections prepare their per-frame float coefficients after
their own `gate.begin`; only an awake stage advances its 32-addition ramp. Both
channels consume the same prepared coefficient records.

The measured float kernels, coefficient bits, increments, initial values and
48/96 kHz constants remain unchanged. This is a private integration experiment;
no production, UI, Git or MPC changes were made. Existing frozen sources remain
preserved, and the two scheduling diffs are retained.

## Source containment and isolated traces

The public-gain source is `hp_pair_own_public_gain.cpp`, SHA-256
`431d5f4838e39edb8b8137c0a046578de25eb4c29bc081546eb34538cc753dca`.
The keep-gain alternative is `hp_pair_own_keep_gain.cpp`, SHA-256
`0b13c392f27ed45231ed01df3ad677b13634eb5d0f0d84ce1890f15500df850d`.

The full processor preserves every frozen isolated validation result:

| Isolated family | Recorded samples | Exact matching samples | Maximum raw error |
|---|---:|---:|---:|
| 44.1 kHz HP1 | 3,814 | 1,536 active stereo samples | 1.00000005e-18 FS |
| 44.1 kHz cascade | 1,952 | 1,024 active stereo samples | 1.00000005e-18 FS |
| 48/96 kHz HP1 | 131,072 | 131,072 | 0 |
| 48/96 kHz cascade | 230,400 | 230,400 | 0 |

The 44.1 kHz remainder is preactivation silence containing the tiny reference
additive signal. It is retained in all raw errors. The 48/96 kHz cascade tests
replay exactly the reference host's 12 warmup cycles, then score the complete
13th recording cycle. No alignment, gain fitting or additional trimming is
applied. These are existing frozen integration checks, not new independent
reference measurements.

Both own-clock gain alternatives give the same isolated results because later
gain stages are asleep. The separate first-wake check explicitly keeps those
stages asleep as well, so its correct clock cannot be explained by a scalar.

## Existing 616-case regression

The v0.2.5 native baseline matches all 616 previously frozen native audio hashes.
There are 549 audio cases and 67 separately reported silence controls.

The own-clock public-gain model produces **identical audio bytes to the frozen
shared-clock HP-pair control in all 616 legacy recordings**. Their larger host
chunks already wake both HP stages together. The corrected clock adds no
changes to this dataset while fixing the targeted one-frame-block behavior.
All 264 recordings at 48/96 kHz are also explicitly checked for byte containment.

| Rate | Audio cases | Baseline mean RMS | Own-clock public mean RMS | Baseline max | Own-clock public max | Raw 1e-6 passes |
|---|---:|---:|---:|---:|---:|---:|
| 44,100 | 315 | 2.46855693e-4 | 6.62659163e-5 | .0496200323 | .0494917631 | 24 |
| 48,000 | 117 | 1.64879913e-4 | 7.19874923e-5 | .0526686907 | .0533400178 | 25 |
| 96,000 | 117 | 5.19538323e-4 | 2.74774597e-4 | .256154537 | .255929470 | 24 |
| All | 549 | 2.87498136e-4 | 1.11921545e-4 | .256154537 | .255929470 | 73 |

The public-gain model has 30 strict case regressions in either raw RMS or raw
maximum versus v0.2.5; the keep-gain alternative has 29. Every regression is
retained. The public model's 48 kHz maximum increases by about .000671327 FS,
which violates the existing acceptance rule. The keep-gain alternative also
fails that rule. Neither source is accepted for production based on this trial.

Remaining full-path errors are much larger than the isolated HP errors. Passing
these kernel and scheduling checks does not establish a complete nonlinear
plugin match. Independent full-plugin validation is still required after the
remaining stages are resolved.

## Evidence and reproduction

`DECLARATION.json` freezes sources and dependencies before evaluation.
`isolated-verification.json` retains every first-wake and isolated-recording
metric. `results.json` retains all complete/settled metrics, all rows and strict
regressions for every model. `containment.json` retains the per-recording audio
hash comparison. Scheduling patches show the complete implementation delta.

`tools/trial_hp_pair_own_wake_v6.py` provides `prepare`, `verify`, `evaluate` and
`containment`. Existing source/report outputs are frozen. No new reference
audio was rendered; native helper binaries were temporary and removed.
