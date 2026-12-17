# Double Color half-angle trig: rejected

Decision: **REJECT_NO_PROMOTION**. One frozen exact-real-equivalent Color trigonometric formulation was privately compiled and tested against all141 known records. It produces minute floating-point differences, no maximum-error improvement and zero of nine required Color25 target successes. It does not establish audible improvement. No product, shared data, Git, device or installation changes were made.

The sole source change replaces Color-target sin/cos with double g=tan(w/2), sine=2g/(1+g²), cosine=(1−g²)/(1+g²). It retains double precision and the inherited amplitude, sinh, bandwidth argument w, coefficient normalization, control interpolation, filter state, stage wake logic and controls. Highpass sin/cos is untouched. This differs from the prior rejected Float trig graph, reviewed before freezing; no variant or fitted parameter followed. COMMON.md and the independent reference-matching policy were read fully.

Baseline raw source SHA256: `bebedec73e662b133d753cf9fd158788d7734a311f5c66e1614b392fe77102dd`. Candidate SHA256: `ff58f14ad5f734f0efc0fa34e95183e7e652f806feafa00c673bb8118267a97d`. Exact source patch: H1.patch. Protocol, source, bridge, SDK headers, all inputs/reference/golden dependencies and runner were hashed in FROZEN-BEFORE.json before compile/audio. BUILD.json preserves both strict compiler command arrays and library hashes; compile logs are under build/.

All114 current-main H0 native arrays exactly match frozen golden Float32 words, checked before any H1 output (BASELINE-PARITY.json). All141 H0/H1 outputs are finite. Selection consists of main114 plus27 Gain0 benchmarks at44.1/48/96kHz (18 Color25/100 and9 C0); these are known selection records, not unseen validation. Every sample of complete raw stereo enters RMS and maximum-error scores; no gain fitting, alignment, normalization, trimming, response correction or recording-indexed coefficient data.

Across141 records: H0 and H1 each pass49/141 at maximum error ≤1e-6 FS. 65 complete arrays are word-identical; RMS improves in34, regresses in38 and ties in69. Maximum error ties in141/141. All9 Color25 targets fail the predeclared ≥1% RMS-and-max improvement gate. The strict no-regression gate fails on38 records.

Mean per-record RMS FS: H0 0.0012466416238060875; H1 0.0012466416238194789. Worst raw max FS in both: 0.20731866359710693. These means are descriptive; every per-record result remains in RESULTS.json.

RECORDS.json is the frozen ordered dataset. RESULTS.json maps every zero-based index to id, cohort, rate, full frame count, both raw RMS/max/pass results, complete native .npy output paths and file/raw hashes. audio/H0/NNN.npy and audio/H1/NNN.npy are full untrimmed (frames,2) Float32 arrays. No output array is substituted by an excerpt.

All regressions (raw FS; pass is max≤1e-6):

