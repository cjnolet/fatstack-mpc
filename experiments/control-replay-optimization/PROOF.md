# Exact replay optimization: reasoning and scope

This is isolated work. The main checkout, Git index and installed MPC are untouched.
The original H3 model is SHA-256 `6992c4cf69319d091e82a9c26aaf1653ecc0df0eb93c41a1ebe97da2522765b2`.
The final candidate combines two optimizations and retains the original replay when neither applies.

## 1. Reuse an already computed, identical history

The existing Gain, makeup and threshold loops run once per processed frame, even while their audio stage is asleep.
From reset they start at the same seed words used by H3's replay: 0, 1 and 1 respectively.
If every prior target word equals the current target, induction over the original smoother proves the live state equals the requested reset-seed replay after the same number of frames.

`ReplayHistory` observes exact target bytes, counts the frames actually processed by each smoother and permanently invalidates reuse after a target-word change. It reuses a state only if its frame count equals that stage's own preceding quiet count. A change back to an old target does not revalidate it. Reset clears the provenance. Counter overflow invalidates it. No current sample is skipped or added; the existing loop supplies the next sample's step as before.

The one-second expiry branch is unchanged. This reuse applies only in the original initial-short-wake branch. It has no audio lookup table, extra worker, lock, allocation, fitted correction or signal delay.

## 2. Certify that the original recurrence has already absorbed the target

The original step is:

```
q = roundFloat(state - target)
next = roundFloatFMA(decay, q, target)
state = (next == state) ? target : next
```

The target word is absorbing, including its zero sign, after a completed original step reaches it. The certificate uses conservative error/progress bounds to prove that this has happened before N; it does not estimate the output with an exponential or power function.

Certificate domain: finite seed/target with the same sign (or a zero seed), nonzero magnitudes in `[2^-64, 2^64]`, and the caller's supported binary32 decays from the unchanged 8 kHz to 3.072 MHz prepare logic. Signed-zero targets, opposite nonzero signs and other excluded values retain the original replay. All nonzero relevant differences and FMA results in the proof are normal Float32, so denormal flushing cannot change its rounding bound.

Let epsilon = 2^-24 and gamma = 1 - decay - (1 + decay) * epsilon. The arithmetic forming gamma is exact in binary64 for the supported decays (all greater than 0.98). The explicit gamma/domain guards ensure it is positive with ample margin. For distance e from target magnitude t, the two original rounding boundaries give:

```
e_next <= (1 - gamma) * e + epsilon * t
```

Also, `decay * (1 + epsilon) < 1`, so the raw result rounds inside the closed interval between the two existing Float32 endpoint words. A nonabsorbed step must move strictly toward the target by at least one representable word; a stagnating step returns the target operand itself.

Define `box` as the upward-rounded binary64 value of `2 * epsilon * t / gamma`. Outside this box, distance contracts by at least `1 - gamma/2`. The box is invariant once entered. A block of `ceil(1.4/gamma)+2` original steps more than halves the distance because `exp(-0.7) < 1/2`. The code counts the required halvings by exact binary64 divisions by two from an upward-rounded initial distance.

The box is smaller than `t/2`. Float32 spacing throughout it is at least half the target's binade spacing. After entry, `ceil(upward(box/minimumSpacing))+2` further steps suffice: each nonabsorbed step moves at least that spacing; stagnation absorbs immediately. This is a deliberately loose upper bound.

If requested N is at least the resulting finite integer bound, returning the exact target operand is identical to executing the original replay. Otherwise the original loop executes unchanged. No approximation, truncation of a nonabsorbed trajectory or change to the reset seed occurs.

## 3. Replay the independent makeup and threshold states together

When both provenance checks require replay, the two independent controls share the same compQuiet count. The candidate evaluates their unchanged smoothFloat steps in one loop, in batches of up to eight, instead of separate complete loops. Neither state's values enter the other recurrence. Each final result is therefore the same literal replay by induction.

The exact target word is absorbing. Performing up to seven additional target-word operations after one state finishes cannot change its final word, including signed zero. Each absorption certificate can independently replace a lane with its proved final target; the other lane's computation remains unchanged. Checks occur only after a completed batch, and N=0 still returns both original seed words. Ordinary active processing loops are untouched.

The source performs this pairing only when both controls need replay. A valid live-history state is not overwritten by an unrelated seed replay. This introduces no SIMD-specific source or architecture requirement; the compiler may execute the independent operations in parallel.

## Limits

Neither shortcut proves a small callback cost for **every** possible prefix and target change. In particular, a target change immediately before a shorter wake can invalidate reuse while N remains below the conservative absorption bound. That case still executes the inherited replay. Additional shorter-prefix timing must be kept separate from the original 0.75-second fixture. Passing the latter alone cannot establish general real-time safety or justify deploying H3.

The separate `ExactReplay.h` lattice-run experiment is not included in this candidate. Its construction checks passed, but its fallback costs were still too high in several configurations; those measurements are retained rather than described as a finished fix.
