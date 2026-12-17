# Residual Color reevaluation: no promotion

One fixed candidate compiled and rendered all159 current known selection records. All159 H0 goldens reproduced exactly; H0/H1 complete outputs were finite. H1 improves raw RMS on46 records, regresses57, ties56; peak regressions0. Both pass53/159 at fullraw peak ≤1e-6FS. Historical strict decision remains `REJECT_OR_NO_BENEFIT`.

Shared prospective proxy: `NO_PROXY_PROMOTION`. Equal-record active loss changes from 0.019076661286351399 to 0.019076661280059606dB (141 active records). There is no material improvement, strong spectral improvement, or >.25dB p95 guard failure. Tiny numerical movement offers no demonstrated perceptual benefit. No listening or inaudibility claim is made.

| Model | Fullraw sample-weighted RMS FS | Fullraw max FS |
|---|---:|---:|
| H0 | 0.0037212730592099934 | 0.20731866359710693 |
| H1 | 0.0037212730592092722 | 0.20731866359710693 |

## Exact mechanism and historical context

Deliberate reevaluation of round1/07 residual Color, previously rejected with50 RMS regressions/141. All three prior experiment tables and that report were reviewed; previous failures remain. Color alone now computes binary64 residual `(b0-1)*x+(b1-a1)*dry1+(b2-a2)*dry2-a1*r1-a2*r2` and returns `x+residual`. Dry and residual histories are separate binary64 fields, zeroed at reset. No coefficient, interpolation, gain/comp short-wake helper, other stage, UI, ID, range, preset, 1x or32-frame schedule is changed. No unity branch, correction table, fitting or retuning.

Substituting `y=x+r` shows the specified recurrence is algebraically equivalent to direct DF1 even with time-varying coefficients when both histories are retained. Finite arithmetic and its state rounding differ. A claim that this particular general residual recurrence inherently changes the exact time-varying transfer would be incorrect.

## Evidence and limits

`run.py` is the sole candidate constructor. `OUTER-FROZEN-BEFORE.json` pins its source, shared source, proxy and protocol before outputs; `trial/FROZEN-BEFORE.json` pins exact H0/H1 source/patch, protocol, records, input/reference/golden/build dependencies before compilation. Strict native compiler commands and library hashes are in `trial/BUILD.json`; both compile logs remain. Frozen files were verified by the runner after rendering. Shared proxy SHA256: `9a7abb2144d5f3ab79516e82026ac1a8b62b1cf48e4254970e6340240b6f5c08`.

`trial/RESULTS.json` retains every raw metric, hash and strict failure; `trial/PERCEPTUAL.json` retains all shared feature means/p95/max/count, inactive-energy and residual/reference descriptors, every proxy loss and guard result. `ALL-RECORDS.csv` combines all metrics and signed deltas; `DETAIL-SUMMARY.json` records pooled and worst changes. All318 complete raw stereo arrays are retained as compressed `trial/audio/H0|H1/000.npy.gz` through `158.npy.gz`, hardlinked to content-addressed blobs. `trial/RECORDS.json` maps indices to exact sources. No alignment, normalization, trimming or perrecord gain fit enters scores.

No candidate promotion, fresh validation, wrapper/MPC/device/CPU validation or ABX was performed because the selection proxy supplies no material benefit. This objective screen is heuristic and cannot certify inaudibility.

## Every raw strict regression

All57 failures are RMS-only; peak and1e-6 pass counts do not regress. Full proxy regressions of every size are retained in the CSV/JSON.

