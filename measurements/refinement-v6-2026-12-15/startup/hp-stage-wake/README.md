# HP2 startup begins on its own wake

Existing 44.1 kHz, one-frame-block recordings conclusively reject a shared HP
startup phase. Across nine cold impulse onsets, the first HP2 output matches its
**own phase-zero prediction in all 18 stereo samples**, bit for bit. Advancing
HP2 from HP1's earlier activation matches none of those samples.

No new audio was rendered. Input/reference hashes were checked against their
existing provenance. The previously frozen HP1 model supplies the exact HP1
trace; neither measured filter model nor production source was changed.

For the impulse at frame zero, HP1's first output is 1.22592008e-8 FS, below the
downstream wake threshold. HP2 therefore remains asleep. HP1's next output
crosses that threshold, waking HP2 at frame one. The reference then emits
-7.66906927e-10 FS, exactly the known HP1 output multiplied by HP2's initial b0
(`0x38529c89`, about .000050214).

The shared-phase hypothesis would instead use HP2's phase-one b0, about .031199,
and predicts a much larger sample. All prior reference outputs and both
candidate first HP2 outputs remain below the wake threshold, so Color EQ,
Input Gain, makeup/compression and limiter are still asleep. Their scalar is
exactly one in this discriminator; no fitted gain or normalization is needed.

The same result holds at input onsets 0/1/30/31/32/62/63/64/65. HP1 wakes at
the impulse; HP2 wakes one frame later and starts its own 32-addition ramp.
`existing-block1-discriminator.json` retains every input/reference hash, exact
HP1 intermediate, candidate coefficient, prediction and error.

Reproduction: `tools/analyze_hp_wake_existing_v6.py`. This isolates the first
wake decision. Longer host chunks can awaken a stage using later samples in
that chunk and require their existing chunk-level activity semantics.
