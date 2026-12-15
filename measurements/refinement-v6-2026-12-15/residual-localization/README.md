# Read-only localization of the frozen residuals

The .203382492 FS maximum belongs to **rapid combined startup automation**, not
idle/reentry. Larger sustained RMS residuals also remain in the static low-Color
path. These findings guide the next experiment; they neither change the frozen
candidate nor uniquely identify one internal stage.

All diagnostics use existing c6f67baa candidate/reference recordings. No fitting,
new audio rendering, source variant, alignment or change to complete-raw
acceptance metrics was performed. All 216 audio conditions are retained; the
48 odd-block conditions reuse main inputs. The tables below use main data only
to avoid weighting those repeated waveforms again.

## Largest sample-error cluster

| Rate | Plan / input | Frame | Time | Error | Reference | Candidate |
|---|---|---:|---:|---:|---:|---:|
| 44,100 | Combined / loud chirp | 65 | 1.474 ms | .203382492 | -.729005337 | -.932387829 |
| 48,000 | Combined / loud chirp | 171 | 3.563 ms | .154151618 | .768416882 | .922568500 |
| 96,000 | Combined / loud chirp | 309 | 3.219 ms | .0815478563 | .842889965 | .924437821 |

The 44.1 kHz maximum is exactly at event frame 65, twenty samples after first
nonquiet input. The other maxima are 2.21/2.54 ms after that same event. These
three errors repeat identically at blocks 63/65/128. Neither signal is at the
hard ceiling at its maximum-error sample.

All **556 main-suite samples exceeding .05 FS error occur within the first
20 ms**; none occur near a later event or raw-input reentry. Because the same
cluster exists at 48/96 kHz, where the HP coefficients are constant, a defect
specific to the 44.1 kHz HP coefficient ramp cannot explain the entire cluster.
HP filter memory can still interact with downstream control state after onset.

This favors investigating first-wake/control-history behavior and the combined
Color/Gain/Fatness path. Joint automation does not distinguish Color initialization
from gain smoothing, compression/makeup history or soft limiting. Sub-ceiling
samples also do not prove the limiter is inactive.

## Sustained errors matter as well

| Main plan | Cases | Mean complete RMS | Worst sample |
|---|---:|---:|---:|
| F0/C0/G0 | 24 | 5.12118e-7 | 6.74725e-5 |
| F100/C0/G0 | 24 | 1.60208e-6 | 7.77245e-5 |
| F0/C11/Gain -7 | 24 | .001141059 | .029775564 |
| F19/C27/Gain +7 | 24 | .000268028 | .018071413 |
| F47/C55/Gain -7 | 24 | .0000220240 | .000923038 |
| F83/C88/Gain +7 | 24 | .0000237667 | .001278006 |
| Combined events | 24 | .001400429 | .203382492 |

About **84.68% of summed squared error lies after 100 ms**, including sizeable
errors away from later event boundaries. This is a diagnostic sample-energy
share, weighted by recording lengths/rates, not the release criterion's mean
per-recording RMS. Static F0/C11/Gain -7 contributes 44.23% of that total error
energy; the combined plan contributes 53.42%.

A useful quiet linear-path witness is the 96 kHz F0/C11/Gain -7 chirp: output
peaks are only .000314 FS, yet error reaches 1.87577e-5 FS and remains
1.68216e-5 FS after 500 ms. With static low-band tones at the same settings,
output peaks are about .27 FS while error reaches .0168433 FS; after-500ms
RMS remains .00478696 FS. These low-output, no-Fatness cases make Color/filter
state a stronger next target than hard-ceiling calibration. Gain remains a
confounded control, so this is evidence for a linear-path study rather than
proof of one coefficient defect.

## Idle/reentry is a smaller contributor here

The diagnostic defines raw-input reentry as a new above-threshold sample after
at least one second below the public boundary. In the following 100 ms, maximum
error is .00127801 FS; only one sample exceeds .001 FS, and none exceed .01 FS.
Those windows contribute .00135% of main squared-error energy. Thus they do
not explain the .203 FS maximum. Raw-input history is a proxy and does not
establish the exact sleep/wake state of every internal stage.

`RESULTS.json` retains every maximum's sample/channel, requested controls,
event distance, first-hot input timing, raw-input reentry witness and windowed
metrics. Chronological windows partition time; event/reentry diagnostic windows
can overlap. `LINEAR-PATH-WITNESSES.json` retains matched C0/Color examples.
`INPUT-HASH-AUDIT.json` verifies all 456 distinct input/output paths examined.
Reproduction: `tools/localize_frozen_residuals_v6.py`.
