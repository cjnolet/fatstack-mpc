# Predeclared period256 addendum

Declared before ANY clock/guard inputs or outputs are generated. The main
clock/guard packet and all its protocols/results remain unchanged. After its
five stages complete successfully, inspect every one of its 36 complete raw
files (all3roles × all3contexts × bothColors × bothrepeats), without selection.

For each full/fixed conditioning/middle/tail window, retain LEFT mean/RMS/peak
by GLOBAL sample phase modulo256. Also retain all same-window positive-lag
self-comparisons and sign-negated self-comparisons at the FIXED lags
32,64,128,192,194,256. Compare every overlapping sample, Float32 word equality,
numeric nonzero/peak/RMS differences; do not trim a favorable stationary
segment. Signed-zero word differences remain visible. No winner lag is chosen.

These are descriptive within-record periodicity contrasts; they are NEVER
latency estimates, shifts applied to another recording, or raw accuracy/model
corrections. Existing prior V11 period256 is the reason for this preset lag.
Mean phases modulo128 can cancel an alternating period256 component, so the
additional256 table prevents that projection from being overlooked.

Pin the supplemental source/protocol and main source lock BEFORE reading any
new clock/guard numerical output. Reuse main packet's full canonical58/HEAD,
host/native/plugin/runtime checks before/after and require all five successful
stage receipts. Preserve all original data/source/receipts. One attempt,
preserve errors; no reference run, model/grid, fitting, new input, production
change or endpoint/private-clock assertion. No scientific pass threshold.
