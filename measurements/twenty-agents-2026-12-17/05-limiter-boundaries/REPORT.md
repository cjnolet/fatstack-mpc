# Agent 05: isolated limiter audio boundaries — rejected

The single frozen candidate fails the declared complete-record nonregression gate. All 141 known selection records were compiled and rendered from private owned current-main source. All 114 baseline anchors reproduce their current-main cached native arrays word for word. Every output is finite. No product, Git, device, shared-source, or reference changes were made.

The candidate backports only the later H2 limiter audio factorization at identified measured rates (44.1/48/96 kHz): bounded Float input, bounded Float drive by limiterInputGain, unchanged double `tables.limit(double(driven)*ceiling,knee)`, then Float output. The helper exactly copies H2's finite Float-range saturation guard. The fallback path remains unchanged. Limiter table storage, interpolation, scalar internals, ceiling and knee controls remain double; the preceding compressor and all preceding stages remain unchanged. This is distinct from the rejected first-round all-Float limiter scalar/table graph, and is not a whole-H2 substitution. See H1.patch.

The entire original stereo recording is scored. No fitting, alignment, normalization, trim, or special-case corrections were used. These 141 conditions are known selection data, not unseen validation.

| Result | H0 baseline | H1 candidate |
|---|---:|---:|
| Complete records passing max error <=1e-6 FS | 49/141 | 49/141 |
| Mean of record full-stereo RMS errors | 0.0012466416238060875 | 0.0012466400757386539 |
| Worst full-stereo maximum error | 0.20731866359710693 | 0.20731860399246216 |

123/141 complete arrays change. Raw RMS improves on 85, regresses on 38, and remains equal on 18; raw peak error regresses on 17. Fifty-two records fail at least one nonregression condition. The 27 matched Gain0 benchmark records alone contain 13 RMS regressions and four peak regressions, with 16 failing the combined gate. Benchmark passes remain 3/27. The mean RMS difference is about 1.55e-9 FS across all records, which does not establish an audible similarity improvement. Every regression is retained in REGRESSIONS.json; RESULTS.json contains every raw score, exactness result, and output hash. CHANNEL-METRICS.json adds full-length L/R RMS/max/pass values; COHORT-SUMMARY.json reports rates and cohorts separately.

FROZEN-BEFORE.json seals source, patch, runner, protocol, records, compiler bridge/header inputs, input/reference files and all reused goldens before compilation or audio outputs. The raw baseline SHA256 is bebedec73e662b133d753cf9fd158788d7734a311f5c66e1614b392fe77102dd. Source/protocol/input hashes were rechecked after evaluation. BUILD.json records complete strict native compiler commands and library hashes; both compile logs are retained. A one-second initial command timeout interrupted the original invocation before compilation completed. execution.log records that empty interrupted invocation. resume.py executes the unchanged frozen run.py build/evaluation portion, and resume.log preserves every completed record and the full summary. No hypothesis or protocol changes followed the interruption.

The complete Float32 native arrays are audio/H0/000.npy through 140.npy and audio/H1/000.npy through 140.npy. Array index maps directly to RECORDS.json, RESULTS.json and CHANNEL-METRICS.json. These are owned raw-source native harness results; no actual VST3 wrapper, CPU, unseen or device validation is claimed. The fallback outside identified measured rates was preserved in source but not exercised by these records. No second candidate was attempted, and no promotion is recommended.
