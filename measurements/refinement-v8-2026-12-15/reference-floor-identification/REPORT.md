# Reference floor: silence identification and frozen mechanism checks

All 24 fresh reference silence recordings follow one exact rule:

\[
L[n]=R[n]=A(-1)^{j(n)+1},\qquad A=9671407\,2^{-83}.
\]

Here `j(n)` is the zero-based actual host processing call. The first call is **negative**; every call boundary flips the sign. The observed positive float32 word is `0x219392ef`, exactly 1.000000045813705e-18 FS; the negative word is `0xa19392ef`. Both channels always have the same sign and value.

This reconstructs all 7,976,832 reference channel words exactly. Seven static settings at each rate have byte-identical silence output, despite different Fatness, Color and Gain. Their sign changes every 128 frames. Static frame prefixes also match across rates, so this is a processing-call clock rather than a fixed wall-clock frequency.

Automation splits the host calls. In the combined case, sign changes occur at frames 1, 31, 63, 64, 65, 193, 321, and subsequent event-dependent call boundaries. Every call ends at `min(start + 128, next event frame, recording end)`, matching the frozen host. There is no additional per-sample or 64-frame subchunk sign change.

| Rate | Static calls / transitions | Combined calls / transitions | Static final call | Combined final call |
|---:|---:|---:|---:|---:|
| 44,100 | 914 / 913 | 920 / 919 | 30 frames | 106 frames |
| 48,000 | 994 / 993 | 1,002 / 1,001 | 125 frames | 14 frames |
| 96,000 | 1,988 / 1,987 | 1,995 / 1,994 | 93 frames | 30 frames |

All 31,907,328 corresponding old ARM, new ARM, new Intel and native208 silence words remain literal positive zero. The source inputs are also literal positive zero. Thus the reference floor is reproducible behavior specific to the reference processing in this host, rather than a universal output-file floor.

Silence identifies the rounded output amplitude, not the exact unrounded internal bias. Under round-to-nearest-even, any positive bias in the following open interval rounds to the observed positive word:

\[
19342813\,2^{-84}<b<19342815\,2^{-84}.
\]

The endpoints are open because the observed significand is odd. Silence does not identify an injection stage or prove that this phase persists during active processing.

The pattern and conditional predictions were frozen before this study scored any nonzero recording. The failed quiet word was already known from the closed cohort; this is a post-primary mechanism investigation, not blind validation. Sign, amplitude and timing came from silence only. No sign, amplitude or stage was selected to repair the known word.

The frozen checks use the complete three saved F0/C0/G0 quiet recordings and inputs. They perform arithmetic on saved float words only; no plugin, DSP, native predictor or renderer was invoked, and no audio was written.

| Frozen hypothesis | Result |
|---|---|
| H0: Add the measured float32 amplitude after the existing output has already rounded to float32, using the silence-derived call sign. | Does not repair the 96 kHz word. Breaks two previously exact 44.1 kHz words; maximum new error 1.0028870095490916e-18 FS. The 48 kHz recording stays exact. This particular late-addition model is incompatible with exact reference behavior. |
| H1: Add the bias in the final float FMA, with the same unrounded product as the current graph and the same call phase. | A necessary monotonic condition fails once. At frame 155194 L, call 1212 predicts negative bias, but reference is greater than baseline by 5.551115123125783e-17 FS. This rules out the narrow same-product, same-phase final-bias explanation throughout the silence-derived amplitude interval. It is not a complete numeric FMA prediction. |
| H2: Add bias to the original float input and round there before the unchanged graph. | No input word changes at any rate. The entire silence-derived amplitude interval is below every input half-spacing; the smallest half-spacing is 8.881784197001252e-16 FS. Under this placement and unchanged deterministic downstream graph, the quiet output cannot change. No changed input was rerendered. |
| H3: Emit the floor only when the raw stereo input is inactive. | Every quiet input frame exceeds the known raw-input idle threshold, so this limited mechanism leaves the existing 96 kHz word unexplained. This does not establish downstream stage wake/bypass states and does not reject other stage-specific inactive paths. |

The signed call pattern is compatible with a general anti-denormal bias, but the tested simple placements do not explain the one-word difference. Bias introduced inside double arithmetic, stage-specific idle paths, or different active-processing phase remain unassessed. The double RBJ unity Color IIR can also accumulate roundoff near a zero crossing; the separate startup trace owns that competing explanation. No causal floor attribution follows from these measurements.

The audible Color/automation mismatch remains the priority. This study adds no correction, candidate, model tweak, parameter fit or promotion. The closed validation cohort remains unchanged.

Key evidence:

- `SILENCE-FINDINGS.json`: `2d3e6366d59f20ef6e88c5c9af058e9ef883f3440e835568d57b79417725a4d0`
- `MECHANISM-PREDICTIONS.json`: `d77a3a157b5b9b271c1a9ed0a39f9a967c006e9f5879d60ccc8f7ac21e8e1856`
- `FROZEN-BEFORE-NONZERO.json`: `f14b05f7b12fb4adbb4a1f7cc91a4d46f0765f3593b0f3fc14c7c724fefcdeb6`
- `NONZERO-ASSESSMENT.json`: `2ee8415d04149df88e1eacd0fd42961641c36cace9f0dbff178660673473eb84`

The scope is nominal 128-frame calls with the measured event splits, on the selected silence and quiet recordings. No other block size, lifecycle or general injection mechanism is established.
