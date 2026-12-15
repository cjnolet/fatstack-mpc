# Next Color step

1. The private guarded-band whole-plugin experiment is complete and rejected:
   broad waveform/maximum metrics and combined automation regress. Preserve the
   existing double Color implementation. Do not repeat that proposal without
   new constraints explaining its failures.
2. Do not expand another independent float
   feedback-coefficient ramp. The full-domain failures show that it needs a
   stable representation or a clearly qualified rate policy. Target-math
   changes alone did not remove them.
3. For exact identification, extend the clean post-gap pulse interval before
   noise begins so the .04 filter's slow poles can be constrained, with paired
   no-pulse controls. Preserve separate static/up/down histories and confirm the
   post-gap audio states coalesce. Add a continuous-noise control at the same
   elapsed times if making a stronger causal claim about the up-history reset.
   Use a fresh validation seed/control trajectory after freezing any candidate.

The strongest fact is persistent down-history feedthrough after negligible or
identical pre-pulse output. It does not prove which control/coefficient
interpolator produced it. The eight amplitude/normalization variants all gave
the same b0 endpoints and failed the broader domain; do not repeat them without
new constraints. Static and dynamic sample errors remain above the 1e-6 target.