| Index | Record | H0 RMS FS | H1 RMS FS | Delta FS |
|---:|---|---:|---:|---:|
| 9 | v7/v7ref84/0868 | 0.00031427481228507326 | 0.00031427481228515501 | 8.1748843805407034e-17 |
| 13 | v7/v7ref84/0872 | 3.9892613818350339e-05 | 3.9892613853842462e-05 | 3.5492123834097306e-14 |
| 23 | v7/v7ref84/0882 | 0.0026899178615132678 | 0.0026899178615137809 | 5.130444680201407e-16 |
| 25 | v7/v7ref84/0884 | 0.0039925612043238542 | 0.0039925612043238724 | 1.8214596497756474e-17 |
| 27 | v7/v7ref84/0886 | 0.0039584121594862529 | 0.0039584121594862694 | 1.6479873021779667e-17 |
| 33 | v7/v7ref84/0895 | 5.4728258064900716e-05 | 5.4728258065024681e-05 | 1.2396496589656136e-16 |
| 38 | v7/v7ref84/0900 | 0.0014582796329225397 | 0.0014582796329225447 | 4.9873299934333204e-18 |
| 51 | v7/v7ref84/0913 | 0.0048519047024132367 | 0.0048519047024132385 | 1.7347234759768071e-18 |
| 57 | v7/v7ref84/0922 | 3.6721562783125903e-09 | 3.6721566675179975e-09 | 3.8920540728461603e-16 |
| 58 | v7/v7ref84/0923 | 3.4676827169734792e-09 | 3.467756596605775e-09 | 7.38796322957773e-14 |
| 59 | v7/v7ref84/0924 | 1.3555322432949502e-08 | 1.3555342080888673e-08 | 1.9647939170967283e-14 |
| 61 | v7/v7ref84/0926 | 0.00014720303411533921 | 0.00014720303412522681 | 9.8875985524160548e-15 |
| 62 | v7/v7ref84/0927 | 0.0024858202429909738 | 0.0024858202430045077 | 1.3533878878702055e-14 |
| 63 | v7/v7ref84/0928 | 0.0081601215143211944 | 0.0081601215143213071 | 1.1275702593849246e-16 |
| 65 | v7/v7ref84/0930 | 8.0153889539229335e-05 | 8.0153889726080249e-05 | 1.8685091451517422e-13 |
| 67 | v7/v7ref84/0932 | 0.001997427422470748 | 0.0019974274225437283 | 7.2980250315213269e-14 |
| 77 | v7/v7ref84/0942 | 0.00059726989749850595 | 0.00059726989749916775 | 6.6179700608515191e-16 |
| 81 | v7/v7ref84/0946 | 0.019966882049643236 | 0.019966882049661985 | 1.8748891328357331e-14 |
| 83 | v7/v7ref84/0948 | 0.021016530237351873 | 0.021016530237371267 | 1.9394208461420703e-14 |
| 84 | known930/main-r44100-immediate/grid_F0_C0_G1/probe.wav | 1.5442031087414661e-09 | 1.5442031160281828e-09 | 7.2867167340408761e-18 |
| 87 | known930/main-r44100-delayed/grid_F0_C0_G1/probe.wav | 1.0250624114820578e-09 | 1.0250624164010852e-09 | 4.9190274155081324e-18 |
| 90 | known930/main-r48000-immediate/grid_F0_C0_G1/probe.wav | 1.5414725124364879e-09 | 1.5414725141775093e-09 | 1.7410214223656327e-18 |
| 91 | known930/main-r48000-immediate/grid_F0_C0_G2/probe.wav | 1.0854804356225088e-08 | 1.0854804359227302e-08 | 3.0022139829530365e-18 |
| 92 | known930/main-r48000-immediate/grid_F0_C0_G3/probe.wav | 1.7039581424985544e-05 | 1.7039581424987041e-05 | 1.497554250745603e-18 |
| 93 | known930/main-r48000-delayed/grid_F0_C0_G1/probe.wav | 1.0320681191015274e-09 | 1.0320681202672009e-09 | 1.1656734657625367e-18 |
| 94 | known930/main-r48000-delayed/grid_F0_C0_G2/probe.wav | 7.2676612681655113e-09 | 7.2676612701755974e-09 | 2.0100861116314221e-18 |
| 95 | known930/main-r48000-delayed/grid_F0_C0_G3/probe.wav | 1.1408580190318062e-05 | 1.1408580190319067e-05 | 1.0045810754436002e-18 |
| 97 | known930/main-r96000-immediate/grid_F0_C0_G2/probe.wav | 1.0797631519571891e-08 | 1.0797656226779072e-08 | 2.4707207181265627e-14 |
| 100 | known930/main-r96000-delayed/grid_F0_C0_G2/probe.wav | 7.229382106524306e-09 | 7.2293986488411268e-09 | 1.6542316820874027e-14 |
| 102 | prefix48/p0/A/all_neutral/probe.wav | 1.0822766527687501e-08 | 1.082276652776529e-08 | 7.7789719165711829e-20 |
| 103 | prefix48/p256/A/all_neutral/probe.wav | 1.081793699022603e-08 | 1.0817936990303783e-08 | 7.7753323218759495e-20 |
| 104 | prefix48/p8192/A/all_neutral/probe.wav | 1.0671355514954273e-08 | 1.0671355515030973e-08 | 7.6699495118366938e-20 |
| 105 | prefix48/p32768/A/all_neutral/probe.wav | 1.025261312339642e-08 | 1.0252613123470108e-08 | 7.3688557688673917e-20 |
| 106 | prefix48/p44032/A/all_neutral/probe.wav | 1.0076483197559019e-08 | 1.0076483197631442e-08 | 7.2422971351467785e-20 |
| 107 | prefix48/p44288/A/all_neutral/probe.wav | 1.0072585067462507e-08 | 1.0072585067534903e-08 | 7.2396501571866088e-20 |
| 108 | prefix48/p65536/A/all_neutral/probe.wav | 9.764010074453017e-09 | 9.764010074523195e-09 | 7.0178003168998868e-20 |
| 109 | prefix48/p353024/A/all_neutral/probe.wav | 7.2449420063918498e-09 | 7.2449420064439225e-09 | 5.2072673921438198e-20 |
| 113 | factorial16/A/all_controls_held | 7.2449420063918498e-09 | 7.2449420064439225e-09 | 5.2072673921438198e-20 |
| 115 | benchmark/44100/F0_C25_G0 | 4.7744153061348957e-05 | 4.7744153061357245e-05 | 8.2873703559360745e-18 |
| 117 | benchmark/44100/F50_C0_G0 | 1.2701792642096723e-06 | 1.2701792941863157e-06 | 2.9976643387062511e-14 |
| 118 | benchmark/44100/F50_C25_G0 | 7.7037653700691791e-05 | 7.7037653700880564e-05 | 1.8877315075688239e-16 |
| 121 | benchmark/44100/F100_C25_G0 | 0.00014523187040241212 | 0.00014523187042544229 | 2.3030161762013779e-14 |
| 123 | benchmark/48000/F0_C0_G0 | 1.0854804356225088e-08 | 1.0854804359227302e-08 | 3.0022139829530365e-18 |
| 126 | benchmark/48000/F50_C0_G0 | 1.2207487470432822e-06 | 1.2207487493296954e-06 | 2.2864131869407148e-15 |
| 127 | benchmark/48000/F50_C25_G0 | 7.5226200628263556e-05 | 7.5226200639171782e-05 | 1.090822582001244e-14 |
| 129 | benchmark/48000/F100_C0_G0 | 6.9022898378911217e-07 | 6.9022899442011289e-07 | 1.0631000724342936e-14 |
| 132 | benchmark/96000/F0_C0_G0 | 1.0797631519571891e-08 | 1.0797656226779072e-08 | 2.4707207181265627e-14 |
| 133 | benchmark/96000/F0_C25_G0 | 0.0052191999622486175 | 0.0052191999622852349 | 3.6617410492656433e-14 |
| 135 | benchmark/96000/F50_C0_G0 | 1.2316034924516489e-06 | 1.2316037268738942e-06 | 2.3442224529073214e-13 |
| 139 | benchmark/96000/F100_C25_G0 | 0.010267992589065729 | 0.010267992589076827 | 1.1098760799299612e-14 |
| 141 | r44100/p256/F50_before1/expired_wake | 1.5765830576145668e-06 | 1.576583057614567e-06 | 2.1175823681357508e-22 |
| 146 | r44100/p8192/F100_before65/continuous | 2.2395797647438592e-06 | 2.2395797680222693e-06 | 3.2784101056451947e-15 |
| 153 | r96000/p256/F50_before1/expired_wake | 3.525680804865288e-07 | 3.5256808101463362e-07 | 5.2810481970144056e-16 |
| 154 | r96000/p256/F100_before65/expired_wake | 2.7650023312887915e-06 | 2.7650023711968293e-06 | 3.990803777801635e-14 |
| 155 | r96000/p8192/F50_before1/expired_wake | 1.1770756307741147e-06 | 1.1770756308298634e-06 | 5.5748743972962658e-17 |
| 156 | r96000/p8192/F50_before1/continuous | 1.338009810322995e-08 | 1.338033798362775e-08 | 2.3988039780012549e-13 |
| 157 | r96000/p8192/F100_before65/expired_wake | 2.5926001644836411e-06 | 2.5926001675602846e-06 | 3.0766434694774313e-15 |
