# Closed accepted-core static localization

The pictured 96 kHz static mismatch is strongly associated with Color 25 and
startup history. It is already large at Fatness 0. Fatness-only matching is much
closer at the same Gain, and the effect is substantially smaller at 48 kHz.
These matched controls localize the remaining behavior; they do not identify a
private filter, coefficient law, processing stage or replacement algorithm.

This is a reduction of the completed accepted raw 209 proof only. No audio,
candidate output, DSO, fresh/held-out data, reference measurement or new trial
was read or executed. All 150 fixed-Gain static rows, their 450 original window
rows and their complete source metadata are retained without outcome filtering.

## Exact matched controls at 96 kHz, immediate startup

Gain normalized .5 is nominal 0 dB; own Output is nominal 0 dB. The public grid uses
five Fatness and Color settings 0/.25/.5/.75/1. “G2” in these filenames is grid
index 2, not +2 dB. All cases below use the same recorded input path and block 128.

| Fatness | Color | Complete peak error FS | Complete RMS error FS | Complete reference RMS FS | Error/reference RMS dB |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0% | 0% | 5.96046e-8 | 1.06998e-10 | .214224 | -186.030 |
| 0% | 25% | .0267018 | .00521920 | .245350 | -33.444 |
| 50% | 0% | .0000204444 | .00000123164 | .466364 | -111.565 |
| 50% | 25% | .0598740 | .00793755 | .467364 | -35.399 |

Changing only Color 0 to 25 at Fatness 50 increases residual RMS by 6444.68 times,
while reference output RMS changes by only 1.00214 times. The pictured error
therefore is not explained by an equally large change in overall output level.
The Color-only case is already large; the discrepancy does not require a
Fatness-and-Color combination to appear.

Adding Fatness 50 to Color 25 raises absolute residual RMS by 1.52084 times, but
reference RMS rises by 1.90489 times. This is not equal downstream drive, and the
larger absolute error must not be labeled a direct measure of an isolated
interaction. The reference-relative residual is actually smaller in dB for the
combined setting. These scalar metrics cannot be subtracted to recover a
component waveform or establish causation inside a nonlinear graph.

The five largest RMS errors in all 150 fixed-Gain rows are precisely the five
immediate 96 kHz Color 25 rows, across Fatness 0/25/50/75/100. Their RMS errors range
from .00521920 to .0102680 FS. Other Color positions and every row remain in
`STATIC-GRID-150.csv` and `GRID-PIVOTS.json`; no low-error control is omitted.

## Startup and comparable-rate context

For the pictured Fatness 50/Color 25/Gain 0 setting:

| Rate | History | Complete peak FS | Complete error RMS FS | Complete reference RMS FS | Post 100ms error RMS FS | Post 100ms reference RMS FS |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 44.1 kHz | immediate | .00313047 | .0000770377 | .467989 | .0000532858 | .470585 |
| 44.1 kHz | delayed | .000425186 | .0000377482 | .313347 | .0000567706 | .470586 |
| 48 kHz | immediate | .000838280 | .0000752262 | .466713 | .0000757916 | .470345 |
| 48 kHz | delayed | .000507057 | .0000396967 | .312481 | .0000597514 | .470345 |
| 96 kHz | immediate | .0598740 | .00793755 | .467364 | .00799932 | .471000 |
| 96 kHz | delayed | .00174516 | .000157475 | .312924 | .000237031 | .471012 |

Delayed records include about eight seconds of additional prefix in their
complete-record RMS denominator. At 96 kHz this makes complete error RMS 50.405
times lower, which must not all be credited to changed signal response. The
equal-duration post 100ms remainder still differs by 33.748 times while its
reference RMS is almost unchanged. The Color-only case shows the same pattern:
post 100ms error RMS is .00525982 immediate versus .000154122 delayed, a 34.128
ratio. In contrast, neutral and Fatness 50/Color 0 post 100ms error and reference
RMS are identical between the two histories.

The comparable 48 kHz pictured complete error RMS is 105.516 times smaller than
96 kHz immediate, while reference RMS differs by only 1.00139 times. Different
sample rates have different discrete input records, so this is a matched-knob
cohort comparison, not a claim of identical samples or a new rate law.

“Post 100ms” is the saved window from prefix+round(.1*rate) through EOF, including
the final tail; it is not a newly selected stationary interval. Exact bounds,
durations, word counts and absolute peak coordinates are exported. All complete
record scores stay primary. Full reference RMS is a measured downstream level
descriptor, not an internal stage-drive observation. Input RMS and internal
compression/limiter drive are not supplied by these closed metrics and were not
newly measured.

## Existing automation coverage

There are 96 records with public event lists in the 930-record accepted proof:
72 benchmark joint-control macros and 24 same-value no-op controls. None changes
exactly one knob over its entire history. The benchmark macros comprise 12
records each (three rates, immediate/delayed, block 128/63):

| Macro | Events per record | Fields whose values change over the case |
| --- | ---: | --- |
| jumps | 11 | Fatness, Color, Gain |
| ramp_forward | 550 | Fatness, Color, Gain |
| ramp_reverse | 550 | Fatness, Color, Gain |
| random_loop | 96 | Fatness, Color, Gain |
| interaction_loop | 7 | Fatness, Color, Gain |
| extremes_return | 6 | Fatness, Color, Gain |

The interaction_loop has six events that each change one value, followed by a
joint return. Across 12 records these yield 72 single-value-change events, all
inside previously mixed histories. For 44.1 kHz delayed the six steps occur at
prefix-relative frames 30870/61740/92610/123480/154350/185220: Fatness up, Color
up, Gain up, Fatness down, Color down, Gain down; joint return is at 216090.
They do not isolate one control from the original static state.

The pictured 44.1 kHz delayed jumps macro instead begins at prefix-relative
frames 1/31/63/64/65, then 16317/40131/76293/124803/192717/229761. All eleven events
change multiple values. Its known global peak at absolute frame 353175 is 151
frames after the input prefix and 86 after the fifth request. That timestamp is
not a causal-onset measurement and does not assign the error to one knob.

Exact values, every event frame, initial states, blocks, complete/window metrics
and per-event value-change annotations are retained in
`ORIGINAL-AUTOMATION-SCHEDULES.json`. The inventory describes saved value vectors,
not exclusive API setter calls. Identical-looking parameter steps do not imply
identical callback cuts or earlier state; blocks and complete timelines differ.
The 24 same-value controls supply no nontrivial single-knob automation trajectory.

## Bounds on the conclusion

Prioritize the Color-associated,96 kHz/startup-dependent static remainder when
deciding the next measurement. The Fatness-only control is orders of magnitude
closer, and Color 25 already exposes the large residual at Fatness 0. This does
not show whether the cause is Color coefficients/audio arithmetic, an upstream
state effect carried through Color, or downstream processing of changed drive.
It does not isolate the rapid multi-control macro's cause. No new numerical
graph is selected from these aggregate errors.

The closed metadata contain absolute peak/RMS and peak locations, not signed
window residual waveforms or signed window means. Their original metrics are
retained verbatim; no unavailable signed error is invented. The separately
charted signed global peak is not substituted for a complete matched-window
comparison. Exact source pins and the metadata-only reducer are provided here;
no old experiment or failed candidate is reclassified.
