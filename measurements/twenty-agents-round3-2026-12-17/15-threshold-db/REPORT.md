# 15 — dB-coordinate threshold smoothing: rejected

One fixed candidate changes only the compressor threshold coordinate. It smooths `float(-34*fatness)` from zero using the existing Float FMA/stagnation recurrence, then emits the existing public `fatstackMath::decibels(stateDb)`, with an exact-unity guard at zero. The old linear threshold state/helper still executes to preserve makeup replay verbatim, but no longer supplies the audio threshold. The new state uses the compressor's own captured `compQuiet` count for exact reset-seed short-wake replay and its own expired-wake target snap. It then takes the same per-sample steps as the prior coordinate. Makeup, knee, envelope, detector normalization, stage gates, other DSP and public interface remain unchanged.

Prior scope: both earlier twenty-experiment tables were reviewed. Round1 normalized Fatness decode and round2 normalized detector are different mechanisms. Older `tools/research_sample_startup.py:threshold_predict` mode1 smooths Fatness before standard conversion and then additionally smooths the LINEAR threshold. Older v8 dynamics-isolation compares two linear target laws × four linear smoothing arithmetic graphs. These related earlier tests do not implement this isolated Float-FMA dB threshold state and public decode. No fitted values or alternate candidates were used here.

Native strict builds evaluated all 159 known full raw stereo records without alignment, trimming, normalization or fitted output gain. All 159 H0 golden arrays reproduced exactly; all outputs were finite. RMS improved on 7 and worsened on 64; peak error worsened on 63. There were 88 byte-identical output records. Existing peak passes remained 53→53. All 61 all-time F0 records and all 18 silence records retained exact H0 audio (these groups overlap).

Both prospective screens fail: strict nonregression fails on 66 records; the engineering screen fails on 64 records, and zero eligible nonsilent records improve both RMS and peak by at least 1%. Maximum RMS error increase is 0.0704433561837329 FS (`r44100/p256/F100_before65/expired_wake`); maximum peak error increase is 0.7204535380005836 FS (`benchmark/44100/F100_C100_G0`). The result rejects this coordinate law on known selection evidence. It is not independent validation or a product change.

Evidence:

- `run.py`, `CANDIDATE.cpp`, `PROTOCOL.json` and `OUTER-FROZEN-BEFORE.json`: outer script/source/protocol frozen before native candidate execution.
- `trial/FROZEN-BEFORE.json`: prospective hashes of runner, H0/H1 sources, bridge/public math, inputs, references, goldens, protocol, records and SDK headers. Frozen hashes rechecked after rendering; outer hashes also rechecked.
- `trial/H0.cpp`, `trial/H1.cpp`, `trial/H1.patch`; `trial/build/{H0,H1}/` and `trial/BUILD.json`: exact source, patch, compiler commands, logs and native dylib hashes. Strict `-O3 -fno-fast-math -ffp-contract=off -fno-associative-math` builds.
- `trial/RECORDS.json` and `trial/RESULTS.json`: full indexed dataset and every per-record raw RMS/peak/error/pass/sample-hash metric.
- `trial/audio/{H0,H1}/000.npy.gz` through `158.npy.gz`: all 318 lossless indexed native arrays. Content-addressed hard links in round3/audio-store are checked against SHA256 of decompressed exact NPY bytes.
- `trial/SUMMARY.json`, `SCREENS.json`, `ALL-STRICT-FAILURES.json`, `ALL-ENGINEERING-FAILURES.json`: summary, both screens and complete failure lists.

Reproduce with `/Users/cnolet/Documents/New\ project\ 2/focus-dynamics-mpc/.venv/bin/python run.py` from this folder only after choosing a new trial destination (the runner deliberately refuses frozen-output overwrite). No fresh reference rendering, whole-wrapper/MPC parity, CPU or device validation was performed. Original repositories, shared source, SDK and product DSP were not modified.

Candidate SHA256: `7bf1ea7aa6bc4ce564be691edcd2519442584d6f37b20d119b418a68cc815a1b`.
