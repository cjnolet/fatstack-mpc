# Cold 44.1 kHz HP2 and two-section cascade

The frozen research cascade matches **all 1,024 active stereo samples exactly**
across eight new complete waveform recordings. Complete raw maximum error,
including preactivation silence, is 1.00000005e-18 FS. The reference emits a tiny
additive signal before activation; the research model emits zero. No alignment,
startup removal, fitted gain or output normalization was applied.

This identifies the two high-pass sections at 44.1 kHz while all later stages
are asleep. Both sections wake on the same frame in these probes. The result
does not establish full-plugin equality, arbitrary stage wake behavior, or
production acceptance. No production DSP, UI, Git or MPC changes were made.

## Constructing an isolated HP2 input

The independently validated HP1 model is inverted offline so its output follows
a linear ramp above the HP2 wake boundary. HP2's numerator annihilates the ramp,
keeping its output below the wake boundary for all downstream stages. The float
inverse chooses the closest output among the analytic input estimate and its
16 neighboring floats in each direction.

The guard construction and input bounds were frozen **before reference audio**.
The raw input is bounded at 32 FS, predicted HP1 output at .002 FS, and inverse
target error at 2e-6 FS. These are constructed offline identification signals;
their magnitudes and signal family do not represent a complete musical-audio
validation.

Both predeclared guards pass: reference complete peaks are 4.943788e-6 and
5.365169e-6 FS, strictly below the public -100 dB boundary. The lower-peak guard
is selected by the recorded rule. Its input peak is 13.7891 FS. All 84 subsequent
signed, half-amplitude and inverse-HP1 impulse recordings also remain below the
downstream wake boundary. Their model residuals, including zero-history bias,
reach 1.658674e-13 FS. No failed probe was removed.

## Observable HP2 coefficients and arithmetic

HP2 shares the measured initial float coefficients with HP1. Use the current
coefficients, then advance with 32 float additions and hold the accumulated
values thereafter. Numerator coefficients obey `b1=-2*b0`, `b2=b0`.

| Coefficient | Initial bits | Step or observable increment | Held endpoint bits |
|---|---|---|---|
| b0 | `0x38529c89` | float step `0x3cff2c09` | `0x3f7f2f51` |
| a1 | `0x3ffd47f6` | float step `0xbdfe3b7e` | `0xbfff2f09` |
| a2 | `0x3f7a9d15` | coefficient bits + `0x1e11` each phase | `0x3f7e5f35` |

The representative a2 step in the source reproduces the measured rounded
coefficient curve; its hidden unrounded step is not uniquely identified.
State arithmetic uses chained float FMAs in direct-form-I order: `b0*x`,
`b1*x1`, `b2*x2`, `-a1*y1`, `-a2*y2`.

Known HP1 output and paired HP2 observations first yield bounded per-phase
linear equations. The resulting float-step neighborhood is scored against
both complete guard recordings. A unique candidate in the recorded 75-model
neighborhood matches all 128 guard samples bit for bit. This is analytic float
coefficient reconstruction; no physical frequency/Q fitting is used.

## Independent validation after freezing

`CASCADE-MODEL-LOCK.json` freezes the source and compiled research model before
the new inputs and reference renders. The model source SHA-256 is
`9dd247cb9e0f895cc368ef845ba281c5854f86329f6810108f3872fe2ff33a47`.

The new seed is **2026121535**. Eight random/sparse left-waveform probes use new
activation onsets 5/29/67/131. A predeclared model-only selection chooses two
new guard levels from 1.1e-5/1.2e-5/1.3e-5/1.4e-5 before reference rendering.
The selected levels are 1.4e-5 and 1.3e-5; their raw input peaks are 19.3048 and
17.9258 FS. Every case is retained.

Every active stereo sample matches bitwise: 8 recordings × 64 frames ×
2 channels = 1,024 samples. Complete raw maximum error is 1.00000005e-18 FS,
entirely before activation. The largest reference output is 3.813319e-6 FS,
so every downstream-asleep requirement passes. The unchanged model was used
to generate the pinned predictions before any fresh reference audio.

## Evidence and reproduction

`coefficient-derivation.json` retains every phase equation, float neighborhood,
guard score and complete training metric. `fresh-input-lock.json` records all
guard choices, inputs and model predictions before rendering.
`fresh-results.json` retains complete raw metrics and every isolation check.
The original guard and probe construction scripts are preserved as numbered
snapshots matching their earlier locks.

`tools/research_hp2_cold_discriminator_v6.py` generates and renders the public
black-box probes. `tools/validate_hp2_cold_v6.py` derives, freezes and validates
the research model. `HP-cascade-model.cpp` is a self-contained research source.
WAVs, NPY prediction arrays and the generated dylib remain local, represented
by the retained hashes. The earlier validated HP1 study remains unchanged.
