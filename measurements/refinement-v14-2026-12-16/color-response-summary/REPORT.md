# Post-hoc localization of the Color response error

This calculation follows the frozen experiment and its 400 failed absolute
stationarity-bin checks. Root first inspected these grouped values with an
inline tool calculation, then saved the same calculation as `summarize.py`.
This is explicitly post-hoc description, not a predeclared validation or a
replacement acceptance rule. No model, waveform, source gate or threshold changes.

All 55,296 rows of the hash-bound `transfer.csv` are used. The input is already
the secondary Color/matched-Color-zero complex response. Comparing its two
periods asks how much drift remains after the common C0 response is divided out;
it does not observe an original private node. The original 400 absolute-response
stationarity failures remain failures.

The maximum reference relative-Color period change is 0.01215937 dB and
0.1149871 degrees at 96 kHz, immediate startup, Color 12.5%, around 20–22 Hz.
The corresponding maximum over every H2 group is 0.00001908643 dB and
0.0001410002 degrees. The reference variation therefore does not all cancel
through C0. This does not uniquely identify its physical cause or exclude
common-path/finite-precision interaction.

The table compares the two products' Color/C0 responses. Each entry is the
maximum absolute magnitude difference over all three rates, 96 frequencies,
both measured periods and both channels at the full input level. It retains
startup histories separately; the maximizers need not be the same frequency.

| Color | Immediate maximum dB error | Silent-first maximum dB error |
| ---: | ---: | ---: |
| 12.5% | 0.05232023 | 0.04930524 |
| 25% | 0.25798240 | 0.01015125 |
| 50% | 0.00266872 | 0.00024181 |
| 75% | 0.00058663 | 0.00008540 |
| 100% | 0.00010790 | 0.00009395 |

The largest immediate Color-25 magnitude error occurs at 96 kHz/20.5 Hz. Its
largest phase error is 1.516120 degrees at 95.5 Hz. These observations support
prioritizing the low-Color numerical/state mechanism. A different universal
EQ family, a global gain adjustment or a table of fitted endpoints is not
justified by this result. No production change is selected.

`RESULTS.json` retains all 144 period-comparison groups and 72 cross-product
groups, their observation counts and maximum locations. The original complex
values, every primary complete raw recording score and all failed guards
remain in the experiment. C0 is a self-ratio; its apparent equality says nothing
about whole-plugin unity or equality.
