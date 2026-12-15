# Temporally separated Fatness and key interventions

This frozen follow-up separates a Fatness-only transition from later key-only transitions. Actual quiet-witness errors concentrate in the Fatness transition: up to 1.03470e-6 FS, compared with at most 1.41095e-7 FS for the later key attack and 2.80328e-7 FS for release. Weak makeup error stays at most 1.86265e-9 FS. These results narrow the residual toward the moving threshold/control coordinate, but do not establish its exact law.

## Frozen experiment and complete scores

`FROZEN-BEFORE.json` was written before all 18 new actual outputs. It pins current source207/skin214, both plugin binaries, host, public math, input files, scripts and plans. Rate is 96 kHz, block 64, length 288,017 frames. C0, Gain0 and nominal Output0 remain fixed.

Every input uses a period-2 `+−` carrier on both channels. This differs from the period-4 `++−−` right carrier in the first short experiment. The same left witness is ±2^-12 in all files. The weak right channel is ±2^-11. Strong key A is ±2^-4, doubles at 2.5 seconds, then becomes ±2^-5 at 2.75 seconds. Key B's right input is exactly 2× A throughout; their left channels remain identical. Cases are F0, F100 and F0→F100 at 2 seconds. Thus two seconds of constant input precede the Fatness-only event; key-only events follow after another half second.

All declared amplitude and denominator checks pass. F0 key outputs remain below the limiter, weak complete stereo and strong left outputs remain below .2 FS, and all left denominators exceed 1e-6 FS. Actual F0 key B is exactly float32(2× key A), and all F0 left witnesses are bitwise identical in each plugin. Complete raw stereo and left-channel scores include every frame; additional phase metrics are explicitly labeled.

For the F0→F100 case:

| Phase | Key A left max FS | Key B left max FS |
| --- | ---: | ---: |
| Precondition | 2.91038e-11 | 2.91038e-11 |
| Fatness only, 2–2.5 s | 9.59262e-7 | 1.03470e-6 |
| Key attack only, 2.5–2.75 s | 1.41095e-7 | 4.70318e-8 |
| Key release only, 2.75 s–end | 2.80328e-7 | 1.41561e-7 |

The largest complete stereo error is 1.80006e-5 FS, including the strong key channel. Current FATSTACK is still not sample-identical to the reference. Both products' F-step and static-F100 outputs are bitwise equal in all 12 declared settled-history windows. No knob-path-dependent endpoint is needed for this regression.

## Absolute detector-bound limitation

Constant sample input did not produce constant filtered magnitude. F0 key A spans .0696363375–.0706071183 FS over the declared .2–2.5-second constant-key window; B is exactly 2×. The experiment therefore retains broad conditional envelope bounds rather than assuming an ideal LTI steady sinusoid. The effective static threshold intersection is .0197055093–.0199803389; all eight fixed arithmetic laws fit all 16 informative broad threshold intervals. Those absolute intervals cannot distinguish the laws. Later owned-only `../natural-carrier-check/` reproduces this behavior directly in the float HP kernels; it is not merely the old period-4 quadrature effect.

## Static-control cancellation removes that waveform confound

After the primary analysis, `RELATIVE-COORDINATES-BEFORE.json` locked an additional existing-data analysis before computing its results. Let `r` be the ratio argument inferred by enumerating the frozen public fastpow function from the strong/weak quiet-channel gain interval. Under the previously supported feed-forward peak topology, the same input has the same detector trajectory regardless of Fatness. Then:

```
T_step / T_static = r_static / r_step
E(t) / E(before key) = r(t) / r(before key)
```

The first identity cancels the actual detector waveform using the simultaneous static-F100 control. The second cancels the unknown absolute settled threshold using key-only transitions. P² and any constant detector scale cancel. These are inferred effective relative coordinates, not observations of proprietary envelope or threshold state.

Strict strong/weak final-float rounding intervals are propagated through the fixed local public-pow inverse search; outer ratio float words are expanded to their half-ULP input-rounding cells. All incompatible and near-unity points remain reported. Twelve unique inverse queries have no compatible word under this strict scalar/final-round-only assumption. Earlier evidence already shows that this precision model is incomplete; no interval was widened to hide those cases.

The two keys yield overlapping relative-threshold intervals in all six cases where both are informative. Of 15 two-sided relative-threshold constraints, current arithmetic fits 13; the unfused delta and double alternatives also fit 13, while weighted-sum alternatives fit fewer. No arithmetic fits all constraints. The largest current interval violation is .000465193 in the dimensionless T/T_static coordinate. No threshold candidate is promoted.

For key-only transitions, the unchanged accepted envelope prediction fits 38/39 relative-envelope intervals. The sole violation is 1.72138e-8 in the normalized E/E_before coordinate. All 24 informative exact-2× ratio constraints in the primary analysis pass. This is useful support for the existing peak-envelope coordinates in these conditions; it does not establish exact attack/release arithmetic or justify refitting them.

## Integrity and scope

`audit.py` independently rereads all 18 WAV hashes/shapes/finite values, six actual host manifests/plans, 102 raw/phase/settled metric groups and literal scaling/history equalities. `FINAL-AUDIT.json` records PASS and unchanged frozen dependencies. The source/text manifest excludes WAVs and helper dylibs, which remain local.

No coefficient, output scale, attack, release or model parameter was fitted. No reference binary internals were inspected. Source207, skin214, Git, device and deployment state remain unchanged. The bounded inverse-HP construction proposed to improve the absolute detector instrument is preserved separately under `../inverse-hp-instrument/`; it failed its owned-model preparation gates before any new reference audio.