- [010] `v7/v7ref84/0869`: H0 RMS 0.0033684403851261787 / max 0.013355672359466553 / pass False; H1 RMS 0.0033684403851262355 / max 0.013355672359466553 / pass False.
- [013] `v7/v7ref84/0872`: H0 RMS 3.9892613818350339e-05 / max 0.00027933716773986816 / pass False; H1 RMS 3.9892613853842462e-05 / max 0.00027933716773986816 / pass False.
- [023] `v7/v7ref84/0882`: H0 RMS 0.0026906028511135245 / max 0.035592123866081238 / pass False; H1 RMS 0.0026906028511140376 / max 0.035592123866081238 / pass False.
- [027] `v7/v7ref84/0886`: H0 RMS 0.0039592217612712029 / max 0.035240732133388519 / pass False; H1 RMS 0.0039592217612712801 / max 0.035240732133388519 / pass False.
- [029] `v7/v7ref84/0891`: H0 RMS 3.8190831883116883e-09 / max 5.9604644775390625e-08 / pass True; H1 RMS 3.819209308423946e-09 / max 5.9604644775390625e-08 / pass True.
- [030] `v7/v7ref84/0892`: H0 RMS 3.4730783667778339e-09 / max 5.9604644775390625e-08 / pass True; H1 RMS 3.473078367307021e-09 / max 5.9604644775390625e-08 / pass True.
- [033] `v7/v7ref84/0895`: H0 RMS 5.4728258064900716e-05 / max 0.00026863813400268555 / pass False; H1 RMS 5.4728258065016617e-05 / max 0.00026863813400268555 / pass False.
- [038] `v7/v7ref84/0900`: H0 RMS 0.0014582796329225397 / max 0.019206859171390533 / pass False; H1 RMS 0.0014582796329225399 / max 0.019206859171390533 / pass False.
- [049] `v7/v7ref84/0911`: H0 RMS 0.00035434400371358617 / max 0.0036564767360687256 / pass False; H1 RMS 0.00035434400371358622 / max 0.0036564767360687256 / pass False.
- [050] `v7/v7ref84/0912`: H0 RMS 0.0023814640766887181 / max 0.027549266815185547 / pass False; H1 RMS 0.0023814640766887185 / max 0.027549266815185547 / pass False.
- [053] `v7/v7ref84/0915`: H0 RMS 0.0022194573199010061 / max 0.026277542114257812 / pass False; H1 RMS 0.0022194573199039846 / max 0.026277542114257812 / pass False.
- [058] `v7/v7ref84/0923`: H0 RMS 3.4676827169734792e-09 / max 5.9604644775390625e-08 / pass True; H1 RMS 3.4677034015624455e-09 / max 5.9604644775390625e-08 / pass True.
- [062] `v7/v7ref84/0927`: H0 RMS 0.0024858202429909738 / max 0.0096285231411457062 / pass False; H1 RMS 0.0024858202430056296 / max 0.0096285231411457062 / pass False.
- [065] `v7/v7ref84/0930`: H0 RMS 8.0153889539229335e-05 / max 0.00039704516530036926 / pass False; H1 RMS 8.0153889624016384e-05 / max 0.00039704516530036926 / pass False.
- [067] `v7/v7ref84/0932`: H0 RMS 0.001997427422470748 / max 0.035783261060714722 / pass False; H1 RMS 0.001997427422744827 / max 0.035783261060714722 / pass False.
- [077] `v7/v7ref84/0942`: H0 RMS 0.00059726989749850595 / max 0.010347127914428711 / pass False; H1 RMS 0.00059726989749912471 / max 0.010347127914428711 / pass False.
- [078] `v7/v7ref84/0943`: H0 RMS 0.020000571115743247 / max 0.19447031617164612 / pass False; H1 RMS 0.020000571115763279 / max 0.19447031617164612 / pass False.
- [079] `v7/v7ref84/0944`: H0 RMS 0.023486724196957111 / max 0.20719856023788452 / pass False; H1 RMS 0.023486724197109687 / max 0.20719856023788452 / pass False.
- [083] `v7/v7ref84/0948`: H0 RMS 0.021016532355301279 / max 0.20731866359710693 / pass False; H1 RMS 0.021016532355320444 / max 0.20731866359710693 / pass False.
- [090] `known930/main-r48000-immediate/grid_F0_C0_G1/probe.wav`: H0 RMS 1.5414725124364879e-09 / max 1.4901161193847656e-08 / pass True; H1 RMS 1.5414725141792309e-09 / max 1.4901161193847656e-08 / pass True.
- [091] `known930/main-r48000-immediate/grid_F0_C0_G2/probe.wav`: H0 RMS 1.0854804356225088e-08 / max 5.9604644775390625e-08 / pass True; H1 RMS 1.0855132170971686e-08 / max 5.9604644775390625e-08 / pass True.
- [092] `known930/main-r48000-immediate/grid_F0_C0_G3/probe.wav`: H0 RMS 1.7039581424985544e-05 / max 7.4207782745361328e-05 / pass False; H1 RMS 1.7039581621326995e-05 / max 7.4207782745361328e-05 / pass False.
- [093] `known930/main-r48000-delayed/grid_F0_C0_G1/probe.wav`: H0 RMS 1.0320681191015274e-09 / max 1.4901161193847656e-08 / pass True; H1 RMS 1.0320681202683533e-09 / max 1.4901161193847656e-08 / pass True.
- [094] `known930/main-r48000-delayed/grid_F0_C0_G2/probe.wav`: H0 RMS 7.2676612681655113e-09 / max 5.9604644775390625e-08 / pass True; H1 RMS 7.2678807513048478e-09 / max 5.9604644775390625e-08 / pass True.
- [095] `known930/main-r48000-delayed/grid_F0_C0_G3/probe.wav`: H0 RMS 1.1408580190318062e-05 / max 7.4207782745361328e-05 / pass False; H1 RMS 1.1408580321775352e-05 / max 7.4207782745361328e-05 / pass False.
- [097] `known930/main-r96000-immediate/grid_F0_C0_G2/probe.wav`: H0 RMS 1.0797631519571891e-08 / max 5.9604644775390625e-08 / pass True; H1 RMS 1.079788773229366e-08 / max 5.9604644775390625e-08 / pass True.
- [098] `known930/main-r96000-immediate/grid_F0_C0_G3/probe.wav`: H0 RMS 1.7090530233904818e-05 / max 7.4863433837890625e-05 / pass False; H1 RMS 1.7090530485203529e-05 / max 7.4863433837890625e-05 / pass False.
- [100] `known930/main-r96000-delayed/grid_F0_C0_G2/probe.wav`: H0 RMS 7.229382106524306e-09 / max 5.9604644775390625e-08 / pass True; H1 RMS 7.2295536496690095e-09 / max 5.9604644775390625e-08 / pass True.
- [101] `known930/main-r96000-delayed/grid_F0_C0_G3/probe.wav`: H0 RMS 1.1442692153378439e-05 / max 7.4863433837890625e-05 / pass False; H1 RMS 1.1442692321631486e-05 / max 7.4863433837890625e-05 / pass False.
- [115] `benchmark/44100/F0_C25_G0`: H0 RMS 4.7744153061348957e-05 / max 0.0012865364551544189 / pass False; H1 RMS 4.7744153061352122e-05 / max 0.0012865364551544189 / pass False.
- [118] `benchmark/44100/F50_C25_G0`: H0 RMS 7.7037653700691791e-05 / max 0.0031304657459259033 / pass False; H1 RMS 7.7037653700880496e-05 / max 0.0031304657459259033 / pass False.
- [121] `benchmark/44100/F100_C25_G0`: H0 RMS 0.00014523187040241212 / max 0.013075888156890869 / pass False; H1 RMS 0.00014523187040430937 / max 0.013075888156890869 / pass False.
- [123] `benchmark/48000/F0_C0_G0`: H0 RMS 1.0854804356225088e-08 / max 5.9604644775390625e-08 / pass True; H1 RMS 1.0855132170971686e-08 / max 5.9604644775390625e-08 / pass True.
- [126] `benchmark/48000/F50_C0_G0`: H0 RMS 1.2207487470432822e-06 / max 2.0146369934082031e-05 / pass False; H1 RMS 1.2207494559489833e-06 / max 2.0146369934082031e-05 / pass False.
- [127] `benchmark/48000/F50_C25_G0`: H0 RMS 7.5226200628263556e-05 / max 0.00083827972412109375 / pass False; H1 RMS 7.5226200639171443e-05 / max 0.00083827972412109375 / pass False.
- [129] `benchmark/48000/F100_C0_G0`: H0 RMS 6.9022898378911217e-07 / max 1.9967555999755859e-05 / pass False; H1 RMS 6.9022899464653761e-07 / max 1.9967555999755859e-05 / pass False.
- [132] `benchmark/96000/F0_C0_G0`: H0 RMS 1.0797631519571891e-08 / max 5.9604644775390625e-08 / pass True; H1 RMS 1.079788773229366e-08 / max 5.9604644775390625e-08 / pass True.
- [138] `benchmark/96000/F100_C0_G0`: H0 RMS 6.4929515566960302e-07 / max 1.9550323486328125e-05 / pass False; H1 RMS 6.492951567600437e-07 / max 1.9550323486328125e-05 / pass False.

