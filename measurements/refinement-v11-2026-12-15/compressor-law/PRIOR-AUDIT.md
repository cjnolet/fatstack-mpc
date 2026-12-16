# Separate-log compressor audit, before scalar evaluation

This is a bounded read-only source/report audit of tools, current own source,
and retained v4–v10 studies. It is not proof against every algebraically
equivalent graph in the full Git history. No prior exact separate public
log(E) and log(T) compressor graph was found in the audited source or reports.

| Prior test | Exact scope and retained outcome |
| --- | --- |
| v4 dynamics | Standard linear threshold target, accepted measured-F0 P² ratio normalization, current public negative-power gain. P powers 0/1/2/3 compared; P² selected from held material. Attack fits vary with Fatness, so attack was not retuned. Coordinate warning explicitly says normalization and detector calibration must be rederived together if moved. |
| v5 dynamics | Peak, squared-power, linear-gain and log-gain followers. The log model is standard log2(level/threshold) **before** smoothing, then public exp2(-.9*state). Its mean independent quiet RMS 2.864e-4 FS versus production 5.708e-8 rejects that different topology. Float-state candidate also rejected. |
| v8 dynamics-isolation threshold_arithmetic.py | Two target laws (standard dB and public-fast dB) × four smoother arithmetic graphs, while keeping the same envelope, P² ratio and public pow. No law fits all 11 narrow conditional thresholds. Not a split-log test. |
| v8 temporal-separation | F-only transition has substantially larger error than later key-only events; current relative threshold fits13/15 intervals and envelope38/39. Uses older final-round-only inference, with12 incompatible queries preserved. Not used as exact R evidence here. |
| v8 precision-witness reduction-first | Exact all-float common ranges support reduction-first, makeup, L, C order at all2664 points. Source207 traced E/T/R available. Eight threshold models match at most520/551 transient points; current matches1075/1225 primary predicted-makeup-settled points.140/1195 own-control fully settled points still mismatch. These all-float ranges are used separately here without a public-output-lattice restriction. |
| v10 startup bounds | Three attacks × two Gain boundaries leave1631/4072 full reference failures; half4094/4094 passes. |
| v10 reciprocal | Negative-.9 power versus positive+.9 power of double or float reciprocal;1593–1596 failures remain. |
| v10 release/clock | A global detector factor, free initial attack state,18 float-envelope combinations and one-sample delay fail. Rejection is conditional on the previous public ratio-power law. |
| v10 operation order |4 public log internal orders ×3 public exp internal orders, all on float(E/(T*P²)); no failure closes. These alter internal polynomial/FMA order, not separate logarithm arguments. |
| v10 standard-log | Four standard-log/public-exp hybrids keep float(E/(T*P²)); only74/1631 old failures close. Exact F0 R screen H1 improves636/642 active distances but matches0/642. |
| v10 complete standard-log | General source callsite change only;88-row trial rejected. F0 improves, F71 hot rows, F100 temporal and all positive-Color means regress. Mean RMS1.76998e-6→3.01274e-6FS; no broader522-row run. |

The new data-selected question is whether the public approximate logarithm's
nonadditivity, with normalization placed on a particular operand, explains both
F0 and positive-F reduction. The experiment retains E, threshold state, P²,
attack/release, source unity branch and every constant. No exponent, calibration,
target or output gain is fitted. A failure of these fixed graphs is retained;
it does not authorize an adaptive exponent/threshold sweep.
