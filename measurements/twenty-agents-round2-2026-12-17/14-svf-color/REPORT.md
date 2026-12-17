# Double TPT/SVF Color realization: rejected

One fixed candidate was frozen, compiled, and scored on all 159 shared known selection/regression recordings. All 159 H0 current-main goldens matched exactly and both complete output sets were finite. H1 improves RMS in 30 records and regresses RMS in 106, with 23 ties. Peak regresses in 43 records. Both models pass 53/159 records at 1e-6 FS; no pass was lost. The strict gate rejects this candidate. No second candidate or output-guided revision was made.

## Exact mechanism and equivalence limits

Color alone replaces its double direct-form-I audio histories with two binary64 trapezoidal-integrator states. Existing reset clears both states. On every processed sample, the unmodified instantaneous normalized coefficient ramp supplies `P=1+a1+a2`, `Q=1-a1+a2`, `g=sqrt(P/Q)`, `k=2*(1-a2)/sqrt(P*Q)`, `A1=1/(1+g*(g+k))`, `A2=g*A1`, and `A3=g*A2`. With old integrator states s1,s2, compute `v3=x-s2`, `v1=A1*s1+A2*v3`, `v2=s2+A2*s1+A3*v3`; update `s1=2*v1-s1`, `s2=2*v2-s2`. Return `x+((b0-1)/A2)*v1`.

For fixed coefficients and zero or consistently transformed initial state, the real-arithmetic bandpass v1 transfer has numerator `A2*(1-z^-2)` over denominator `1+a1*z^-1+a2*z^-2`. Therefore the returned bell has numerator `[b0,a1,1+a2-b0]`. It exactly represents the fixed transfer only when original b1=a1 and b2=1+a2-b0. Original b1/a1 share arithmetic and interpolation, but independent b0/b2 rounding and interpolation can break the second identity. The candidate structurally projects that tiny discrepancy rather than fitting a correction. Reconstruction of g,k and all subsequent operations incur binary64 rounding. This is not bit-equivalence, even for fixed coefficients.

During ramps the TPT integrator coordinates persist without a per-sample similarity transformation. A fixed-transfer equivalence theorem does not imply equivalence between time-varying TPT and direct-form-I recurrences; the state/coefficient interaction is precisely the distinct mechanism tested. Color target generation, existing 32-frame interpolation clock, Float controls, stage wake/sleep and current short-initial-idle replay helpers are untouched. Both HP paths and arithmetic are untouched. No fitted parameters, correction curves, output gain, alignment, normalization, trimming, or reference recapture was used.

## Prior work reviewed

The previous20 `07-color-residual/REPORT.md` tested a double direct-form residual difference recurrence retaining x histories, and rejected 50 RMS regressions. This candidate instead stores trapezoidal integrator states and reconstructs a bandpass section from the denominator. The v15 `exact-color-tdf2/REPORT.md` rejected one fixed-coefficient Float TDF2 arithmetic graph through conditional exact identification; that is neither this double SVF graph nor evidence for it. The previous20 experiment table was also reviewed before this candidate was constructed.

## Fullraw measurements

Every complete stereo sample is used. Pooled RMS weights each scalar sample equally; peak spans all outputs.

| Model | Pooled RMS FS | Maximum FS | Pass count |
|---|---:|---:|---:|
| H0 | 0.0037212730592099939 | 0.20731866359710693 | 53/159 |
| H1 | 0.0037327331004254611 | 0.20731866359710693 | 53/159 |

## Reproduction and provenance

Run `/Users/cnolet/Documents/New\ project\ 2/focus-dynamics-mpc/.venv/bin/python fatstack-twenty-round2-20261217/14-svf-color/run.py` from the workspace on a fresh output directory (the runner refuses to overwrite the existing trial). `trial/H0.cpp`, `H1.cpp`, and `H1.patch` are the precise source pair and patch. `PROTOCOL.json`, `RECORDS.json`, `FROZEN-BEFORE.json` freeze exact source, protocol, the shared execution runner, bridge, headers, and all input/reference/currentgolden hashes before native build or candidate output. The small outer candidate-construction `run.py` was not separately hashed in that pre-output receipt; the generated exact source and executed shared runner were. `BUILD.json` records complete strict clang++ commands and dylib hashes. Both compiler logs are retained. No Git or original source was modified.

