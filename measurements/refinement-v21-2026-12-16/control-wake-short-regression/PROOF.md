# Why this public history property follows from H3

All prior input words are positive zero and both instances use the same reset,
rate, block schedule, neutral other controls and current Gain target. Their own
Gain stage remains initially asleep through the prefix. Before the first live
chunk, its processed quiet history is N=floor(rate/4)+1, which is below the
inherited integer one-second threshold at all three rates. The one-frame call
places the final setter away from each selected block's prefix boundary.

On first Gain wake, H3 reconstructs both instances from reset Gain0 by the same
N exact inherited smoothFloat steps toward the same present-36dB target. The
fixed-target early instance already has precisely that history. The helper's
exact absorbing-target exit preserves the same state words. The unchanged
current-sample recurrence then takes stepN+1 identically in both instances.

The preceding audio/filter states are identical zero states and the other
control histories are identical. After reconstructed Gain state equality, the
same public processing consequently receives identical input/control words.
The proposed assertion compares complete public output words rather than
inspecting or setting a private gate counter. Initial downstream waking remains
the ordinary public behavior of each stage; no stage clock is injected.

H2 retains its accumulated short-silence Gain state. Its late arm has just
changed from0dB to-36dB while its early arm processed the fixed-36dB target for
the entire prefix. It therefore is expected to fail the new audio equality
assertion. This expected negative result has not been measured by preparation.
Both canonical and generated sides of its existing parity checks stay exact H2,
so an earlier parity failure would invalidate the negative-control setup.

The proof is conditional on the actual inherited processing semantics and
strict compiled arithmetic. It cannot replace running the public ABI fixture
on the exact post-sync source/toolchain or the independent reference audits.
No numeric execution, new state-policy variation or performance claim occurs
in this source argument.
