# Latency audit: onset and peak are different measurements

No significant probe/control onset lag or advance was measured in any of the 54 tested conditions for actual FATSTACK, the reference, accepted native FATSTACK or the experimental native candidate. This statement uses the fixed 6.25e-9 FS threshold and the known input sample; it is not a claim of zero latency for every possible signal, setting or device.

The independent audit recalculated all 216 probe/control onset, prefix and peak results from their original WAVs and matched every recorded value. All 108 actual FATSTACK files also independently matched accepted native output byte-for-byte. No new audio was rendered.

## Coverage and reported host latency

Three sample rates (44.1, 48 and 96 kHz), three block sizes (64, 127 and 128), Color 0/25/100%, Fatness 0, normalized Gain 0.5, and warm/cold startup give 54 conditions. Each role has a pulse and matched control: 108 full raw recordings. The pulse is 1/16 FS. Warm startup uses a continuous right-channel 1 kHz tone and a left pulse at 2Fs+17; cold uses a left pulse at sample 17.

Both actual VST3 hosts reported latency 0 for all 108 files per plugin. Latency compensation was disabled. Native render APIs do not expose reported latency; the actual candidate VST3 and MPC hardware I/O were not measured.

## Measured onset and pre-onset differences

| Role | Significant onset offset | Exact first difference | Nonzero prefix conditions | Maximum prefix difference FS |
| --- | --- | --- | ---: | ---: |
| Actual FATSTACK VST3 | 0 samples:54 | 0 samples:54 | 0 | 0 |
| Sausage Fattener VST3 | 0 samples:54 | 0 samples:27; −17 samples:27 | 27 | 5.03901569675e-16 |
| Accepted native FATSTACK | 0 samples:54 | 0 samples:54 | 0 | 0 |
| Experimental native candidate | 0 samples:54 | 0 samples:54 | 0 | 0 |

The 27 reference prefixes with an exact early difference are all cold cases. Their maximum difference is 5.03901569675e-16 FS and maximum prefix RMS is 2.45713547015e-16 FS, far below the fixed significance threshold. They remain recorded discrepancies. Their physical cause is not established by this study, and exact first-word differences are not equated with audio transport latency.

## Response peak location

All roles peak at the input sample in 45/54 conditions. The remaining nine conditions are cold **44.1 kHz**, across all three block sizes:

| Color | FATSTACK peak offset | Reference peak offset | FATSTACK time | Reference time |
| --- | ---: | ---: | ---: | ---: |
| 0% | 366 samples | 366 samples | 8.29932 ms | 8.29932 ms |
| 25% | 346 samples | 346 samples | 7.84580 ms | 7.84580 ms |
| 100% | 329 samples | 330 samples | 7.46032 ms | 7.48299 ms |

The significant response still begins at the known input sample in all these cases. The later maximum measures response shape; it is not evidence for inserting an equivalent fixed transport delay. The one-sample peak-location discrepancy at Color 100% is retained. All 48/96 kHz peak offsets are zero in this stimulus set.

## Phase and group delay

The diagnostic response is the left probe-minus-control signal divided by the known pulse amplitude, extracted at the known input frame. Phase is unwrapped only within contiguous valid-magnitude segments. With angular frequency ω=2πf/Fs, −dφ/dω has units of samples. An independent central derivative agreed with the saved group-delay values in 27 concrete frequency examples.

For warm 48 kHz, block 128, at the sampled frequency 1000.16661113 Hz:

| Color | FATSTACK group delay, samples | Reference group delay, samples |
| --- | ---: | ---: |
| 0% | 0.571005464452 | 0.571005580008 |
| 25% | 0.292459126507 | 0.29239277187 |
| 100% | -0.871860626448 | -0.871850110957 |

These finite-tail, signal/history-specific frequency diagnostics do not establish a globally linear time-invariant system. Group delay and phase, including negative local values, are not substituted for measured causal onset or transport delay.

## Candidate timing and scope

The experimental native candidate changes none of the 54 significant onset offsets, exact onset offsets or peak offsets relative to accepted native FATSTACK. Its prefixes are also exactly equal to controls. These timing results do not rescue its failed sonic trial: that candidate failed 8/9 broader accuracy gates and remains rejected.

Every raw sonic score retains all original stereo sample positions, prefixes and tails without alignment, latency compensation, fitted shift, padding, trimming or fitted gain. Probe/control subtraction and known-onset extraction are diagnostic only. No apparent lag was corrected or attributed to an intentional delay.

This study does not measure MPC physical I/O, sound-card or DAW round-trip latency, the actual experimental candidate VST3, or every possible parameter/input history.

## Recovery and audit chronology

The original analysis command timed out at the root-reported 60 seconds with exit 124, without a RESULTS receipt. All 415 partial files remain in the original analysis directory, explicitly marked incomplete and hashed in ANALYSIS-TIMEOUT.json. The recovery changed only the output directory to analysis-complete plus explicit authorization/source pin checks; numeric math, input data, roles and thresholds were unchanged. It completed under the longer nonblocking timeout.

The source/formula review was recorded before a complete result existed. The independent WAV audit is explicitly post-hoc: completed-result counts were read before its separate source was saved and run. All source, original failure, recovery and final result hashes are retained in SUMMARY.json and the final review receipt.
