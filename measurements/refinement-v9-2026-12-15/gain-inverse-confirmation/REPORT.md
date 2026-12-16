# Fresh Gain inverse confirmation — closed

**All9 frozen parameter-encoding gates pass. Complete raw accuracy is41/42
within1e−6FS; whole-plugin sample identity is not established.**

The remaining failure is44.1kHz, Gain+36dB, full input. Its complete RMS
error is 1.47799358925921e-06FS and maximum is
6.19292259216309e-05FS. H1 and H2 are byte-identical
on this anchor. The discrepancy lies in the first4096live frames; the held
window is exact. The first4096 output peak is0.9885520935058594FS in both
reference and candidate. All prefix/wake/live/tail samples remain in primary
scores. No failed case or startup was removed.

| Complete raw comparison | H1 | H2 ARM/Intel |
|---|---:|---:|
| Conditions |42|42|
| Mean recording RMS error FS |7.08287663961e-08|3.52293239706e-08|
| Worst maximum error FS |6.19292259216e-05|6.19292259216e-05|
| Within1e−6FS |39/42|41/42|
| Complete recordings bitwise exact |0/42|0/42|

| Rate | H1 within1e−6 | H2 within1e−6 |
|---|---:|---:|
|44100|11/14|13/14|
|48000|14/14|14/14|
|96000|14/14|14/14|

All42 held windows match reference bit for bit;39/42 complete live
suffixes are exact. Every complete recording retains the known reference
silence floor and small tail differences. These prevent whole-record
bitwise equality and remain included in the scores.

All six observable upper-probe recordings improve both complete and held
RMS error; all six held errors become zero. All36 anchor/lower controls are
byte-identical H1. No per-metric regression was found. All63 required
matched-instance/center guards and fixed72span diagnostics pass.

All84 native predictions were frozen before any actual audio. Each of
H1 ARM, H2 ARM and H2 Intel equals its native predictor over42outputs and
56,624,372float32 channel words. Actual metadata and output hashes verify.

| Frozen criterion | Pass |
|---|---|
|architecture_and_metadata|True|
|all36_anchors_lower_probe_byte_identical_H1|True|
|all6_observable_upper_complete_RMS_strictly_improves|True|
|all6_observable_upper_held_RMS_strictly_improves|True|
|no_complete_RMS_regression|True|
|no_maximum_increase_above_1e_minus6|True|
|no_lost_complete_1e_minus6_pass|True|
|all63_matched_history_mapping_and_center_guards|True|
|all63_fixed72_dB_span_within_point005_dB|True|

History and criteria were fixed before fresh outputs. Full and half
inputs ran in separate fresh instances, with positive-zero prefixes and
identical controls and phase. The2e−7FS pair guard applies only to the
declared linear held window. The old within-record periodicity diagnostic
is retained as an observation. The original closed64 mapping failure and
all prior failures are unchanged; this separate intervention does not
retroactively change them.

The proposed universal whole-record1e−6 gate was explicitly revised by
root before this cohort, because known44.1kHz HP-wake/F0 behavior is outside
this parameter-encoding correction. All42 threshold counts and every failed
case remain prominent above and in RESULTS.json/PROMOTION-RESULTS.json.

The candidate changes Gain inverse/desktop syncing only. Raw DSP source
is unchanged. No fitting, alignment, rescaling of primary outputs, audio
rerender, threshold adjustment, source retune or product promotion occurred.
This finite Gain study does not establish all-input/settings/plugin identity.
