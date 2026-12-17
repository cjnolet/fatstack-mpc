# Experiment04: fused canonical Color DFII rejected

The actual single candidate uses canonical direct form II with double coefficients, states and audio and four explicit binary64 FMAs: `first=fma(-a1,w1,x); w=fma(-a2,w2,first); y=b0*w; y=fma(b1,w1,y); y=fma(b2,w2,y); w2=w1; w1=w`. HP processing is unchanged. Existing reset clears the two new Color delays. Color targets, ramps, clocks, gate/replay helpers, controls, wrapper and UI are unchanged. No fitting, normalization, alignment, trimming, lookup corrections or new reference acquisition occurred.

## Prior scope and pre-freeze decision

The assigned separately rounded canonical DFII double graph was already executed in `FATSTACK-build/fatstack-mpc/measurements/sample-accuracy-2026-12-14/color-schedule/README.md` and `tools/research_sample_color_schedule.py`, mode2. It worsened dynamic noise/tone RMS in that study. Before candidate freeze, the coordinator was notified and the candidate changed to explicit FMA feedback/feedforward. The earlier round1 double Color FMA candidate was DFI; round2 mixed TDFII stored float states; the v15 exact TDFII study used fixed Float coefficients/FMA under conditional identification assumptions. This is a bounded arithmetic-and-topology variant, not a novel canonical topology. Both previous round experiment tables and reference policy were reviewed.

## Actual complete shared159 results

All159 baseline goldens reproduce bit exactly; both compiled models produce finite output throughout. Known selection/regression data only, including startup, idle, automation and tails; no unseen validation claim. Strict gate FAIL and prospective engineering screen FAIL. No source change followed candidate output.

| Metric | Result |
|---|---:|
| Full-record RMS better / worse | 37 / 104 |
| Full-record peak worse | 51 |
| Existing 1e-6FS peak passes H0 / H1 | 53 / 53 |
| Lost passes | 0 |
| Maximum RMS-error increase FS | 0.0022485714812404464 |
| Maximum peak-error increase FS | 0.29344174265861511 |
| Nonsilent qualifying improvements (both RMS/peak >=1%, H0 RMS>1e-5) | 0 |
| Color0 negative controls exact / total | 3 / 67 |

The engineering screen independently fails its 1e-6FS per-record increase bounds, required meaningful improvement, and declared Color0 exact negative controls (only3/67 exact). Color0 unity cancellation under this realization changes small output words in64 controls; no unity bypass was added after observing this failure. Strict failure is preserved. Passing compatibility/goldens alone would not establish reference matching or release readiness.

## Reproduction and retained evidence

Run `"/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python" run.py` from a fresh copied experiment directory because frozen trials cannot be overwritten. `run.py` imports immutable `../shared/runner_gzip.py`; the original runner is untouched. `PRE-OUTPUT-FREEZE.json` hashes the outer run script, candidate and gzip runner and records the prospective protocol before execution. `trial/FROZEN-BEFORE.json` pins sources, full patch, protocol, records, helpers, SDK headers, runner and input/reference/goldens before native builds/output. `trial/BUILD.json` and both compile logs retain actual successful strict Clang commands and dylib hashes. Compiler flags disable fast math, implicit contraction and reassociation; only written `std::fma` calls fuse.

`candidate.cpp`, `trial/H0.cpp`, `trial/H1.cpp`, `trial/H1.patch`, `trial/PROTOCOL.json`, `trial/RECORDS.json`, `trial/RESULTS.json` and `trial/SUMMARY.json` retain the exact tested source and metrics. `SCREENS.json` retains every regression, every negative control and both screen decisions. `OUTPUT-INDEX.json` maps all318 full native stereo float32 arrays in `trial/audio/{H0,H1}/000..158.npy.gz` to record IDs, compressed SHA256 and raw output SHA256. Read losslessly with `gzip.open` then `numpy.load`. All failures and full outputs are retained. No Git, original/shared source, device, installation or release mutation occurred.

