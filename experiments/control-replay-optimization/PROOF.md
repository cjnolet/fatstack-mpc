# Exact replay optimization: reasoning and scope

This experiment changes control-state reconstruction, not the audio transfer function. The original H3 source is SHA-256 `6992c4cf69319d091e82a9c26aaf1653ecc0df0eb93c41a1ebe97da2522765b2`. Sample equality below means equality to that experimental model, including its remaining differences from Sausage Fattener.

The original control step is:

```cpp
q = roundFloat(state - target);
next = roundFloatFMA(decay, q, target);
state = next == state ? target : next;
```

The exact target word is absorbing after a completed original step, including signed-zero targets. Zero requested steps return the original seed. The shortcuts apply only to reset-state replay in the inherited initial-short-wake paths. Active audio loops, one-second expiry behavior, stage wake thresholds, reset seeds and signal latency remain unchanged.

## Reuse an identical live history

The Gain, makeup and threshold loops run for every processed frame, including while their audio stage sleeps. Their reset seeds equal H3's reconstruction seeds: 0, 1 and 1. If all preceding target words are identical to the requested target and the frame count equals that stage's preceding quiet count, induction proves the live state equals the reset-seed replay.

`ReplayHistory` tracks exact target bytes and the frames processed by that smoother. A target change permanently invalidates reuse until reset; returning to an old target does not restore it. Counter overflow invalidates it. Each stage checks its own quiet count. The normal processing loop still performs the next sample's step.

## Certify finite-time absorption

The certificate uses bounds on the original Float32 recurrence, not an exponential approximation. Its domain is finite same-sign seed and target (or zero seed), nonzero magnitudes in `[2^-64, 2^64]`, and the unchanged prepare logic's decays for rates from 8 kHz through internal 3.072 MHz. Signed-zero targets, opposite nonzero signs and excluded magnitudes do not receive this certificate.

Let `epsilon = 2^-24` and `gamma = 1 - decay - (1 + decay) * epsilon`. Binary64 computes this gamma exactly for the supported Float32 decays. Domain guards ensure gamma is positive with ample margin. The original subtraction and FMA rounding boundaries give the distance bound:

```
e_next <= (1 - gamma) * e + epsilon * abs(target)
```

Also `decay * (1 + epsilon) < 1`, so the raw result rounds within the closed interval between the existing endpoint words. Each nonabsorbed step moves at least one representable word toward the target; stagnation returns the target itself.

Define `box` as an upward-rounded binary64 bound on `2 * epsilon * abs(target) / gamma`. Outside this invariant box, distance contracts by at least `1 - gamma/2`. Blocks of `ceil(1.4/gamma)+2` steps more than halve it because `exp(-0.7) < 1/2`. The implementation counts required halvings with exact binary64 divisions by two from an upward-rounded initial distance.

The box is smaller than half the target magnitude, so Float32 spacing throughout it is at least half the target's binade spacing. After box entry, `ceil(upward(box/minimumSpacing))+2` steps suffice: each remaining step either advances by that spacing or snaps to the target. Only when the requested count meets this conservative finite bound can the certificate return the exact target word.

## Batch stagnation repair and independent lanes

For supported decays the raw recurrence is monotone and a raw stagnation point remains a stagnation point. The candidate runs raw subtract/FMA steps in batches of up to 16, then checks the last input/output for equality. If stagnation occurred earlier, the raw state remains there until this check and is then replaced by the target. The original per-step rule would already have snapped to that same absorbing target. Otherwise every original arithmetic operation and its result are unchanged. The final batch never exceeds the requested count.

The same argument applies independently to explicit Float2 makeup/threshold lanes and Float4 Gain/makeup/threshold lanes. Clang's elementwise FMA preserves each lane's single FMA rounding; scalar fallbacks are retained. Nonfinite batch inputs use literal replay. Zero-length and signed-zero cases are checked separately.

When both compressor controls need replay, Float2 batches advance until both states can use the exact integer distance kernel; each then finishes independently. If one certificate already proves absorption, only the other control is reconstructed.

## Shared speculative replay respects each audio stage

A Float4 replay may compute Gain plus tentative makeup/threshold states while reconstructing Gain. This is allowed only when the compressor is still asleep, both stages have the same prior quiet count, both compressor histories require replay, and Gain itself requires nonabsorbed reconstruction.

Gain's final state is consumed before the real Gain audio stage. Tentative compressor states are consumed only after the compressor's own real wake, with matching quiet count and an exact consumed-step count. Otherwise they are discarded. They cannot force a compressor wake, replace a valid live state, or substitute Gain's wake time for the compressor's. Tests explicitly exercise consumed and discarded partials, delayed compressor wake and a changed target after a discarded partial.

