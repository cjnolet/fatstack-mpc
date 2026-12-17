# Color double audio-residual realization: rejected

One candidate was frozen, privately compiled, and tested against all 141 shared records. The current-main H0 reproduced all 114 cached goldens bit for bit. Both outputs remained finite. The candidate fails the strict gate: 50 fullraw RMS regressions, 39 improvements, 52 ties; zero peak regressions. Both models pass 49/141 records at max error ≤1e-6 FS. These are selection data, not unseen validation.

## Fullraw pooled measurements

All complete stereo recordings are retained, with no alignment, gain fitting, trimming or normalization. Pooled RMS weights each scalar sample equally; maximum spans every sample.

| Model | Fullraw sample-weighted RMS FS | Fullraw maximum FS | Pass count |
|---|---:|---:|---:|
| H0 | 0.0037535293315466033 | 0.20731866359710693 | 49/141 |
| H1 | 0.0037535293315458761 | 0.20731866359710693 | 49/141 |

## Exact change and prior distinction

Only Color uses `processColorResidual`. The existing Biquad x histories still retain x1/x2; y1/y2 retain z1/z2 for Color alone. The general binary64 recurrence is `z=(b0-1)*x+(b1-a1)*x1+(b2-a2)*x2-a1*z1-a2*z2`, followed by `y=x+z`. Existing reset clears every history. No constants were fitted. No exact-unity test or bypass was added: when coefficients are exactly unity and residual histories zero, the recurrence yields zero residual structurally. An extant nonzero residual continues its denominator decay. The target arithmetic and 32-frame interpolation, HP calculations/state/paths, raw input and controls are unchanged. The strict build disables reassociation, contraction and fast math.

This is an audio-state coordinate change in binary64 at every Color setting. It differs from agent03’s exact-unity branch; Float DFI and TDF2 work changed full-output state/rounding graphs. The reviewed v16 coupled-current proposal instead stores Float coefficient coordinates (a1,a2,K), reconstructs b0/b2 and changes coefficient evolution. This candidate preserves all five coefficient values and their existing interpolation; its z is an audio residual and never a coefficient. Reviewed sources: v16 color-mechanism-review/PROPOSAL.md and REPORT-CORRECTED.md, plus v15 exact-color-tdf2/REPORT.md. Their conditional rejection does not establish this candidate matches the reference.

## Reproduction and preserved evidence

`run.py` constructs precisely one source candidate and calls the read-only shared runner. `trial-complete/FROZEN-BEFORE.json` pins source, exact patch, input/reference/golden hashes, protocol, RECORDS, bridge and build dependencies before build/output. `BUILD.json` records both complete compile commands and resulting library hashes; `build/H0/compile.log` and H1 counterpart preserve compiler output. `H0.cpp`, `H1.cpp`, and `H1.patch` are the exact source pair and change.

`trial-complete/audio/H0/000.npy` through `140.npy` and H1 counterparts contain all native float32 stereo output samples. `RECORDS.json` is the ordered index-to-record/input/reference/golden mapping. `RESULTS.json` stores every raw RMS/max/pass and output hash. `ALL-RECORDS.csv` exposes every record and every metric difference. No shared source, product checkout, Git state or device was modified.

The initial `trial/` freeze was preserved: its compiler was interrupted by an accidental one-second command timeout before compiler completion and before any candidate output. The identical source candidate was refrozen in `trial-complete/`; no output-guided source revision occurred.

## Every strict-gate regression

All failures below are RMS-only; peak scores do not regress. Tiny numerical changes still fail the exact nonregression rule.

| Index | Record | H0 fullraw RMS FS | H1 fullraw RMS FS | Delta FS |
|---:|---|---:|---:|---:|
| 9 | v7/v7ref84/0868 | 0.00031427481228507326 | 0.00031427481228515501 | 8.1748843805407034e-17 |
| 13 | v7/v7ref84/0872 | 3.9892613818350339e-05 | 3.9892613853842462e-05 | 3.5492123834097306e-14 |
| 23 | v7/v7ref84/0882 | 0.0026906028511135245 | 0.0026906028511140376 | 5.130444680201407e-16 |
| 25 | v7/v7ref84/0884 | 0.0039933638828469871 | 0.0039933638828470053 | 1.8214596497756474e-17 |
| 27 | v7/v7ref84/0886 | 0.0039592217612712029 | 0.0039592217612712194 | 1.6479873021779667e-17 |
| 33 | v7/v7ref84/0895 | 5.4728258064900716e-05 | 5.4728258065024681e-05 | 1.2396496589656136e-16 |
| 38 | v7/v7ref84/0900 | 0.0014582796329225397 | 0.0014582796329225447 | 4.9873299934333204e-18 |
| 51 | v7/v7ref84/0913 | 0.0048527405435495078 | 0.0048527405435495096 | 1.7347234759768071e-18 |
| 57 | v7/v7ref84/0922 | 3.6721562783125903e-09 | 3.6721566675179975e-09 | 3.8920540728461603e-16 |
| 58 | v7/v7ref84/0923 | 3.4676827169734792e-09 | 3.467756596605775e-09 | 7.38796322957773e-14 |
| 59 | v7/v7ref84/0924 | 1.3555322432949502e-08 | 1.3555342080888673e-08 | 1.9647939170967283e-14 |
| 61 | v7/v7ref84/0926 | 0.00014720303411533921 | 0.00014720303412522681 | 9.8875985524160548e-15 |
| 62 | v7/v7ref84/0927 | 0.0024858202429909738 | 0.0024858202430045077 | 1.3533878878702055e-14 |
| 63 | v7/v7ref84/0928 | 0.0081601215143211944 | 0.0081601215143213071 | 1.1275702593849246e-16 |
| 65 | v7/v7ref84/0930 | 8.0153889539229335e-05 | 8.0153889726080249e-05 | 1.8685091451517422e-13 |
| 67 | v7/v7ref84/0932 | 0.001997427422470748 | 0.0019974274225437283 | 7.2980250315213269e-14 |
| 77 | v7/v7ref84/0942 | 0.00059726989749850595 | 0.00059726989749916775 | 6.6179700608515191e-16 |
| 81 | v7/v7ref84/0946 | 0.019966884278932083 | 0.019966884278950828 | 1.8745421881405377e-14 |
| 83 | v7/v7ref84/0948 | 0.021016532355301279 | 0.02101653235532067 | 1.939073901446875e-14 |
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

The changes do not demonstrate an audible similarity improvement. Rejected; no promotion or secondary candidate.
