# Frozen new validation: 0.2.3 versus 0.2.4

Source, input, plan, host, and plugin hashes remained unchanged. All 144 output
WAV hashes were independently checked. No model was changed after these results.
The separate `PROTOCOL.md` records the design frozen before rendering.

Across 36 new audio comparisons, 0.2.4 improves RMS in 21 cases and maximum error
in 21. Mean RMS error falls .000539489→.000514075 FS (4.71%); worst sample error
falls .0296720→.0223533 FS. Eleven cases regress in at least one metric. At the
1e-6 absolute sample tolerance, all 36 audio pairs still fail for both versions;
all 12 named-zero comparisons pass.

| Rate | Mean RMS before | Mean RMS after | Max before | Max after | RMS improved | Max improved |
|---|---:|---:|---:|---:|---:|---:|
| 44100 | .000854781 | .000778673 | .0296720 | .0223533 | 10/12 | 11/12 |
| 48000 | .000174212 | .000174057 | .00390760 | .00390760 | 8/12 | 7/12 |
| 96000 | .000589474 | .000589495 | .0213946 | .0213946 | 3/12 | 3/12 |

The 96 kHz mean error increases slightly. This is measurable progress with
regressions, not sample equality. Silence has a reference floor around 1e-18,
so its relative RMS dB value is uninformative; its absolute error passes.

`report.json` contains every raw metric, failure, worst sample, and regression.
`per-rate-summary.json` and `SUMMARY.md` provide aggregate tables. Input, source,
plan, binary, and output SHA256 records are retained beside the reports. This new
suite must remain a validation result and must not silently become fitting data.
