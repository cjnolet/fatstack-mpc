# Startup and callback-clock prior audit

Canonical209 is read only from fatstack-scalar-028 (SHA094ab6ad); staging's
top-level207 source is historical and is not used as canonical.

- V4 hp-startup compared physical frequency/Q blends, a32-frame hybrid, initial
  and endpoint/lattice variants before exact HP reconstruction. Its partial
  improvements and regressions remain historical; no such retune is proposed.
- V6 hp44100-discriminator exactly reconstructed isolated HP1 float coefficient
  starts,32 accumulated additions, held endpoints and chained DFI/FMA order.
  It tested cold impulses/guards at blocks1/31/63/64/65 and no-op events at
  frames1/31/63/64/65. Activation is at the beginning of the active process
  subchunk, so a future hot sample can wake a stage earlier within that chunk.
- V6 hp2-cold44100 exactly reconstructed isolated HP2 and a simultaneous-wake
  cascade under downstream-asleep guards. V6 hp-stage-wake then used existing
  block1 recordings to reject a shared HP phase: HP2 begins its own phase0 when
  its own input first wakes it. Reactivation keeps accumulated endpoints.
  The own-wake HP1/HP2 clocks are already in canonical209. Advancing the same
  phases on own wake is not a new hypothesis.
- V7 removing only first Color snap worsened49/70 first-frame cases and improved
  none. V7 resetting frameCount only at first raw activation failed its frozen
  combined-event discriminator. Neither resets phase on every host callback.
- V11 moving only the first Color snap to first Color-stage wake was rejected
  on822 cases: every maximum unchanged, target RMS worse. It did not change
  callback-local coefficient phase or HP kernels.
- tools/research_sample_color_schedule.py is an exact structural clock prior:
  phase=(local?n-offset:n)&31, keeping start/end across calls and retaining the
  first raw snap. It compared global32 versus per-host-call32 at96kHz, block128,
  one C.86→.04 event at aligned107264 or odd107239. Saved DF1-double aligned
  predictions tie; per-host-call full RMS is slightly worse on all three odd
  probes. This is a negative prior, not an untried formula.
  That prototype uses separately rounded reference-C0 audio as its linear input,
  older arithmetic/realization and no current complete HP/Color/Gain/compressor
  startup graph. A current209 two-token full-processor phase change is a
  contextual revisit. It must retain the prior and require new frozen complete
  raw selection; it is not established by the prior's small differences.

The current task computes only descriptive existing audio and callback/raw-HP1
control metadata. It does not simulate filters, manufacture a DSP trace, load
libraries, render model/reference audio or change the product. It does not
inspect proprietary code or score the32 off-grid holdouts.
