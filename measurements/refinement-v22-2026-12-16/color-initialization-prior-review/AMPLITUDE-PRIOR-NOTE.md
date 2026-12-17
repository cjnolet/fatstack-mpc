# Earlier bounded EQ-amplitude prior note

V6 `color-target-constraints/FINDINGS.md:52–58` explicitly places `public_db(gain/2)` outside its conditional amplitude box for every Float gain state between deterministic no-snap hold and8dB. Lines79–84 explicitly retain the limitation: the target-current self-correcting32-add bound does not apply to a previous-target cumulative law, and the half-gain public dB function is not globally excluded.

V3 `research_sample_linear_v3.py:39` includes amplitude3 `fatstackMath::exp2(float(db)*.08304820237218406f)`. Its declared320 configuration source at234–260 includes all amplitude0..3 values in the C100 anchor screening. This note does not claim exact-word equivalence to `fatstackMath::decibels(gainDb*.5f)`, nor that this option reached a complete audio candidate. No numerical equivalence or fresh result was computed.

The named V4/V6/V8 Float-target variants instead explicitly use `sqrt(fatstackMath::decibels(gainDb))`, a distinct source expression. That existing coverage is not repackaged as a new graph. No alternate candidate is constructed here.
