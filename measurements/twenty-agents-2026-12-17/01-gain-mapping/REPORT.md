# Gain-only current-main private backport

One candidate was frozen before compilation or audio and tested on 130 complete stereo records. The patch extends Gain from ±24 to ±36 dB, decodes only Gain with explicit float FMA, imports the research three-neighbor inverse, and uses that inverse in the desktop Gain range/synchronization. No other audio model, wake behavior, parameter ID, or numerical scalar code was imported. Main and research checkouts were read only. No reference was newly rendered and no product/device/Git/install state was written.

The range correction gives a substantial, isolated improvement against the already licensed v9 equal-position captures: 4/16 baseline complete records versus 12/16 candidate records pass 1e−6 FS. All ten static captures and both quiet event captures pass. Four hot event captures still fail; broad Color/dynamics errors are unresolved. This is known-data backport verification, not unseen validation.

All 114 baseline renders reproduce the current-main candidateH1 cached complete outputs word for word. At matched nominal physical Gain within the overlap, 90/114 candidate outputs remain word exact. All 114 peak errors are nonregressing and the 46/114 engineering-pass count is unchanged. Seven RMS errors increase, so the strict every-record peak/RMS nonregression gate fails. No promotion is recommended under that gate. All differences and complete outputs are retained.

The old and new normalized values were translated by `n_new=.5+(n_old-.5)*48/72` before float conversion. These match nominal physical requests; float quantization can leave the actual decoded target different. The explicit inverse prevents an additional avoidable roundtrip error in the candidate desktop bridge, but does not make every old float target representable in the new normalized image. Thus these results do not establish bitwise compatibility at every old physical setting. The largest complete candidate/baseline sample difference in the main114 panel is 1.245737075805664e−5 FS.

| Existing endpoint capture | Baseline max FS | Candidate max FS | Candidate RMS FS |
|---|---:|---:|---:|
| 48 kHz, −36 dB requested | 5.770503776e−4 | 2.328306437e−10 | 2.814576246e−12 |
| 48 kHz, +36 dB requested | .18540704995 | 2.980232239e−8 | 6.458340222e−9 |
| 96 kHz, −36 dB requested | 5.765114911e−4 | 4.656612873e−10 | 2.778552007e−12 |
| 96 kHz, +36 dB requested | .18549527973 | 2.980232239e−8 | 6.463723461e−9 |

The endpoint baseline uses the same normalized endpoints, hence reaches only ±24 dB; this is explicitly a range/equal-position comparison, not a matched physical baseline outside its supported range. No clipping or extrapolation was used to pretend the baseline supports ±36 dB.

The seven RMS regressions are v7 records 0880, 0897, 0912, 0915, 0917, 0927 and 0944. Their positive RMS changes are about 5.69e−13, 9.03e−11, 1.22e−9, 1.31e−9, 1.21e−9, 1.28e−11 and 4.49e−10 FS respectively. All remain complete-record failures in both models; none is hidden by a pass tolerance or excised window.

Old normalized automation is incompatible: `.25` changes from −12 to −18 dB and `.75` from +12 to +18 dB. Plain saved values retain the nearest representable new target when routed through the inverse. Existing host automation requires a versioned parameter or explicit migration; the patch does not implement that migration and must not silently replace the product. UI/device ranges and external wrappers also need separate integration review.

`run.py` is the reproducible source/preparation, build and rendering script. `candidate.patch` is the exact minimal source patch, including the added header and desktop source. `PROTOCOL.json`, `FROZEN-BEFORE.json`, `BUILD.json`, `RECORDS.json`, `RESULTS.json`, and `SUMMARY.json` retain the protocol, source/input/cache hashes, actual compiler commands, every record, every max/RMS score and summaries. `audio/H0` and `audio/H1` retain every full float32 stereo output as lossless NumPy arrays. The build compiles old/new raw DSP inside native desktop-style parameter adapters, with the SDK denormal guard, matching the cache harness. It does not compile a complete JUCE wrapper or test an actual VST3 binary; wrapper parity, direct SDK-only plain-setting paths, saved-state recall and host automation migration remain unverified.

Reproduction in a fresh owned directory requires updating `O` (by copying this script there), then running `prepare`, `build`, and `run` with `/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python`. Preparation intentionally refuses to overwrite a frozen study. `api.check()` rehashes frozen sources, inputs, references and cache files before and after rendering. Scores use every raw stereo sample, including startup, automation, silence and tails, without fitted gain, alignment, trimming, or normalization. Only this candidate was tested.
