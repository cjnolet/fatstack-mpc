# Isolated compressor Float32 audio realization

Decision: **reject under the frozen strict nonregression gate**. This is one private current-main candidate and a completed bounded computational trial; no product change or promotion.

The candidate changes only the identified-rate awake compressor audio realization: cast the incoming sample to Float32, round the reduction multiply to Float32, then round the raw makeup multiply to Float32. Detector level, envelope, ratio/reduction calculation, controls, filters and limiter are unchanged. The same identifiedHpPair guard as the independently supported H2 path is retained. The main collapsed double expression remains the fallback. Ordinary finite recordings use direct Float32 casts; unlike the H2 helper this trial does not add extreme-range saturation, so it does not establish extreme-input behavior.

The baseline is the actual current-main source SHA-256 `bebedec73e662b133d753cf9fd158788d7734a311f5c66e1614b392fe77102dd`. Both baseline and candidate were compiled privately with clang++ -O3, fast math disabled and contraction off, using the existing desktop parameter bridge. All **114/114 baseline outputs reproduced the current-main goldens word-exactly**. Parameters use the prior H1_case settings already mapped to current-main physical Gain. This is known-data selection, not unseen or actual VST3 validation.

Complete original stereo recordings were scored without gain fitting, alignment, trimming or normalization. All outputs were finite. RMS improved on **64** records and regressed on **32**; peak regressed on **16**; **18** complete recordings stayed word-exact. 40 records regressed on at least one primary measure. The complete-record 1e-6 FS pass count stayed **46 -> 46**.

The largest RMS increase was 8.60009843084e-11 FS on `v7/v7ref84/0876`. The largest peak increase was 5.96046447754e-08 FS on `v7/v7ref84/0862`. Small regressions remain failures under the frozen gate.

A descriptive Color-zero subset contains 40 records: RMS improved 33, regressed 4, and peak regressed 5; passes 31 -> 31. This subset was derived after scoring from declared controls and is not a new acceptance gate.

`FROZEN-BEFORE.json` hashes source, candidate patch, protocol, records, inputs, references and baseline goldens before compilation or outputs. `BUILD.json` records commands and library hashes. `RESULTS.json` retains every record's full raw RMS/max/pass result and output hashes; `SUMMARY.json` retains every regression with baseline and candidate metrics. `audio/H0` and `audio/H1` contain all 228 complete Float32 stereo output arrays. `H0.cpp`, `H1.cpp` and `H1.patch` are the private source artifacts.

Execution note: an initial render invocation had an accidentally short one-second tool timeout and was terminated. The unchanged frozen candidate was rerun to completion, writing all arrays and results. No alternate candidate or fit was tested.

No proprietary inspection, sealed/reserved data, source-tree write, Git mutation, device action, installation, or frozen-artifact modification occurred. The reference matching policy in the H2 source tree was read before preparation.
