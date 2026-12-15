# V5 HP/C0 coefficient and arithmetic identification

No production change is supported by this bounded experiment. The frozen 0.2.4
baseline remains preferable across the declared probes. No new validation model
was frozen and no new heldout reference was rendered after this selection.

## Frozen scope and provenance

- Canonical baseline source SHA-256:
  `8de1be7ed587027b1a3bdaaaf58b375cc8b8641b9a28ba2f8c24ce0529b8c056`.
- Baseline VST3 executable SHA-256:
  `9814c32e8eb61ca2e69b7257578425f0dc9f1a96b8a31be5520932fa6b43e4a6`.
- Public reference audio API only: F0, C0, Gain0 at 48 and 96 kHz, 128-frame
  host blocks, one warmup cycle and one recorded cycle of 65,536 stereo frames.
- Seven probes/rate: three power-of-two-related seeded noise levels, two
  arbitrary noise levels, signed Nyquist steps and signed unequal stereo
  impulses. The periodic frequency screen uses 8–500 Hz anchors and geometric
  anchors through 20 kHz. Raw-waveform scoring uses every recorded sample.
- `MODEL-SPACE.json`, `GRID-PUBLIC-MATH.json` and
  `state-grid/DECLARATION.json` record the bounded hypotheses and selection
  procedures before their respective evaluations. No continuous fitting.
- `public-fastapprox/` preserves the public BSD source/license used for the
  supplemental coefficient hypotheses. Its fast-math build applies only to
  coefficient-generation research; no production source was compiled that way.

## Binary-homogeneous reference arithmetic

Warmed F0/C0 reference noise outputs scale **bitwise exactly** by 32 and by 256
at both rates when the input uses the same exact power-of-two scaling. The
maximum residual is zero over all 131,072 stereo samples for each comparison.

With the arbitrary ratio `.027/.0037`, the maximum residual is
`7.890366219183431e-6` at 48 kHz and `2.1052902337869057e-5` at 96 kHz. The
input-rounding discrepancy is about `2.2e-9`. This is consistent with floating
arithmetic/state quantization in this low-level regime. It does not identify a
particular coefficient formula or filter implementation and does not establish
linearity at other levels or settings. See `amplitude-superposition.json`.

## Bounded grid results

The coefficient screen considered 1,120 formula sets/rate: nominal 20/30 Hz,
common Q of 2/3 or 1/sqrt(2), float and double design/normalization variants,
optional C0 EQ, public sine/cosine pairs and tan-prewarp formulations. Strict
Jury inequalities rejected unstable coefficients. The top eight distinct stable
coefficient sets/rate were carried to native waveform evaluation.

Native evaluation covered both HP cascade orders; optional C0 stage positions;
all fixed makeup-gain positions; float DFI, FMA DFI, double accumulation with
float states, FMA transposed DFII, FMA canonical DFII, symmetric HP input
differences, double DFI, and grouped feedforward/feedback FMA. There were 1,104
distinct configurations at 48 kHz and 1,248 at 96 kHz. The predeclared union of
the best 16 RMS and best 16 maximum noise-screen results selected 31 and 32
configurations respectively for all seven probes.

| Rate | Model | Aggregate raw RMS | Raw maximum |
|---|---|---:|---:|
| 48 kHz | frozen baseline | 0.0000247533903337 | 0.000175490975380 |
| 48 kHz | smallest-RMS candidate, ID 11 | 0.0000235756170407 | 0.000253617763519 |
| 96 kHz | frozen baseline | 0.000161467326593 | 0.00146599113941 |
| 96 kHz | smallest-RMS candidate, ID 1123 | 0.000138985015877 | 0.00124843418598 |

The 48 kHz candidate lowers aggregate RMS by 4.76% but worsens the maximum by
44.5%, so it fails the declared gate. The 96 kHz candidate lowers the aggregate
RMS and maximum, but both candidates worsen every probe except Nyquist steps.
For example, high-noise RMS worsens from `7.82182220581e-6` to
`1.30956790806e-5` at 48 kHz and from `2.30969594625e-5` to
`3.28633466907e-5` at 96 kHz. No configuration passes all-probe RMS/maximum
acceptance, and no model passes the required aggregate gate at both rates.
These are rejected exploratory arithmetic hypotheses, not improvements to ship.

## Reproduction and implementation notes

Run with the project Python environment:

```
../mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python tools/research_hp_arithmetic_v5.py <command>
```

Commands are `generate`, `render-reference`, `render-baseline`, `superposition`,
`rank`, `rank-public`, and `state-grid`. Creation commands intentionally refuse
to overwrite frozen result directories. Existing completed renders are only
validated and rehashed; they are not silently replaced.

The initial native-kernel compilation failed before simulation because this
Mac's compiler did not discover the libc++ header path. The failed declaration
and recovery are retained in `state-grid-compile-failed/`; the successful build
adds the same SDK libc++ include path already used by `build-mac`. No model or
selection change accompanied this build-environment recovery.

Only the owned research script and this HP evidence tree were changed by the
v5 HP task. No canonical DSP, wrapper, skin, device, deployment or Git operation
was performed by this task.