`trial/RESULTS.json` contains complete raw measurements, output hashes, and per-record decisions; `ALL-RECORDS.csv` includes every metric difference. `trial/audio/H0/000.npy` through `158.npy` and matching H1 paths retain every native float32 stereo output. `summarize.py` generates this report and CSV without candidate changes. These 159 reused known records are selection/regression evidence, not independent unseen validation.

## Every strict-gate failure

Positive deltas are regressions. All cases that regress either metric are retained below and in the complete results.

| Index | Record | RMS delta FS | Peak delta FS |
|---:|---|---:|---:|
| 5 | v7/v7ref84/0864 | 3.0413034992221785e-06 | 8.6009502410888672e-05 |
| 6 | v7/v7ref84/0865 | 2.3811364891842727e-05 | 0.0016153454780578613 |
| 7 | v7/v7ref84/0866 | 5.9874706147416978e-06 | 0.0011323690414428711 |
| 9 | v7/v7ref84/0868 | 3.3023878598607685e-06 | 0 |
| 10 | v7/v7ref84/0869 | 7.6813676682971604e-05 | 0.005215764045715332 |
| 11 | v7/v7ref84/0870 | 0.00010855524480027703 | -9.3780457973480225e-05 |
| 13 | v7/v7ref84/0872 | 5.1457152432831791e-05 | 0.0023503080010414124 |
| 14 | v7/v7ref84/0873 | 0.0003682889335660098 | 0.021438002586364746 |
| 15 | v7/v7ref84/0874 | 0.00034662447127930976 | 0.0077707171440124512 |
| 17 | v7/v7ref84/0876 | 2.4106274968504606e-05 | 0.0015726834535598755 |
| 18 | v7/v7ref84/0877 | 0.00024476752337036903 | 0.027288258075714111 |
| 19 | v7/v7ref84/0878 | 8.4678282865540315e-06 | 0.00014615058898925781 |
| 21 | v7/v7ref84/0880 | 0.00015787251461306121 | 0.010159134864807129 |
| 22 | v7/v7ref84/0881 | 0.00030763569902685691 | 0.0023774560540914536 |
| 23 | v7/v7ref84/0882 | 0.00018160055149724985 | 0.037807807326316833 |
| 24 | v7/v7ref84/0883 | 0.00024476586047553499 | 0.027288258075714111 |
| 25 | v7/v7ref84/0884 | 0.00031346686430615278 | 0.0014673415571451187 |
| 26 | v7/v7ref84/0885 | 0.00024476884074909233 | 0.027288258075714111 |
| 27 | v7/v7ref84/0886 | 0.00029160526738014614 | 0.0065914765000343323 |
| 37 | v7/v7ref84/0899 | 2.8458921959469141e-13 | 0 |
| 39 | v7/v7ref84/0901 | 2.1573766723404809e-05 | -4.9471855163574219e-06 |
| 41 | v7/v7ref84/0903 | 2.4568954048965683e-12 | 0 |
| 42 | v7/v7ref84/0904 | 3.159189688261893e-05 | 0.0038775056600570679 |
| 43 | v7/v7ref84/0905 | 0.00013404965849790005 | 0.0097040235996246338 |
| 45 | v7/v7ref84/0907 | 9.0630874171358582e-10 | 0 |
| 46 | v7/v7ref84/0908 | 3.6361686436017646e-05 | 0.0031354129314422607 |
| 47 | v7/v7ref84/0909 | 0.00024303052803311261 | 0.012559115886688232 |
| 49 | v7/v7ref84/0911 | 8.9467532724164128e-05 | 0.0093405246734619141 |
| 50 | v7/v7ref84/0912 | 0.00037840827840273858 | 0.0089067220687866211 |
| 51 | v7/v7ref84/0913 | 6.3138205614010103e-05 | 0.017836302518844604 |
| 52 | v7/v7ref84/0914 | 3.6368070082890359e-05 | 0.0031354129314422607 |
| 53 | v7/v7ref84/0915 | 0.00053414767970852255 | 0.01295006275177002 |
| 54 | v7/v7ref84/0916 | 3.6363188656721644e-05 | 0.0031354129314422607 |
| 55 | v7/v7ref84/0917 | 0.00023140909396214765 | 0.0055769681930541992 |
| 57 | v7/v7ref84/0922 | 3.8920540728461603e-16 | 0 |
| 58 | v7/v7ref84/0923 | 7.38796322957773e-14 | 0 |
| 59 | v7/v7ref84/0924 | 1.9647939170967283e-14 | 0 |
| 61 | v7/v7ref84/0926 | 9.7339399995205467e-15 | 0 |
| 63 | v7/v7ref84/0928 | 3.9219005071311486e-08 | 0 |
| 65 | v7/v7ref84/0930 | 2.2903955208125604e-13 | 0 |
| 66 | v7/v7ref84/0931 | -6.499736148376286e-06 | 0.00011178851127624512 |
| 67 | v7/v7ref84/0932 | 4.697854343862877e-05 | -7.8350305557250977e-05 |
| 69 | v7/v7ref84/0934 | 7.4243568107604241e-13 | 0 |
| 70 | v7/v7ref84/0935 | 1.4332950681177265e-05 | 0.0028596892952919006 |
| 71 | v7/v7ref84/0936 | 5.5725307281530691e-05 | 0.0073811113834381104 |
| 73 | v7/v7ref84/0938 | 1.7434012703980266e-10 | 0 |
| 74 | v7/v7ref84/0939 | 2.5258695234234028e-05 | 0.0011012554168701172 |
| 75 | v7/v7ref84/0940 | 0.00019400591899805896 | 0.010877504944801331 |
| 77 | v7/v7ref84/0942 | 3.1344714808783877e-05 | -8.8810920715332031e-06 |
| 78 | v7/v7ref84/0943 | 5.4740375347833714e-05 | 0 |
| 79 | v7/v7ref84/0944 | 1.711446600919167e-05 | -5.2750110626220703e-06 |
| 80 | v7/v7ref84/0945 | 2.5256227985882302e-05 | 0.0011012554168701172 |
| 81 | v7/v7ref84/0946 | 2.9779244296684187e-05 | 0 |
| 82 | v7/v7ref84/0947 | 3.7838605873145869e-06 | 0 |
| 83 | v7/v7ref84/0948 | 3.2716999913921102e-05 | 0 |
| 84 | known930/main-r44100-immediate/grid_F0_C0_G1/probe.wav | 7.2867167340408761e-18 | 0 |
| 87 | known930/main-r44100-delayed/grid_F0_C0_G1/probe.wav | 4.9190274155081324e-18 | 0 |
| 90 | known930/main-r48000-immediate/grid_F0_C0_G1/probe.wav | 1.7410214223656327e-18 | 0 |
| 91 | known930/main-r48000-immediate/grid_F0_C0_G2/probe.wav | 3.0022139829530365e-18 | 0 |
| 92 | known930/main-r48000-immediate/grid_F0_C0_G3/probe.wav | 1.497554250745603e-18 | 0 |
| 93 | known930/main-r48000-delayed/grid_F0_C0_G1/probe.wav | 1.1656734657625367e-18 | 0 |
| 94 | known930/main-r48000-delayed/grid_F0_C0_G2/probe.wav | 2.0100861116314221e-18 | 0 |
| 95 | known930/main-r48000-delayed/grid_F0_C0_G3/probe.wav | 1.0045810754436002e-18 | 0 |
| 97 | known930/main-r96000-immediate/grid_F0_C0_G2/probe.wav | 2.4707207181265627e-14 | 0 |
| 100 | known930/main-r96000-delayed/grid_F0_C0_G2/probe.wav | 1.6542316820874027e-14 | 0 |
| 102 | prefix48/p0/A/all_neutral/probe.wav | 7.7789719165711829e-20 | 0 |
| 103 | prefix48/p256/A/all_neutral/probe.wav | 7.7753323218759495e-20 | 0 |
| 104 | prefix48/p8192/A/all_neutral/probe.wav | 7.6699495118366938e-20 | 0 |
| 105 | prefix48/p32768/A/all_neutral/probe.wav | 7.3688557688673917e-20 | 0 |
| 106 | prefix48/p44032/A/all_neutral/probe.wav | 7.2422971351467785e-20 | 0 |
| 107 | prefix48/p44288/A/all_neutral/probe.wav | 7.2396501571866088e-20 | 0 |
| 108 | prefix48/p65536/A/all_neutral/probe.wav | 7.0178003168998868e-20 | 0 |
| 109 | prefix48/p353024/A/all_neutral/probe.wav | 5.2072673921438198e-20 | 0 |
| 110 | factorial16/A/gain_held_0dB | 8.4907365490408289e-06 | 0.0021089538931846619 |
| 111 | factorial16/A/fatness_gain_held | 1.7061398099335687e-06 | -6.1720609664916992e-05 |
| 113 | factorial16/A/all_controls_held | 5.2072673921438198e-20 | 0 |
| 115 | benchmark/44100/F0_C25_G0 | 0.00023725405998854194 | 0.014611244201660156 |
| 116 | benchmark/44100/F0_C100_G0 | 1.9946312909541853e-05 | 0.0032742321491241455 |
| 117 | benchmark/44100/F50_C0_G0 | 2.9976643387062511e-14 | 0 |
| 118 | benchmark/44100/F50_C25_G0 | 0.00046477758167829075 | 0.030023962259292603 |
| 119 | benchmark/44100/F50_C100_G0 | 2.7968112148906441e-05 | 0.0046264529228210449 |
| 121 | benchmark/44100/F100_C25_G0 | 0.00023200963073478125 | 0.019590973854064941 |
| 122 | benchmark/44100/F100_C100_G0 | 3.9774786810417819e-05 | 0.0065977349877357483 |
| 123 | benchmark/48000/F0_C0_G0 | 3.0022139829530365e-18 | 0 |
| 124 | benchmark/48000/F0_C25_G0 | 1.2316299873824403e-09 | 0 |
| 125 | benchmark/48000/F0_C100_G0 | 2.2881938771354517e-08 | 2.1452317014336586e-05 |
| 126 | benchmark/48000/F50_C0_G0 | 2.2864131869407148e-15 | 0 |
| 127 | benchmark/48000/F50_C25_G0 | 1.6202088932645853e-08 | 0 |
| 128 | benchmark/48000/F50_C100_G0 | 2.5958846056879372e-08 | 0 |
| 129 | benchmark/48000/F100_C0_G0 | 1.0631000724342936e-14 | 0 |
| 130 | benchmark/48000/F100_C25_G0 | 2.3482150595428451e-07 | 0 |
| 131 | benchmark/48000/F100_C100_G0 | 5.6156253740465622e-08 | 0 |
| 132 | benchmark/96000/F0_C0_G0 | 2.4707207181265627e-14 | 0 |
| 133 | benchmark/96000/F0_C25_G0 | 2.4670265830195603e-11 | 0 |
| 134 | benchmark/96000/F0_C100_G0 | 2.4746400520530039e-08 | 2.1253013983368874e-05 |
| 135 | benchmark/96000/F50_C0_G0 | 2.3442224529073214e-13 | 0 |
| 136 | benchmark/96000/F50_C25_G0 | 1.918859619809421e-10 | 0 |
| 137 | benchmark/96000/F50_C100_G0 | 2.4441971369676123e-08 | 0 |
| 139 | benchmark/96000/F100_C25_G0 | 3.5281265305109333e-09 | 0 |
| 140 | benchmark/96000/F100_C100_G0 | 4.902812638033181e-08 | 0 |
| 141 | r44100/p256/F50_before1/expired_wake | 2.1175823681357508e-22 | 0 |
| 146 | r44100/p8192/F100_before65/continuous | 3.2784101056451947e-15 | 0 |
| 153 | r96000/p256/F50_before1/expired_wake | 5.2810481970144056e-16 | 0 |
| 154 | r96000/p256/F100_before65/expired_wake | 3.990803777801635e-14 | 0 |
| 155 | r96000/p8192/F50_before1/expired_wake | 5.5748743972962658e-17 | 0 |
| 156 | r96000/p8192/F50_before1/continuous | 2.3988039780012549e-13 | 0 |
| 157 | r96000/p8192/F100_before65/expired_wake | 3.0766434694774313e-15 | 0 |
