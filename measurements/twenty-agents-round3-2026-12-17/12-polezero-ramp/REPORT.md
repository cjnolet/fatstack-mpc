# Pole/zero Color ramp: rejected on both screens

One prospectively frozen candidate ran all 159 shared known selection/regression records. Current H0 reproduced all 159 exact goldens; both complete native output sets were finite. H1 improves RMS in 23 records, worsens RMS in 54, and ties 82. Peak error worsens in 19. Fullraw 1e-6 FS passes stay 53→53, with no lost passes. There are 56 records violating strict RMS/peak nonregression. No candidate revision or tuning followed execution.

The prospective engineering screen also rejects: 19 records increase RMS or peak reference error by more than 1e-6 FS, and zero eligible nonsilent records (baseline RMS>1e-5 FS) improve both RMS and peak by at least 1%. All 82 declared complete-record neutral-Color/silence negative controls remain bitwise exact. 82/159 total H0/H1 native outputs are exact.

## Fixed mechanism and prior scope

Only the Color normalized-coefficient 32-frame ramp changes. At each endpoint extract conjugate pole radius sqrt(a2), angle acos(-a1/(2r)); zero radius sqrt(b2/b0), angle acos(-b1/(2*b0*rz)). Interpolate radii logarithmically and angles linearly; b0 interpolates directly linearly. Reconstruct a1=-2r*cos(theta), a2=r*r, b1=-2*b0*rz*cos(thetaz), b2=b0*rz*rz. Exact t=0/1 returns original endpoint coefficients. Equal coefficient pairs return unchanged. Nonpositive radii, zero b0, nonfinite or real/degenerate roots at either endpoint use the original direct coefficient interpolator. Strict conjugacy checks avoid clamping real roots. No changes to target law, Float control smoother, 32-frame timing, direct-form-I states/audio kernel, HP interpolation, idle replay, limiter, gain, parameters or wrapper.

Both preceding twenty-worker tables were reviewed before freeze. Round1 log-frequency smoothing changes the target trajectory; smoothstep changes timing of direct coefficient interpolation. Round2 SVF changes audio-state realization while retaining the original coefficient ramp. This candidate instead changes the coefficient-coordinate path with the original DF1 state/kernel and time. Older measurements were searched for pole-zero/root-coordinate/log-radius work; the matching v8 quiet-unity report analyzes cancellation residue, without testing root interpolation. No duplicate executed graph was identified.

## Full raw stereo metrics

| Model | Sample-weighted pooled RMS FS | Maximum reference error FS | 1e-6 passes |
|---|---:|---:|---:|
| H0 | 0.0037212730592099934 | 0.20731866359710693 | 53/159 |
| H1 | 0.0037212752697238236 | 0.20731866359710693 | 53/159 |

All samples remain included: startup, silence, automation, idle and tails. No alignment, normalization, gain fitting, output correction, per-setting table, trimming or licensed-reference recapture was used. These reused known records establish selection/regression evidence only. No unseen validation, fullwrapper/MPC parity or realtime CPU conclusion is claimed. The candidate adds root/trig/log work per active ramp sample, so no performance benefit is claimed.

## Exact reproduction and retained evidence

`run.py` constructs the single candidate; `candidate.cpp` and `trial/H1.cpp` agree. `PROTOCOL.json` was written and hashed with the outer script and candidate in `OUTER-FROZEN-BEFORE.json` before native candidate execution. `trial/FROZEN-BEFORE.json` additionally hashes exact sources, runner_store.py, original runner.py, bridge, headers, records and every input/reference/current golden before build/output. Both receipts were rechecked after execution. `trial/H0.cpp`, `H1.cpp`, `H1.patch` retain exact source change. `trial/BUILD.json` contains strict compiler commands and dylib hashes; compile logs remain in both build directories.

Run from workspace with `focus-dynamics-mpc/.venv/bin/python fatstack-twenty-round3-20261217/12-polezero-ramp/run.py` only after selecting a fresh output folder: the existing frozen trial must never be overwritten. `summarize.py` reproduces this report, `ALL-RECORDS.csv`, and `SCREENS.json` from completed output. `trial/RESULTS.json` indexes all scores and raw native hashes; `trial/RECORDS.json` indexes all sources. All 318 native stereo float32 arrays remain in `trial/audio/H0/000.npy.gz` through `158.npy.gz` and matching H1 paths. Gzip blobs use shared lossless content-addressed hard links. All retained arrays were decompressed, finite-checked and verified against their raw output hashes after execution. No original repo, Git or device mutation occurred.

## Every strict failing record

Positive deltas mean worse reference error; all failures are preserved. Engineering-bound failures are indices 14, 15, 18, 19, 24, 26, 46, 47, 50, 52, 54, 75, 110, 115, 116, 118, 119, 121, 122. Complete per-record results including ties and passes are in `ALL-RECORDS.csv`.

