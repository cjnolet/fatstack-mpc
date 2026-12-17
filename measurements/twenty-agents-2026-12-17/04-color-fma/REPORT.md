# Isolated Double Biquad FMA order — rejected

Tested current main `bebedec73e662b133d753cf9fd158788d7734a311f5c66e1614b392fe77102dd` with exactly one change: initial rounded Double `b1*x1`, followed by Double `std::fma(b0,x,y)`, `std::fma(b2,x2,y)`, `std::fma(-a1,y1,y)`, and `std::fma(-a2,y2,y)` in `Biquad::process`. `processMeasured` (the measured Float HP kernel), coefficient and state precision, coefficients/targets/clocks and the remaining graph are untouched. This is an isolated operation-order backport; it is neither a whole-H2 port nor a Float-state graph.

Read `COMMON.md` and the independent source reference-matching policy before execution. The prior whole-H2 scope is not repeated: this packet isolates only the requested Double chain. Prior Float endpoint/trig/clock hypotheses are unchanged. All work is confined to this folder; no product, Git, device, installation or shared-file writes were performed.

`FROZEN-BEFORE.json` freezes this runner, both sources, exact patch, protocol,141 RECORDS, all inputs/references and114 current main golden arrays before compilation or candidate output. `BUILD.json` records both actual compiler commands and library hashes; both builds succeeded. Explicit FMA is compiled under `-O3 -fno-fast-math -ffp-contract=off -fno-associative-math`. The shared normalized/plain desktop bridge is unchanged. `run.py prepare`, `run.py build`, `run.py run` are the exact execution stages; Python was `/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python`.

## Outcome

All141 complete raw stereo records are finite. Baseline H0 reproduces all114 current-main golden arrays word-exact. The27 extra benchmark records use matched Gain0 controls. All are known selection data, not unseen validation. No gain fitting, alignment, normalization or primary trimming was used.

The chain changes 97/141 complete output arrays; 58 RMS values improve, 36 regress, and47 are unchanged at reported RMS precision. No complete-record peak changes or 1e-6 pass losses occur. Pass counts remain 49/141 for both sources. Maximum candidate/baseline sample difference is 5.9604644775390625e-08 FS. No nonzero Color benchmark improves both raw RMS and peak by1%; qualifying records: []. This is weak numerical movement, not evidence of audible similarity. Reject under the frozen strict nonregression gate.

## Complete raw aggregate metrics

Every row includes complete recordings, including silence. Stereo-combined RMS is over both channels and every frame; peak is over both channels. Full per-record RMS/max/pass and baseline-difference metrics are in `RESULTS.json`; channel-specific RMS/max/pass are in `STEREO-METRICS.json`.

| Cohort | Hz | N | H0 mean RMS FS | H1 mean RMS FS | H0/H1 worst peak FS | H0/H1 pass |
|---|---:|---:|---:|---:|---:|---:|
| benchmark27 | 44100 | 9 | 3.1101234507204907e-05 | 3.1101234512943094e-05 | 0.013075888156890869/0.013075888156890869 | 1/1 |
| benchmark27 | 48000 | 9 | 3.0309005610804343e-05 | 3.0309005615008964e-05 | 0.0013527274131774902/0.0013527274131774902 | 1/1 |
| benchmark27 | 96000 | 9 | 0.0026038765321925294 | 0.0026038765321901112 | 0.077133245766162872/0.077133245766162872 | 1/1 |
| main114 | 44100 | 46 | 0.00062591822494754566 | 0.00062591822493800913 | 0.04855123907327652/0.04855123907327652 | 20/20 |
| main114 | 48000 | 34 | 0.00056853965802613842 | 0.00056853965802475563 | 0.047559171915054321/0.047559171915054321 | 13/13 |
| main114 | 96000 | 34 | 0.003049008861334932 | 0.0030490088613390736 | 0.20731866359710693/0.20731866359710693 | 13/13 |

## Every regression

All36 regressions are RMS-only, including neutral Color controls. No correction was attempted after seeing results.