## Exact integer distance within one binade

For positive normal Float32 state and target in the same binade, subtraction is exact by Sterbenz's lemma. Let `D` be the integer distance between their mantissa indices, `T` the target index's low bit, and `decay = M / 2^24`. The next distance is exactly `M*D/2^24` rounded to the parity selected by T. The implementation uses integer half-up rounding plus an exact-tie parity correction. If the rounded distance equals D, the original stagnation rule makes the next distance zero.

The entry guard requires a Float32 exponent field of at least 24. Even a one-word difference is then normal, avoiding a disagreement with SDK denormal flushing. Negative same-sign controls are mirrored after an initial literal step; in this guarded normal domain sign symmetry is exact.

With `A = 2^24 - M` and stride `k = D - nextD`, the lower constant-stride boundary follows from:

```
A * D >= 2^24 * k - 2^23
```

The boundary is inclusive exactly when `((D-k)&1) == T`. An even stride preserves parity. Two odd strides form an even two-step cycle. `DistanceReplay.h` calculates conservative exact run lengths for these parity cases and skips only those runs. For a rapidly changing stride, one exact integer step is cheaper than calculating division-based run bounds; this warmup is also exact and does not skip steps. All products fit within unsigned 64-bit arithmetic for 23-bit mantissa distances.

## General-region constant-stride skipping

Outside a common binade, `IntegerReplay.h` can derive a fixed integer rounding bias for each state-index parity while both the state and rounded subtraction remain in fixed binades. It checks exact representability of the derived constants, integer arithmetic bounds and binade boundaries. Exact floor/ceiling limits bound a constant-stride run; explicit Float32 endpoint operations verify its final boundary. Even strides and two-odd-step cycles are handled separately. This more expensive shortcut is attempted only for small decay coefficients and sufficiently stable strides; otherwise the batched original float steps continue.

## Stereo filter lanes preserve the scalar transition

`StereoBiquad.h` places LEFT and RIGHT in separate SIMD lanes. Coefficients are shared exactly as in the scalar loop. Every initial multiply and subsequent explicit FMA has the same operands, precision and order within its lane. No horizontal arithmetic or cross-channel state is introduced. The new loop interleaves independent per-channel transitions; it does not reorder arithmetic within either channel.

The measured Float kernel retains its separate first multiply, Float coefficient/state casts and all four following FMAs. A nonfinite result resets only its own channel, with the same positive-zero output and state words. For zero frames nothing changes. A one-frame block uses the scalar kernel, preserving arbitrary old Double state copies; after two measured samples all four carried values have the same Float representation as the original loop. The last coefficient object is preserved.

The Double kernel retains `fma(b0, x, b1*x1)` and its three subsequent FMAs. A channel satisfying the exact unity condition returns the original input word. Its y2 receives old x1, as in the scalar shortcut, including when numeric equality joins opposite signed zeros. A mixed pair selects the original transition independently for each lane. The coefficient accessor only reads the already prepared frame coefficients and has no observable side effects.

Float SIMD is available with Clang elementwise FMA; Double SIMD is enabled on AArch64/x86-64. Other paths retain the original scalar loop. The source/build checks cover both ARM binaries; exact audio and kernel execution were measured on native ARM Mac, not ARM32 or MPC hardware. Kernel tests compare every output and complete final filter object under default and denormal-flushing modes, including 0/1/2-frame blocks, changing coefficients, independent clipping resets and mixed unity/signed-zero state. The numerical proof and measurements use the calibrated processor's normal FP environment; arbitrary host rounding-mode changes are not claimed as reference behavior.

## Validation limits

Construction checks compare these kernels with literal replay over supported rates, random targets, signed zeros, step boundaries and exact rounding ties. Full processor checks test both normal and sanitizer builds with distinct original/optimized class names, preventing weak-symbol interposition. Recorded full outputs are compared as Float32 words, with no alignment shift, normalization or fitted delay.

Timing acceptance is separate: the callback deadline is frames divided by host sample rate, with an additional requirement to retain half the observed H2 baseline headroom. The wrapper's 32-frame signal latency grants no extra processing time. Raw latency remains zero. Timings are native ARM Mac proxies, not MPC hardware scheduling measurements. MPC's documented host rate is fixed at 44.1 kHz; high desktop rates and 384 kHz ×8 are separate compatibility/stress cases. Recorded failures remain failures and do not establish their cause.

No output approximation, measured response table, worker, lock or replay-time allocation is introduced. Exact output checks and successful builds do not prove an all-input real-time bound or identity with Sausage Fattener. See RESULTS.json for the current acceptance status.