| Index | Record | RMS delta FS | Peak delta FS |
|---:|---|---:|---:|
| 9 | v7/v7ref84/0868 | 1.9745987180422309e-11 | 0 |
| 10 | v7/v7ref84/0869 | 1.9197553139185808e-10 | 0 |
| 13 | v7/v7ref84/0872 | 8.0183364396704381e-09 | 0 |
| 14 | v7/v7ref84/0873 | 1.5563594169749656e-07 | 1.5079975128173828e-05 |
| 15 | v7/v7ref84/0874 | 2.7647713044556778e-07 | 6.198883056640625e-06 |
| 17 | v7/v7ref84/0876 | 1.1085898890004954e-07 | 0 |
| 18 | v7/v7ref84/0877 | 1.4186505349543291e-06 | 0.00027686357498168945 |
| 19 | v7/v7ref84/0878 | -6.6421057251268464e-08 | 8.8214874267578125e-06 |
| 21 | v7/v7ref84/0880 | 4.5099722600455651e-07 | 0 |
| 22 | v7/v7ref84/0881 | 8.8311895204626345e-08 | 0 |
| 23 | v7/v7ref84/0882 | 4.7607900516060883e-07 | 0 |
| 24 | v7/v7ref84/0883 | 1.4182758729338311e-06 | 0.00027686357498168945 |
| 26 | v7/v7ref84/0885 | 1.4189474729250145e-06 | 0.00027686357498168945 |
| 33 | v7/v7ref84/0895 | 1.1596897487448077e-16 | 0 |
| 35 | v7/v7ref84/0897 | 2.9490732772474715e-14 | 0 |
| 38 | v7/v7ref84/0900 | 2.4410007435499148e-12 | 0 |
| 43 | v7/v7ref84/0905 | 4.4064675957557198e-09 | 0 |
| 45 | v7/v7ref84/0907 | 2.0780436240172432e-13 | 0 |
| 46 | v7/v7ref84/0908 | 2.6783894694815326e-08 | 6.4700841903686523e-05 |
| 47 | v7/v7ref84/0909 | 1.3551051825286031e-06 | 0.00016207993030548096 |
| 49 | v7/v7ref84/0911 | 7.4593582632454837e-08 | 0 |
| 50 | v7/v7ref84/0912 | -3.9226255646451769e-09 | 2.9802322387695312e-06 |
| 51 | v7/v7ref84/0913 | 7.1244418159248368e-08 | 0 |
| 52 | v7/v7ref84/0914 | 2.6836158073469077e-08 | 6.4700841903686523e-05 |
| 54 | v7/v7ref84/0916 | 2.6796176127123552e-08 | 6.4700841903686523e-05 |
| 61 | v7/v7ref84/0926 | 2.0439921456782972e-16 | 0 |
| 62 | v7/v7ref84/0927 | 7.7633212358652059e-15 | 0 |
| 63 | v7/v7ref84/0928 | 7.3437783632002152e-14 | 0 |
| 65 | v7/v7ref84/0930 | 7.1633251088644434e-14 | 0 |
| 66 | v7/v7ref84/0931 | 8.4999325286605476e-13 | 0 |
| 69 | v7/v7ref84/0934 | 5.7245874707234634e-17 | 0 |
| 70 | v7/v7ref84/0935 | 2.8739367016836909e-10 | 0 |
| 71 | v7/v7ref84/0936 | 2.6942440450958977e-09 | 0 |
| 74 | v7/v7ref84/0939 | 6.2902855539202269e-09 | 0 |
| 75 | v7/v7ref84/0940 | 1.5314599933373348e-07 | 1.1071562767028809e-05 |
| 77 | v7/v7ref84/0942 | 1.3760051498831055e-09 | 0 |
| 78 | v7/v7ref84/0943 | 1.4446174260301925e-08 | 0 |
| 79 | v7/v7ref84/0944 | 7.1715480394474174e-09 | 0 |
| 80 | v7/v7ref84/0945 | 6.2884285678959929e-09 | 0 |
| 82 | v7/v7ref84/0947 | 4.7375184198251812e-10 | 0 |
| 83 | v7/v7ref84/0948 | 2.0857083143921429e-09 | 0 |
| 110 | factorial16/A/gain_held_0dB | 1.7560533540695363e-07 | 0.00052224844694137573 |
| 111 | factorial16/A/fatness_gain_held | 1.1740465178018168e-07 | 0 |
| 115 | benchmark/44100/F0_C25_G0 | 6.5933166169533544e-09 | 1.0132789611816406e-06 |
| 116 | benchmark/44100/F0_C100_G0 | 8.8422082368763721e-06 | 0.0017220675945281982 |
| 118 | benchmark/44100/F50_C25_G0 | 2.6705158524307853e-08 | 1.1622905731201172e-06 |
| 119 | benchmark/44100/F50_C100_G0 | 3.7573999981702274e-06 | 0.0003204345703125 |
| 121 | benchmark/44100/F100_C25_G0 | 4.4174905787053124e-08 | 1.0311603546142578e-05 |
| 122 | benchmark/44100/F100_C100_G0 | 4.4846847982981367e-06 | 0.00044799596071243286 |
| 125 | benchmark/48000/F0_C100_G0 | 6.2017015679611797e-11 | 0 |
| 128 | benchmark/48000/F50_C100_G0 | 3.3205164988447266e-10 | 0 |
| 131 | benchmark/48000/F100_C100_G0 | 3.5781768310548194e-09 | 0 |
| 134 | benchmark/96000/F0_C100_G0 | 4.9222155691048755e-12 | 0 |
| 137 | benchmark/96000/F50_C100_G0 | 1.2577444979642324e-11 | 0 |
| 139 | benchmark/96000/F100_C25_G0 | 4.4769743468009437e-14 | 0 |
| 140 | benchmark/96000/F100_C100_G0 | 1.4121674976880617e-10 | 0 |