| Index | Frozen RECORDS ID | H0 RMS FS | H1 RMS FS | H1 minus H0 RMS FS |
|---:|---|---:|---:|---:|
| 13 | v7/v7ref84/0872 | 3.9892613818350339e-05 | 3.9892613853842462e-05 | 3.5492123834097306e-14 |
| 21 | v7/v7ref84/0880 | 0.00017935374279854567 | 0.00017935374279854708 | 1.4094628242311558e-18 |
| 22 | v7/v7ref84/0881 | 0.0041207054407919564 | 0.0041207054407920241 | 6.7654215563095477e-17 |
| 23 | v7/v7ref84/0882 | 0.0026906028511135245 | 0.0026906028511135363 | 1.1709383462843448e-17 |
| 25 | v7/v7ref84/0884 | 0.0039933638828469871 | 0.0039933638828470825 | 9.540979117872439e-17 |
| 27 | v7/v7ref84/0886 | 0.0039592217612712029 | 0.00395922176127132 | 1.1709383462843448e-16 |
| 31 | v7/v7ref84/0893 | 1.356394154325349e-08 | 1.3563950388658848e-08 | 8.8454053577983479e-15 |
| 33 | v7/v7ref84/0895 | 5.4728258064900716e-05 | 5.4728258065177357e-05 | 2.7664096057325449e-16 |
| 35 | v7/v7ref84/0897 | 0.0019696629235128453 | 0.0019696629235129086 | 6.3317406873153459e-17 |
| 38 | v7/v7ref84/0900 | 0.0014582796329225397 | 0.0014582796329225443 | 4.5536491244391186e-18 |
| 39 | v7/v7ref84/0901 | 0.0022464643147282492 | 0.0022464643147305867 | 2.3375398838787476e-15 |
| 51 | v7/v7ref84/0913 | 0.0048527405435495078 | 0.0048527405435495096 | 1.7347234759768071e-18 |
| 62 | v7/v7ref84/0927 | 0.0024858202429909738 | 0.0024858202430015301 | 1.0556226032187865e-14 |
| 65 | v7/v7ref84/0930 | 8.0153889539229335e-05 | 8.0153889605635715e-05 | 6.6406380177727597e-14 |
| 67 | v7/v7ref84/0932 | 0.001997427422470748 | 0.0019974274226250165 | 1.5426852503774846e-13 |
| 73 | v7/v7ref84/0938 | 1.2622265317884274e-05 | 1.2622265317884589e-05 | 3.1509625637859973e-19 |
| 77 | v7/v7ref84/0942 | 0.00059726989749850595 | 0.00059726989750968332 | 1.1177365456804811e-14 |
| 79 | v7/v7ref84/0944 | 0.023486724196957111 | 0.023486724196969209 | 1.2097961521462253e-14 |
| 83 | v7/v7ref84/0948 | 0.021016532355301279 | 0.02101653235531763 | 1.6351503484557384e-14 |
| 92 | known930/main-r48000-immediate/grid_F0_C0_G3/probe.wav | 1.7039581424985544e-05 | 1.7039581424990348e-05 | 4.8043708768263915e-18 |
| 95 | known930/main-r48000-delayed/grid_F0_C0_G3/probe.wav | 1.1408580190318062e-05 | 1.1408580190321279e-05 | 3.2170311336718327e-18 |
| 97 | known930/main-r96000-immediate/grid_F0_C0_G2/probe.wav | 1.0797631519571891e-08 | 1.0797755265790594e-08 | 1.2374621870321885e-13 |
| 100 | known930/main-r96000-delayed/grid_F0_C0_G2/probe.wav | 7.229382106524306e-09 | 7.2294649588329455e-09 | 8.285230863952336e-14 |
| 115 | benchmark/44100/F0_C25_G0 | 4.7744153061348957e-05 | 4.7744153061357279e-05 | 8.3212516738262465e-18 |
| 117 | benchmark/44100/F50_C0_G0 | 1.2701792642096723e-06 | 1.2701792941874763e-06 | 2.9977804033958486e-14 |
| 118 | benchmark/44100/F50_C25_G0 | 7.7037653700691791e-05 | 7.7037653700880564e-05 | 1.8877315075688239e-16 |
| 121 | benchmark/44100/F100_C25_G0 | 0.00014523187040241212 | 0.00014523187042389735 | 2.1485227876330559e-14 |
| 124 | benchmark/48000/F0_C25_G0 | 8.7704934765097073e-05 | 8.7704934765518082e-05 | 4.2100925610327744e-16 |
| 126 | benchmark/48000/F50_C0_G0 | 1.2207487470432822e-06 | 1.2207487493435167e-06 | 2.3002344352993e-15 |
| 127 | benchmark/48000/F50_C25_G0 | 7.5226200628263556e-05 | 7.5226200639173503e-05 | 1.0909946990961261e-14 |
| 129 | benchmark/48000/F100_C0_G0 | 6.9022898378911217e-07 | 6.9022898385280238e-07 | 6.3690207249063758e-17 |
| 130 | benchmark/48000/F100_C25_G0 | 0.00010021233596742952 | 0.0001002123359925976 | 2.5168086473410789e-14 |
| 132 | benchmark/96000/F0_C0_G0 | 1.0797631519571891e-08 | 1.0797755265790594e-08 | 1.2374621870321885e-13 |
| 133 | benchmark/96000/F0_C25_G0 | 0.0052191999622486175 | 0.0052191999622871917 | 3.8574178573558271e-14 |
| 138 | benchmark/96000/F100_C0_G0 | 6.4929515566960302e-07 | 6.4929515647196927e-07 | 8.0236625296762091e-16 |
| 139 | benchmark/96000/F100_C25_G0 | 0.010267992589065729 | 0.010267992589077958 | 1.222980050563649e-14 |

## Evidence map and limitations

- `H0.cpp`, `H1.cpp`, `H1.patch`: exact baseline, candidate and patch.
- `PROTOCOL.json`, `FROZEN-BEFORE.json`: pre-output protocol and all frozen hashes.
- `BUILD.json`, `build/H0/compile.log`, `build/H1/compile.log`: actual native build commands/results.
- `RECORDS.json`: complete immutable source/control/input/reference/golden mapping.
- `RESULTS.json`, `STEREO-METRICS.json`, `SUMMARY.json`: all complete raw metrics, regressions, passes and cache containment.
- `AUDIO-INDEX.json`: all282 native float32 arrays, `audio/H0/000.npy` through `140.npy` and corresponding H1, mapped by zero-based RECORDS index. These are complete untrimmed stereo outputs.
- `FINAL-MANIFEST.json`: all final artifact hashes.

No actual VST3, compiled product wrapper, CPU/deadline, fresh black-box audio or unseen validation was performed. The numerical result is conditional on the frozen source/bridge/compiler. Rejection is sufficient to stop this candidate; no production recommendation follows.