## Every record with an RMS or peak regression

| Index | ID | RMS increase FS | Peak increase FS |
|---|---|---:|---:|
| 3 | v7/v7ref84/0862 | 1.1624074539560731e-15 | 0 |
| 5 | v7/v7ref84/0864 | 3.0407980694399314e-06 | 8.6002051830291748e-05 |
| 6 | v7/v7ref84/0865 | 2.3802132732176772e-05 | 0.001614987850189209 |
| 7 | v7/v7ref84/0866 | 5.9829292866314221e-06 | 0.0011321306228637695 |
| 9 | v7/v7ref84/0868 | 4.1279834541943657e-06 | 0 |
| 10 | v7/v7ref84/0869 | 9.9927232685858951e-05 | 0.0074042379856109619 |
| 11 | v7/v7ref84/0870 | 0.00012746588056240793 | -8.9310109615325928e-05 |
| 13 | v7/v7ref84/0872 | 0.00019577404891072219 | 0.0063762366771697998 |
| 14 | v7/v7ref84/0873 | 0.0011779470366839761 | 0.030036389827728271 |
| 15 | v7/v7ref84/0874 | 0.0014956363328561878 | 0.017764151096343994 |
| 17 | v7/v7ref84/0876 | 0.00026848356635444926 | 0.0069190599024295807 |
| 18 | v7/v7ref84/0877 | 0.00077849208464035786 | 0.021865606307983398 |
| 19 | v7/v7ref84/0878 | 0.00059615085178786283 | 0.0076515078544616699 |
| 21 | v7/v7ref84/0880 | 0.0011460141117819089 | 0.085836963728070259 |
| 22 | v7/v7ref84/0881 | 0.0010643894081421154 | 0.069976156577467918 |
| 23 | v7/v7ref84/0882 | 0.0018593055370998901 | 0.20532356202602386 |
| 24 | v7/v7ref84/0883 | 0.00077849039857789016 | 0.021865606307983398 |
| 25 | v7/v7ref84/0884 | 0.0010640614832035065 | 0.069064730778336525 |
| 26 | v7/v7ref84/0885 | 0.00077849342036726086 | 0.021865606307983398 |
| 27 | v7/v7ref84/0886 | 0.0010568117661701104 | 0.074188865721225739 |
| 29 | v7/v7ref84/0891 | 1.2612010485440952e-13 | 0 |
| 37 | v7/v7ref84/0899 | 5.0345375112760549e-14 | 0 |
| 39 | v7/v7ref84/0901 | 2.2887597718190128e-05 | 7.4207782745361328e-06 |
| 41 | v7/v7ref84/0903 | 7.3817173077209142e-12 | 0 |
| 42 | v7/v7ref84/0904 | 0.00020438684906756125 | 0.012207910418510437 |
| 43 | v7/v7ref84/0905 | 0.00090588117000479917 | 0.034379273653030396 |
| 45 | v7/v7ref84/0907 | 3.2596470867212257e-09 | 0 |
| 46 | v7/v7ref84/0908 | 0.00014060478650120551 | 0.0087155699729919434 |
| 47 | v7/v7ref84/0909 | 0.0022485714812404464 | 0.14048751443624496 |
| 49 | v7/v7ref84/0911 | 0.00048019536006105101 | 0.040582150220870972 |
| 50 | v7/v7ref84/0912 | 0.0012580500681259291 | 0.068376064300537109 |
| 51 | v7/v7ref84/0913 | 0.0017884508356384278 | 0.29344174265861511 |
| 52 | v7/v7ref84/0914 | 0.00014061162316940138 | 0.0087155699729919434 |
| 53 | v7/v7ref84/0915 | 0.0014576334611298642 | 0.070883035659790039 |
| 54 | v7/v7ref84/0916 | 0.00014060639541535859 | 0.0087155699729919434 |
| 55 | v7/v7ref84/0917 | 0.0010265038026630864 | 0.067926287651062012 |
| 57 | v7/v7ref84/0922 | 4.2974446762631886e-15 | 0 |
| 58 | v7/v7ref84/0923 | 4.6292548651032863e-14 | 0 |
| 61 | v7/v7ref84/0926 | 9.9285271844273826e-15 | 0 |
| 63 | v7/v7ref84/0928 | 3.9210294211153296e-08 | 0 |
| 65 | v7/v7ref84/0930 | 2.4104286275306031e-13 | 0 |
| 66 | v7/v7ref84/0931 | -6.4769195250000307e-06 | 0.00012379884719848633 |
| 67 | v7/v7ref84/0932 | 4.7633957505638196e-05 | -7.2538852691650391e-05 |
| 69 | v7/v7ref84/0934 | 2.6861203419967922e-12 | 0 |
| 70 | v7/v7ref84/0935 | 8.8579341350129024e-05 | 0.01189897209405899 |
| 71 | v7/v7ref84/0936 | 0.000429139428794614 | 0.029776334762573242 |
| 73 | v7/v7ref84/0938 | 6.4537240202586102e-10 | 0 |
| 74 | v7/v7ref84/0939 | 0.00011677623842267161 | 0.0052420496940612793 |
| 75 | v7/v7ref84/0940 | 0.0017053354333600658 | 0.10889930557459593 |
| 77 | v7/v7ref84/0942 | 0.00021296116025448515 | 0.017759725451469421 |
| 78 | v7/v7ref84/0943 | 0.00017287724964903245 | 0 |
| 79 | v7/v7ref84/0944 | 0.00042509700244863086 | 0.10902160406112671 |
| 80 | v7/v7ref84/0945 | 0.00011677290811588512 | 0.0052420496940612793 |
| 81 | v7/v7ref84/0946 | 0.00011767540516284883 | 0 |
| 82 | v7/v7ref84/0947 | 4.4078933021881374e-05 | 0.003181755542755127 |
| 83 | v7/v7ref84/0948 | 0.00013275674261084905 | 0 |
| 84 | known930/main-r44100-immediate/grid_F0_C0_G1/probe.wav | 9.2131914293554382e-18 | 0 |
| 85 | known930/main-r44100-immediate/grid_F0_C0_G2/probe.wav | 1.145390376757277e-18 | 0 |
| 87 | known930/main-r44100-delayed/grid_F0_C0_G1/probe.wav | 6.2245793976000705e-18 | 0 |
| 88 | known930/main-r44100-delayed/grid_F0_C0_G2/probe.wav | 7.6674431545806581e-19 | 0 |
| 90 | known930/main-r48000-immediate/grid_F0_C0_G1/probe.wav | 3.0589101829083399e-18 | 0 |
| 91 | known930/main-r48000-immediate/grid_F0_C0_G2/probe.wav | 6.1468259453411355e-14 | 0 |
| 93 | known930/main-r48000-delayed/grid_F0_C0_G1/probe.wav | 2.0483328752043428e-18 | 0 |
| 94 | known930/main-r48000-delayed/grid_F0_C0_G2/probe.wav | 4.115509352249584e-14 | 0 |
| 97 | known930/main-r96000-immediate/grid_F0_C0_G2/probe.wav | 2.8523752776652766e-14 | 0 |
| 100 | known930/main-r96000-delayed/grid_F0_C0_G2/probe.wav | 1.9097624100178179e-14 | 0 |
| 110 | factorial16/A/gain_held_0dB | 0.0001020103544339101 | 0.036526190117001534 |
| 111 | factorial16/A/fatness_gain_held | 1.8663561578301094e-05 | -6.4760446548461914e-05 |
| 114 | benchmark/44100/F0_C0_G0 | 1.145390376757277e-18 | 0 |
| 115 | benchmark/44100/F0_C25_G0 | 0.00039002116971918429 | 0.018848195672035217 |
| 116 | benchmark/44100/F0_C100_G0 | 0.00011993939593899915 | 0.011458590626716614 |
| 117 | benchmark/44100/F50_C0_G0 | 2.2436740008288073e-14 | 0 |
| 118 | benchmark/44100/F50_C25_G0 | 0.0010737237656194706 | 0.081370025873184204 |
| 119 | benchmark/44100/F50_C100_G0 | 0.00020977798211172595 | 0.017812341451644897 |
| 120 | benchmark/44100/F100_C0_G0 | 6.7383513785790133e-14 | 0 |
| 121 | benchmark/44100/F100_C25_G0 | 0.00026010099233963709 | 0.016065776348114014 |
| 122 | benchmark/44100/F100_C100_G0 | 0.0002431631620271016 | 0.028201766312122345 |
| 123 | benchmark/48000/F0_C0_G0 | 6.1468259453411355e-14 | 0 |
| 124 | benchmark/48000/F0_C25_G0 | 4.1328075487941183e-09 | 0 |
| 125 | benchmark/48000/F0_C100_G0 | 1.6394689363904169e-06 | 0.00044152591726742685 |
| 127 | benchmark/48000/F50_C25_G0 | 7.3014001496208257e-08 | 0 |
| 128 | benchmark/48000/F50_C100_G0 | 2.1416785047728347e-06 | 0.00060576692339964211 |
| 129 | benchmark/48000/F100_C0_G0 | 1.0626795629276292e-14 | 0 |
| 130 | benchmark/48000/F100_C25_G0 | 1.2893771288931038e-06 | 0 |
| 131 | benchmark/48000/F100_C100_G0 | 3.4793853427485015e-06 | 0.00087909080320969224 |
| 132 | benchmark/96000/F0_C0_G0 | 2.8523752776652766e-14 | 0 |
| 133 | benchmark/96000/F0_C25_G0 | 7.4736313492029804e-11 | 0 |
| 134 | benchmark/96000/F0_C100_G0 | 9.4936884589298589e-07 | 0.00029263168107718229 |
| 135 | benchmark/96000/F50_C0_G0 | 4.9693235002252101e-13 | 0 |
| 136 | benchmark/96000/F50_C25_G0 | 7.8634459187154615e-10 | 0 |
| 137 | benchmark/96000/F50_C100_G0 | 1.0972032888702166e-06 | 0.00037161781801842153 |
| 139 | benchmark/96000/F100_C25_G0 | 1.49439080814745e-08 | 0 |
| 140 | benchmark/96000/F100_C100_G0 | 1.8310954284705328e-06 | 0.00051935479859821498 |
| 141 | r44100/p256/F50_before1/expired_wake | 2.1175823681357508e-22 | 0 |
| 142 | r44100/p256/F100_before65/expired_wake | 7.5486742609476559e-13 | 0 |
| 143 | r44100/p8192/F50_before1/expired_wake | 1.5277986209185019e-17 | 0 |
| 144 | r44100/p8192/F50_before1/continuous | 2.7467196407952521e-14 | 0 |
| 145 | r44100/p8192/F100_before65/expired_wake | 2.0145408101022652e-17 | 0 |
| 146 | r44100/p8192/F100_before65/continuous | 4.5334219776586859e-15 | 0 |
| 147 | r48000/p256/F50_before1/expired_wake | 1.4107161153557369e-15 | 0 |
| 151 | r48000/p8192/F100_before65/expired_wake | 3.0001179657261005e-12 | 0 |
| 153 | r96000/p256/F50_before1/expired_wake | 1.3878646487464736e-15 | 0 |
| 154 | r96000/p256/F100_before65/expired_wake | 9.4081054448366479e-13 | 0 |
| 156 | r96000/p8192/F50_before1/continuous | 6.5169319951421299e-14 | 0 |
| 157 | r96000/p8192/F100_before65/expired_wake | 3.2730369140278044e-13 | 0 |
