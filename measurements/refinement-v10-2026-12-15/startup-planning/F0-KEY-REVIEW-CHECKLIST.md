# Independent F0 key protocol review checklist

Prepared while the sibling experiment had no `FROZEN-BEFORE.json`. This is a
read-only protocol review, outside that experiment. It is not GO, a computed
prediction, or an experiment-source change.

- Verify the final freeze hash and every frozen dependency before approval;
  verify no native/actual output directories or prediction receipts exist.
- Verify twelve inputs: three rates × Gain0/+36 × strong/low companions. Check
  exact float32 stereo, finite words, complete positive-zero prefix/tail, source
  left-byte identity, right exact divide32, declared pulse times and all fixed
  window/query indices.
- Confirm the eight-second prefix is a multiple of256, no warmup/events, block128,
  and separate fresh DSP/plugin instances with fixed controls before prepare.
  Bind native source/helper/bridge and actual plugin/host artifact hashes.
- Confirm exact public IDs, normalized parameter words, Bypass/Program zero,
  version, rate, frames, no latency compensation, zero reported latency, complete
  output inventory and native/actual byte parity before any reference output.
- Cold44.1HP stages remain asleep during the prefix and wake on live input.
  Strong/low right amplitudes can otherwise change stage wake timing. Check
  left input is above the declared activity margin, and require literal settled
  same-left/right32× output guards in both declared windows. Those guards are
  conditional public evidence, not observation of proprietary filter states.
- Keep complete low stereo peak<.4 and strong left peak<.8, full denominator
  minimum>.000001 over.3–2s, all fixed scaling windows and every failed guard.
  Do not infer gain when guards fail; never inverse the saturated strong right.
- Treat final-output-round-only ratio intervals as effective end-to-end scalar
  descriptors. Accepted compressor/makeup/limiter intermediate float rounding
  prevents treating them as exact hidden R intervals. Any exact public-power or
  envelope inversion needs a separate all-float latent-input analysis/freeze.
- Keep every fixed attack/release query, including zero/sign/near-unity or
  incompatible points. Preserve full raw prefix/startup/pulse/release/tail as
  primary scores with no alignment, fitted gain, normalization or trim.
- Enforce stage stops: parent hash-bound GO before any DSP load; native guards
  before actual; exact native/H2 and actual guards before reference; reference
  guard failure retains results and invalidates conditional inference without
  rerender or relaxed thresholds.

Preliminary reading found the design consistent with these aims. Final frozen
artifact/data inspection is still required. The final-round-only precision caveat
is material even if every headroom/history guard passes.