Color25 targets (all fail ≥1% raw RMS-and-max gate):

- [115] `benchmark/44100/F0_C25_G0`: H0 RMS 4.7744153061348957e-05 / max 0.0012865364551544189 / pass False; H1 RMS 4.7744153061352122e-05 / max 0.0012865364551544189 / pass False.
- [118] `benchmark/44100/F50_C25_G0`: H0 RMS 7.7037653700691791e-05 / max 0.0031304657459259033 / pass False; H1 RMS 7.7037653700880496e-05 / max 0.0031304657459259033 / pass False.
- [121] `benchmark/44100/F100_C25_G0`: H0 RMS 0.00014523187040241212 / max 0.013075888156890869 / pass False; H1 RMS 0.00014523187040430937 / max 0.013075888156890869 / pass False.
- [124] `benchmark/48000/F0_C25_G0`: H0 RMS 8.7704934765097073e-05 / max 0.00045049190521240234 / pass False; H1 RMS 8.7704934765095541e-05 / max 0.00045049190521240234 / pass False.
- [127] `benchmark/48000/F50_C25_G0`: H0 RMS 7.5226200628263556e-05 / max 0.00083827972412109375 / pass False; H1 RMS 7.5226200639171443e-05 / max 0.00083827972412109375 / pass False.
- [130] `benchmark/48000/F100_C25_G0`: H0 RMS 0.00010021233596742952 / max 0.0013527274131774902 / pass False; H1 RMS 0.0001002123356206635 / max 0.0013527274131774902 / pass False.
- [133] `benchmark/96000/F0_C25_G0`: H0 RMS 0.0052191999622486175 / max 0.026701748371124268 / pass False; H1 RMS 0.0052191999622178929 / max 0.026701748371124268 / pass False.
- [136] `benchmark/96000/F50_C25_G0`: H0 RMS 0.0079375524708608109 / max 0.059874057769775391 / pass False; H1 RMS 0.0079375524707927091 / max 0.059874057769775391 / pass False.
- [139] `benchmark/96000/F100_C25_G0`: H0 RMS 0.010267992589065729 / max 0.077133245766162872 / pass False; H1 RMS 0.010267992589048817 / max 0.077133245766162872 / pass False.

Reproduce with the provided NumPy/SciPy Python: `run.py prepare`, `run.py build`, `run.py run` in a fresh private folder (existing freeze intentionally refuses overwrite). Preparation and build completed in one invocation. An initial evaluation process was stopped by a one-second tool timeout while starting baseline rendering; the unchanged frozen candidate/protocol was then evaluated completely with a longer command timeout. No selection or source change occurred between attempts. Final dependency hash check passed.

This rejects this exact Double graph under the declared strict gate. It neither identifies proprietary arithmetic nor establishes that other trigonometric graphs improve matching. No rescue candidate was tested.
