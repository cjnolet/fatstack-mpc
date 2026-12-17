# Independent raw-six screen audit: PASS

Both product screens remain **FAILED**. The independent audit finds no score, word-count, cache, gate, source/compile fingerprint or runtime discrepancy. All six fresh H2 baseline buffers per screen match their accepted caches exactly. Every full-record peak improves, all three Color25 cases pass their frozen gates, and all three Color100 cases regress in full-record RMS. Passing runtime audits do not waive failed product gates.

| Graph | Fatness | C25 full RMS before | C25 full RMS after | Reduction |
|---|---:|---:|---:|---:|
| Float normalization | 0% | 0.00764697889 | 0.0004610554241 | 93.971% |
| Float normalization | 50% | 0.01052671717 | 0.0007498130729 | 92.877% |
| Float normalization | 100% | 0.01424050644 | 0.001265480068 | 91.114% |
| Double normalization | 0% | 0.00764697889 | 0.0004000329986 | 94.769% |
| Double normalization | 50% | 0.01052671717 | 0.0006815546209 | 93.525% |
| Double normalization | 100% | 0.01424050644 | 0.001194518903 | 91.612% |

All three Color100 cases regress in BOTH fixed first100ms `[0,9600)` and post100ms `[9600,624000)` windows, for both candidates. These exact windows, all per-channel scores and reference RMS were pinned before PCM access. The regression extends beyond the startup window; this is not a claim of a stationary or every-sample error through EOF. Complete values remain in the audit JSON and receipt.

All complete stereo buffers, channels, original windows and tails participate. File and raw-payload hashes, model/bridge/library/log and compile-GO links, frozen source pins, all stage audits and the admitted Python/package inventory were checked, then checked again after analysis. No producer metric, model or plugin code was imported.

The additive v1 audit result is retained. It mistakenly required each candidate row to fail a gate, which was true for the earlier screens but is false for the successful C25 rows here. Before rereading PCM, v2 was separately source-pinned to check exact individual gate agreement and the correct aggregate screen failure. No scientific score, product gate, threshold, candidate or frozen packet changed.

This is a known-data audit, not blind validation or candidate acceptance. It uses the admitted NumPy/SciPy runtime/decoder with independent direct reductions. No new model, capture, render, build, reserved data, graph change, product/Git/device action or frozen-packet mutation occurred. Phase data were not accessed.
