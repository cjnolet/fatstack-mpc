# FATSTACK all-four-knob history regression

The frozen FATSTACK 0.2.6 VST3 passes the predeclared practical cross-history criterion in all 162 meaningful windows: every raw stereo maximum error is at most 1e-6 FS. The worst is 2.98023223877e-8 FS. This suite measures FATSTACK behavior only; it makes no Sausage Fattener equivalence claim and introduces no history lookup table or DSP change.

## Frozen experiment

`FROZEN-BEFORE.json` was written before any of these outputs existed. It pins the source (`c6f67baa4009195b02f52ef749c23173df394e5e8076b35b53e7954ca5ac9167`), actual plugin executable (`0a162d987e0995a6db562529514728681937e189944463c2c4b5874569120e24`), copied host, generator/analyzer, plans and inputs. `RENDER-PROVENANCE.json` records the commands and all 72 output WAV hashes. No reference plugin was loaded.

All 72 renders use block size 128, rates 44.1/48/96 kHz and one continuous stereo input. A seeded float32 50 ms period is tiled literally, containing 20, 40, 60, 100, 140, 220, 340, 620, 1060, 1940, 3460, 6940, 9980, 14660 and 19980 Hz. Peak input is .223 FS. The complete input/output files are retained locally (24.25 seconds plus 17 frames each); scored windows have byte-identical input samples.

The six final tuples below are `(Output dB, Fatness %, Color %, Gain dB)`:

| Set | Final tuple |
| --- | --- |
| 0 | `(0, 0, 0, 0)` |
| 1 | `(0, 0, 11, -7)` |
| 2 | `(-6, 50, 55, +7)` |
| 3 | `(0, 100, 100, 0)` |
| 4 | `(-3, 13, 27, -12)` |
| 5 | `(+6, 80, 88, +12)` |

Each final tuple has four histories: final throughout; all-minimum `(-24,0,0,-24)`; all-maximum `(+6,100,100,+24)`; and final→minimum→maximum→minimum→final. All four parameters are explicitly sent at .75, 1.5, 2.25 and 4 seconds, including no-ops. The final event is at 4 seconds. No full final tuple duplicates either extreme; individual endpoint duplicates are recorded in the lock.

Predeclared .25-second windows starting +2/+10/+20 seconds after the final event are compared with the static history at the same absolute input position. These are 162 nonstatic comparisons; 54 static-self comparisons are retained separately. Comparisons use raw stereo samples with no alignment, phase correction or gain fit. The declared acceptance is a maximum difference of 1e-6 FS for every meaningful comparison.

## Cross-history results

The independent audit compares float32 values as literal uint32 bits, including the sign of zero. Here numerical equality and bitwise equality coincide: no numerically equal samples had different bits.

| Rate | After final | Worst max FS | Bitwise-equal windows | Bitwise-equal channel samples |
| --- | --- | ---: | ---: | ---: |
| 44.1 kHz | +2 s | 1.86264515e-9 | 16/18 | 396896/396900 |
| 44.1 kHz | +10 s | 0 | 18/18 | 396900/396900 |
| 44.1 kHz | +20 s | 0 | 18/18 | 396900/396900 |
| 48 kHz | +2 s | 2.32830644e-10 | 16/18 | 431997/432000 |
| 48 kHz | +10 s | 0 | 18/18 | 432000/432000 |
| 48 kHz | +20 s | 0 | 18/18 | 432000/432000 |
| 96 kHz | +2 s | 2.98023224e-8 | 11/18 | 863987/864000 |
| 96 kHz | +10 s | 1.86264515e-9 | 13/18 | 863992/864000 |
| 96 kHz | +20 s | 1.45519152e-11 | 15/18 | 863994/864000 |

Overall, 143/162 complete windows and 5,078,666/5,078,700 channel samples are bitwise equal. There are 34 differing channel samples. The mean window RMS error is 2.11513075096e-12 FS. The largest absolute RMS level difference is 4.65384435360e-11 dB. The largest measured tone amplitude difference is 2.48355316045e-12 FS; the largest absolute tone level and phase differences are 3.52603445170e-10 dB and 2.17261943806e-9 degrees. `RESULTS.json` retains every window, signed level differences, tone amplitudes/phases, ULP distances and complete recording hashes.

## Separate temporal behavior

Equal output across histories at the same absolute time does not establish a time-invariant periodic steady state. The frozen suite also compares byte-identical input windows within each individual history, and those output windows can differ substantially more. Both observations must be retained.

For example, set 5 with the static history yields these raw maxima:

| Rate | +2→+10 s max FS | +10→+20 s max FS |
| --- | ---: | ---: |
| 44.1 kHz | .00136661530 | .00107967854 |
| 48 kHz | .000701189041 | .000671029091 |
| 96 kHz | .00354635715 | .00472664833 |

The 96 kHz +10→+20 second comparison has RMS difference .00125723246 FS, despite an RMS level difference of only −.0000869935 dB. These differences are measured internal temporal evolution; this experiment does not identify the cause. They are reported separately from the predeclared cross-history acceptance and prevent an unqualified claim that output depends only on current controls and current periodic input.

## Independent integrity audit and limits

`tools/audit_fatstack_static_contract_v7.py` independently rechecks all pre-render frozen files, all 72 complete WAV file/audio hashes, every cross-history raw maximum/RMS, every within-history maximum, and the literal input/output bits. Its report is `INDEPENDENT-AUDIT.json`. All checks passed. The frozen experiment generator/analyzer was not revised after observing output.

This finite six-tuple, three-rate, four-history, one-input regression supports practical history independence at matched absolute times. It is not a universal mathematical proof, a proof of periodic time invariance, or a reference-plugin exact-match result. No DSP source, frozen artifact, device, Git configuration or reference plugin was changed by the experiment. Generated WAVs and the copied host remain local; the checkpoint contains tools, plans, hashes, metrics and this report.
