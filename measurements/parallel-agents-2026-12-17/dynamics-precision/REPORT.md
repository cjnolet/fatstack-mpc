# Continuous compressor-ratio precision experiment

The general candidate is **not suitable for promotion**. It makes a small, repeatable numerical improvement on two existing isolated C0 dynamics cohorts, but the broader diagnostic retains 18 RMS regressions and one peak-error regression of 1.19209290e-6 FS. Worst errors and 1e-6 pass counts are unchanged. No production source, package, plugin installation or repository evidence was modified.

## Tested idea

The accepted H2 source (`677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6`) first rounds its double detector ratio to Float32 before calling the public fastapprox power function. Earlier V11 research found two observations with the same rounded ratio but different compatible reference reduction words. A helper consuming only that rounded word cannot satisfy both observations under that conditional graph.

H1 instead evaluates the unchanged public power helper at the two neighboring Float32 ratios and linearly interpolates using the original double ratio. The model introduces no fitted constants, setting/history lookup, output correction, input alignment, level normalization or changed detector/threshold/control state. Existing audio Float32 boundaries remain. This is a general precision hypothesis, not identification of the reference implementation. The extra helper evaluation and `nextafter` calls would also need a CPU assessment before any promotion.

The hypothesis, source, controls, file hashes and targeted screen were frozen in `FROZEN-BEFORE.json` before native audio. `H1.patch` is the complete source difference. The tested source and compile flags are retained under `H0/` and `H1/`.

## Complete raw stereo results

| Existing cohort | Rate | Audio recordings | Mean RMS H0 → H1, FS | Relative RMS reduction | Worst peak H0 = H1, FS | Passes H0 = H1 |
| --- | ---: | ---: | --- | ---: | ---: | ---: |
| V11 independent-mantissa C0 witnesses | 96 kHz | 9 | 4.35510831e-8 → 4.23619760e-8 | 2.73037% | 3.02493572e-6 | 3 |
| V8 C0 dynamics | 96 kHz | 14 | 2.27074300e-7 → 2.24392618e-7 | 1.18097% | 1.77621841e-5 | 8 |
| V7 broad | 44.1 kHz | 22 | .00126242083 → .00126241986 | .0000774602% | .0485512540 | 1 |
| V7 broad | 48 kHz | 22 | .000877357376 → .000877356300 | .000122706% | .0475591719 | 3 |
| V7 broad | 96 kHz | 22 | .00471080577 → .00471080560 | .00000352684% | .207318664 | 3 |

The full experiment has 107 records: 89 audio and 18 silence controls. Both models remain finite. All nine fresh native H0 V11 renders reproduce the historical baseline words exactly, covering 1,728,306 channel words. Those goldens are prior native current209 captures; this check is not a fresh actual-VST build or fresh independent reference validation.

The 23 targeted records have 12 strict RMS improvements, no RMS/peak regressions and 11 unchanged outputs. The broad audio diagnostic has 26 strict RMS improvements, 18 regressions and 22 ties. Its one peak regression is `broad/v7ref84/0912`: .0275492668 → .0275504589 FS. The largest per-record RMS regression is 6.85467246e-10 FS. The largest actual H1-minus-H0 sample difference is 9.23871994e-6 FS. All individual results, quiet-left witness diagnostics and output hashes remain in `RESULTS.json`; complete H0/H1 Float32 outputs remain in `native/`.

The frozen targeted necessary screen returns `RESEARCH_ONLY`; it requires no targeted regression. That literal result remains in `SUMMARY.json`. The final engineering disposition is **reject general promotion because of the wider regression and negligible effect on the larger matching errors**. The isolated percentages above describe reductions in already very small numerical error; they are not percentages of sonic similarity or evidence of an audible improvement.

## Controls, scope and reproducibility

The old V7 dataset used a -24…24 dB Gain range, while accepted H2 exposes -36…36 dB. The reported broad diagnostic maps every initial/event Gain to `.5 + (old-.5)*2/3` to preserve the intended physical dB targets. Float encoding consequences are retained. All current H0 primary scores are recomputed; old V7 candidate scores are not reused as H2 scores.

An initial diagnostic accidentally reused V7 normalized Gain unchanged. It is preserved in `attempt1-unconverted-v7-gain/` and excluded from the table and engineering interpretation. An initial compile command was also interrupted by a one-second tool timeout before any audio; the subsequent complete run uses an adequate timeout. The matching hypothesis and targeted C0 controls did not change.

Run from this folder:

```sh
'/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python' run.py
```

This rerenders the same frozen existing selection/diagnostic material. It uses owned source and existing public black-box reference WAVs only; no proprietary code or machine-code inspection, fresh reference capture, fitting, listening study, device operation or deployment occurred. It is not an unseen generalization claim. All source/reference/input hashes frozen for the completed run were checked unchanged afterward. A useful next dynamics study would need to distinguish envelope or coordinate evolution with genuinely new witnesses; this interpolation does not resolve that identification problem.
