# Color decay provenance, independent snaps and bounded sensitivity

The exact96kHz decay0.99896240234375 in the current Color EQ controller was
inherited from the Fatness-makeup recovery. The audited lineage does not establish
an independent, unique measurement of the Color frequency/gain decay. This is a
confidence correction, not evidence that the inherited value is wrong.

## Provenance

- `sample-accuracy-2026-12-14/dynamics/README.md` and
  `fastapprox_helpers/recover_makeup_decay.py` isolate Fatness makeup using a
  constant-F0 baseline and quiet noise. The recovery searches64-word-spaced
  Float decay candidates, then validates three directions at each rate. Its
  neighboring-grid rejection supports that makeup recurrence; it is not a
  one-word-resolution Color-EQ decay measurement.
- `sample-accuracy-2026-12-14/gain/README.md` reuses those anchors and validates
  Input Gain separately. The Color-dependent limiter-knee study also uses the
  anchors with its own isolated nonlinear reconstruction. Neither identifies
  the frequency/gain EQ controller's decay independently.
- `tools/research_sample_linear.py::color_smoother_validate` hardcodes the three
  anchors. `linear/control_float_helpers/helper.c` simulates131072frames with
  those values and a stagnation snap, then reports its OWN final control states.
  Subsequent spectral validation uses final transfer coefficients. These are
  Color-specific consistency tests, not a recovery of the reference's private
  transient control states or exact decay bits.
- The earlier576-case Color study varies several nominal alpha expressions and
  arithmetic/update choices jointly. In its precision2 FMA/snap branch the
  hardcoded decay is used regardless of alpha_mode. That study does not supply
  a uniquely selected Color frequency/gain anchor.
- `docs/MODEL-V2.md` says the Color recurrence is consistent with the public
  pattern and still leaves coefficient errors. Later no-snap proposals and the
  present076 source explicitly retain the canonical per-rate decay.

The nominal Float10ms exponential is0.9989588856697083, bits0x3f7fbbc5,59Float
words below the inherited0x3f7fbc00. Their equivalent real one-pole time constants
are10.000096ms and10.034006ms. Neither the nominal label nor a selected endpoint
alone identifies the private coefficient formula.

## Source controls and isolation

All work is in this follow-up folder. Original063, the original32 SNAP rows and
the completed100-agent receipts remain byte-identical. A copied oracle exposes
separate Float frequency/gain decays and independent snap bits; all target math,
decoded parameters, first-positive snapshot, coefficient updates and clocks are
otherwise inherited.

The unmodified branch reproduces original063 endpoints and all1092Float words
from12actual OWN full-processor traces. Independently compiled frequency-only
snap/C100 and gain-only snap/C25-above processors match91trace words each. A
third full processor changes only the two Color decay multiplicands to the
nominal value, leaving Gain/Fatness/knee decays intact; it also matches91words.
Accelerated and unaccelerated endpoints agree for every tested snap/decay case.
This validates the OWN diagnostic extraction, not reference identity.

## Fixed-global snap comparison

The32-case factorial crosses independent frequency/gain snaps, four amplitude
nodes and two clocks at fixed globals40/6680/3.219/1.893/8. There is no calibration.
For publicDb(gain/2), EVENT clock:

|Control snap|Exact endpoint fields/30|Squared word loss|
|---|---:|---:|
|Neither|13|1031708|
|Frequency only|16|147228|
|Gain only|13|805404|
|Both|20|70684|

Both snaps remove a substantial compensating-target error without changing any
physical constant. They do not solve all six endpoint conditions. Every snap
choice leaves its same-amplitude/clock early trace through2048 unchanged, so
snap alone cannot explain the localized512-sample difference.

The original366 reported for the best fixed snap row is L1, not the parent's
squared objective. It must not be compared directly with the parent's optimized
3408squared loss. Full raw offsets and both loss types remain recorded.

## Bounded decay diagnostic

Twelve predeclared alternatives cover the nominal10ms value, its isolated use in
frequency/gain, one-word local neighbors and adjacent64-word anchor-grid blocks.
They run in two fixed source graphs, with no decay/physical-parameter fitting.

The mode0 anchor model's secondary b0 quotient difference is about32.56units of
2^-23 at512samples and−0.13at2048. Replacing both decays with nominal10ms leaves
the512difference unchanged but creates about31.87units at2048. A +64-word decay
in the mode0 graph fixes512 while retaining2048, demonstrating a Float-lattice
alternative rather than uniquely identifying the decay.

With publicDb(gain/2) at the inherited anchor, the512difference is already only
0.56unit and2048about−0.13; the amplitude graph removes that debt without a decay
change. One-word decay changes can alter many held endpoint fields while leaving
the early b0 curve identical. These comparisons use a public first-difference
quotient, not observed private b0 coefficients, and are secondary diagnostics.
There is no basis here to replace the Color decay with nominal10ms or to claim
that a different exact Color decay has been recovered.

## Two additional amplitude nodes

A separate immutable phase adds direct publicPow(10,Float(gain)*.025) and Double
sqrt(Double(publicDb(Float(gain)))); each has eight snap/clock cases. All original
32endpoint/control rows reproduce exactly. Two additional BOTH-snap full OWN
processors match91trace words each, and every new acceleration comparison passes.

Direct publicPow with BOTH snaps predicts all five Color25zero→25 endpoint words
exactly at unchanged physical globals, but retains errors elsewhere:18/30fields,
squared loss99620. Double sqrt has11/30fields and squared loss43708, still with a
Color25b0 error. Neither node matches all six histories or establishes an audio
fix. These nodes were studied previously in other graphs; their new coupling to
first-positive snapshots and independent snaps is the scope of this phase.

## Limits

Color15 is excluded from all fitting/scoring here. No reference host, binary
inspection, audio shift, fitted delay/gain, primary normalization, coefficient
lookup, product/Git/SDK or device change occurs. No new agents were spawned.
Endpoint targets are chosen conditional witnesses, not unique private storage.
The parent owns physical calibration, complete audio validation and any runtime
promotion. A syntax-only first attempt at the decay driver is retained with its
correction record; it executed no experiment and changed no hypothesis.

Files include SNAP-RESULT, DECAY-RESULT, source verification records, and the
separate amplitude45 phase. All failures and all original comparison rows remain.
