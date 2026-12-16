# V17 actual-H0 independent audit

**PASS: no blocker to reference recording.** Actual receipt `5cd4cc9db546cbdbb018195e6c731ff4b8c11a79b3ebf515583d2b6fa3df4bcb` is linked to the unchanged freeze, the audited native receipt, the independent source pass, synthetic controls and the actual-only authorization. Six fresh host commands, attempts and logs match the frozen jobs. All 12 metadata manifests match the public parameter IDs/order/Float32 words, events at 168000/240000, sample rate, block size, zero warmup and disabled compensation.

All 1,788 actual-role leaf hashes were verified. Every complete actual WAV data payload was independently compared with native: **983548800 Float32 sample words across 1776 stereo recordings are exact**, including signed zeros. Container headers differ between writers; this does not affect the audio comparison. All 1776 stored parity rows reproduce.

The seven actual preflight files pass their hashes, and their control/metric/timing/proxy/scalar/activity data equal the independently audited native data after only role, CSV path and compressed-container-hash fields are accounted for. No prior raw control metrics were recomputed. The 125 non-input frozen pins were rehashed; 149 frozen WAV inputs were not reopened.

This establishes actual/native H0 parity, not a Sausage Fattener match. Host zero latency remains metadata; the invariant RIGHT zero-peak offset remains an `argmax` sentinel. Exact hashes and checks are in [DATA-AUDIT-ACTUAL.json](DATA-AUDIT-ACTUAL.json), SHA-256 `87f26fe3592acbfebd34576ad1a4207a8dbc63e0fc7509be575344f010d90381`. No reference partial data was read. Only these two new review documents were written.
