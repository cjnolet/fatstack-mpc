# Measured latency: no significant onset offset in the tested conditions

Both current VST3s report zero latency with compensation disabled. Across
44.1/48/96 kHz, blocks 64/127/128, Color 0/25/100%, and warm/cold startup, all
54 conditions have zero signal-significant onset offset for the actual plugins,
accepted native model and rejected native candidate. The fixed threshold is
6.25e-9 FS. All 108 actual FATSTACK recordings reproduce native output exactly.

The reference has tiny pre-impulse changes in 27 cold conditions, reaching
5.03901569675457e-16 FS. These remain in complete raw scores. Significant onset,
exact word onset, host-reported latency, response-peak offset and frequency-
dependent group delay are separately retained. No sample alignment, fitted
delay or correction enters any primary comparison.

The later impulse peaks occur only in cold 44.1 kHz cases. At Color 100%, the
reference peak is 330 samples after input while FATSTACK peaks at 329; both
responses start at input sample zero relative to the known impulse. The peak
mismatch remains open and does not justify a fixed transport-delay adjustment.
No onset/peak timing changes arise from the rejected native candidate, whose
sonic trial fails eight of nine gates.

See the [independent full report](../latency-check-review/REPORT.md) for the
216-pair WAV audit, all coverage counts, phase/group-delay examples and scope.
[Complete results](analysis-complete/RESULTS.json) and every frequency CSV table
are retained. The original 60-second external timeout and its partial files
remain explicitly incomplete; the successful recovery changes only output path
and provenance guards, using the same frozen math and rendered WAVs.

[MPC wrapper notes](MPC-WRAPPER-SOURCE-AUDIT.md) are source-only. No MPC hardware
I/O, device compensation, actual candidate VST3 or oversampling path is claimed
measured. No installation or restart occurred.
