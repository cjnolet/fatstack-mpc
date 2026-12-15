# Saved quiet word: own unity-Color roundoff localized

The guarded trace identifies a sufficient own-source arithmetic contribution to the saved one-ULP quiet mismatch. At frame155194 left, the double Color IIR has mathematically unit transfer but leaves a small carried roundoff residue. That residue changes its subsequent float cast by one word. Passing the already-traced HP2 word through the same scalar arithmetic instead lands on the saved reference word. No source correction, bypass model, corrected output array, new reference recording or parameter fit was created.

## Guard and scope

The condition is the completed `unseen-scalar-v028` main96k/block128 `F0_C0_G0/quiet_periodic_multitone.wav`, with no automation or warmup. The exact native208 source and public bridge mapping were copied privately. `trace.patch` adds only intermediate copies; `FROZEN-BEFORE.json` pins all source/build/SDK/helper/licenses, plans and saved operands before traced output.

Every one of **508,858 complete stereo output words** from the instrumented source matches the saved new ARM recording and its native208 golden before trace interpretation. All17×2×35 trace fields are finite and each copied final output word matches that window's actual output. The original completed cohort and all product files remain unchanged.

An independent read-only peer checked all30 trace/projection frozen hashes, the exact source/bridge delta, all508,858 saved output words against ARM/native/Intel, and all1,190 trace values. It recomputed both scalar projections and found no inconsistency. It performed no rebuild/rerender and did not independently establish freeze chronology; `PEER-REVIEW.json` records that scope.

## Affected sample

| Node | Value | Float32 word |
|---|---:|---|
| HP2 / Color input | −6.341790426134253e−10 | `0xb02e5262` |
| Double Color output | −6.341790985300564e−10 | casts to `0xb02e5263` |
| Compressor input / reduced | −6.341790981245765e−10 | `0xb02e5263` |
| Compressor makeup output | −7.115257827372545e−10 | `0xb043952d` |
| Limiter driven input | −7.19755421929591e−10 | `0xb045d849` |
| Actual final output | −7.115157352188817e−10 | `0xb0439478` |
| Saved reference final | −7.115156797077304e−10 | `0xb0439477` |

The double Color output differs from HP2 by **−5.591663113502583e−17** FS. Its coefficients are exactly `b0=1`, `b1=a1=−1.9963130168105834`, `b2=a2=.9963198580869734`. Before this sample, x1/y1 are `3.0928665637475206e−6` / `3.0928665636914216e−6`, and x2/y2 are `6.768696493963944e−6` / `6.768696493907663e−6`. Each pair has the same float32 word while retaining a small double difference. Thus the unity pole/zero audio state carries finite-precision residue into a near-zero crossing.

Input Gain and Output gain are1; reduction is1; the detector ratio is only `.00012068269360134898`; all stages are awake; the limiter argument is far below its knee. No compressor activation or limiter shaping is required to explain the traced scalar path.

## One-sample arithmetic projection

`PROJECTION-BEFORE.json` separately freezes a conditional arithmetic diagnostic at the one already observed frame. It evaluates the measured float scalar graph from two saved operands, with the trace's reduction/makeup held fixed. It does not evolve filter or detector state, generate an audio prediction array, or correct a recording.

| Input operand | Makeup word | Driven word | Final word |
|---|---|---|---|
| Actual compressor input `0xb02e5263` | `0xb043952d` | `0xb045d849` | actual `0xb0439478` |
| Traced HP2 `0xb02e5262` | `0xb043952c` | `0xb045d848` | reference `0xb0439477` |

This localizes an own-graph unity-IIR contribution sufficient for the miss. It does not observe the reference's internal Color sample or identify whether the reference bypasses, uses exact pole/zero cancellation, primes/freezes/resets state, or has another equivalent topology. The independent silence-floor assessment remains separate; this trace neither injects nor subtracts a floor.

Any general unity-cancellation or C0 bypass change requires its own minimal source proposal, pre-output freeze, complete existing-reference history tests and new full-plugin validation. A per-frame or per-word correction is not proposed. Large Color/automation errors remain unresolved, and this diagnostic makes no whole-plugin sample-accuracy claim.
