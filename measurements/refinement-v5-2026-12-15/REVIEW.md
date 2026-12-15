# Frozen v0.2.5 production review

No blocking source defect was found in the reviewed candidate. The evidence
supports an idle/reentry improvement; it does **not** establish a sample-accurate
or exact match to Sausage Fattener.

Production `plugins/Fatstack/src/Fatstack.cpp` is byte-for-byte identical to the
locked candidate, SHA256
`6fd286c1f4768fdfc87805a5164559564360b8c59b7d6a594540f39715e1b1ee`.
The unchanged public-math header is
`045045860b5fbb610c57577b8781e4450ddf5c80eace18657dce2f45b2df6ed4`.
The diff against the selected keep-state prototype contains only the declared
strict threshold, exact nominal Output anchor, removed unused reset branch,
comments and version metadata. Rejected HP/arithmetic/dynamics changes and the
conditional Color endpoint models are absent from production.

The six stereo gates use bounded chunks of at most 64 host frames. Both input
channels are copied before output is written; mono fallback and in-place use
are safe for the declared one/two-channel contexts. Per-sample controls are
captured before stage processing. Controls and the envelope continue advancing
while stages sleep; filter audio history is retained. Callback code adds no
heap allocation or locks; fixed local buffers use approximately 12 KiB of stack.
The exact-source ASan/UBSan reports cover the established regression plus
partial chunks, idle/reentry, zero-frame calls, I/O combinations and canaries.
These checks establish runtime properties, not reference-audio equality or an
MPC CPU deadline guarantee.

The hexadecimal threshold equals public `decibels(-100.f)` exactly. Independent
float-neighbor measurements at 44.1/48/96 kHz show that equality stays inactive
and the immediately larger float activates, for left-only and dual-channel
inputs. The Output correction applies only at the exact normalized 0 dB anchor;
adjacent automation values retain ordinary mapping. Internal-stage precision,
per-stage threshold ownership, retained state on every history, and the combined
HP normalization remain measured-model hypotheses.

I independently recomputed all 90 fresh native recording rows from 180 output
WAVs. Complete raw maximum/RMS, sample hashes, tolerance counts and pass flags
match the report. The 15 inputs, six plans, 90 reference hashes and all candidate
lock dependencies remain unchanged. Across 72 audio cases, mean RMS decreases
68.733% and improves in 72/72. Maximum error improves in 38, regresses in 14,
and ties in 20; the largest increase is 7.45058e-8 FS. The global maximum stays
0.005650878 FS and only 18/72 audio cases meet the 1e-6 maximum-error tolerance.
The 18 named-silence controls are separate. Six odd-block audio cases improve
RMS, while their worst maximum increases slightly; that result is also retained.

The corrected reused regression reports all strict regressions: RMS improves
307/549 and regresses 242/549; maximum improves 173, regresses 95 and ties 281.
All 549 audio cases fail 1e-6. Candidate-versus-parent changes are bounded by one
audio-float ULP on that cohort; this does not mean reference errors are one ULP.
The frozen before/after common provenance fields agree. Earlier original-gate
reports remain valid only for their explicitly frozen sources.

The reviewed HP, dynamics and Color reports retain their rejected results and
conditional scopes. No unsupported whole-plugin sample-equality claim was found
in those reports. Native core results must remain distinct from actual rebuilt
VST3 checks and MPC build/device checks; none substitutes for the others. This
review changed only this document and performed no Git, installation or device
operation.
