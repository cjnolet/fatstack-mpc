# Unresolved direct-path arithmetic

The direct path removes the measured-C0 proxy limitation. It does not yet
recover the exact finite-precision algorithm or a general Color control law.

1. Preserve the history-specific C0 result. Color1→0 at250ms is measurably
   nontransparent; separate coefficient stagnation, ongoing control evolution
   and audio-operation rounding without assuming a transparent C0 section.
2. C1 estimates are well conditioned and fresh raw errors are near float
   rounding. A small declared arithmetic/bit-pattern discriminator could use
   both signs and scalar settings; coefficient nearest-float rounding with a
   double recurrence was not exact. Do not add an endpoint table to production.
3. Low-frequency .04/C0 conditional impulse integrals differ substantially from
   unity and the direct models leave larger heldout residuals. A stationary
   double biquad is an approximation; do not relabel its fitted parameters as
   exact internal coefficients or infer an update law from one history/time.
4. Any new algorithm or arithmetic model chosen using these outcomes needs a
   new freeze and a new waveform seed. Retain complete raw/ULP/bit comparisons,
   both exact power-of-two scalars, signed inputs and causal gate controls.
