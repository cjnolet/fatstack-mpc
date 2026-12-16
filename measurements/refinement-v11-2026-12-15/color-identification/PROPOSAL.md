# Proposed C1 silent-first direct-response discriminator

Status: proposal only. No new input, native prediction, model, reference audio, build, production change, Git operation, device operation, or reserved output was created for this audit. The only new files are this proposal and its prior-evidence inventory.

The best next bounded measurement is one Color setting, C1 at 96 kHz, using the successful v6 direct Color guard/quarter/eighth protocol with eight seconds of literal stereo positive zero prepended before its guard prime. The left probe and right guard must remain exact retained float32 words. This tests a missing direct-isolation history, with controls settled before first activation. It can constrain a conditional silent-first coefficient vector. It cannot by itself establish the intended target formula, one general update law, or all Color fidelity.

## Prior evidence and the actual reservation

All paths below are relative to the staging repository `/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc`.

- `measurements/refinement-v6-2026-12-15/color-isolation/README.md`: original causal preflight passed seven of eight checks but failed its assumed unity-DC condition by 45 float ULP. The failed assumption remains failed; no fitted DC scalar is appropriate. The later direct study separately admitted Color DC as unknown.
- `measurements/refinement-v6-2026-12-15/color-isolation/impulse-study/{README.md,REPORT.md,NEXT.md}`: C1 prime, then signed binary left probes at 2.5 seconds under public exact quarter/eighth Gain bins, passed the new guard/scalar checks. The conditional direct C1 feedthrough is `1.2481098175048828`; its finite impulse sum is approximately `1.0000052699`. FIR/AR2/double-state models closely predict fresh quiet waveforms but none is bit exact. The .04 and history-specific C0 endpoints are less well identified. C0 under that history is not transparent.
- `measurements/refinement-v6-2026-12-15/color-isolation/float-kernel/{README.md,REPORT.md,SUPPORTED-C1.json}`: the declared chained float DFI/FMA kernel, with `[b0,b1,b2,a1,a2] = [1.2481098175048828,-1.5126705169677734,.42367255687713623,-1.5126705169677734,.6717815399169922]`, reproduced 98,304 fresh excited C1 samples across six complete 16,384-sample windows. Its zero trace is not exact. Adding a fixed measured zero trace spoils eight otherwise exact excited samples. The supported vector is an observed cold/primed endpoint, not an intended target. The .04/C0 models failed exact fresh reproduction; one C0 estimate reached its declared neighborhood edge.
- `measurements/refinement-v6-2026-12-15/color-closed-loop/README.md`: delaying first activation by .75 seconds changes C1 feedthrough by three ULP. Closed loops can leave b0 unchanged while changing later impulse samples. Thus b0 alone is insufficient, and retained history cannot be attributed solely to an old left audio tail. That study did not wait eight seconds before activation.
- `measurements/refinement-v8-2026-12-15/dense-lf/{README.md,RESULTS-NARRATIVE.md}`: all 84 identification recordings were made. Its late left impulse at eight seconds had a right guard active from time zero and Colors 0/.04/.11. It is not a silent-first impulse. Nonzero left pre-impulse floors and nonstationary right cycles failed strict isolation. At 44.1 kHz, startup clipped. Full raw scores retained all of those failures. Effective float-state fits do not uniquely recover five internal words.
- `measurements/refinement-v8-2026-12-15/silent-first-wake-proposal/README.md`: the old never-active .04/96k paired impulse was already reanalyzed. Its generic LTI transfer fit fails (complex RMS approximately .0763; 5 Hz/Q10 bounds). Repeating that fit is not the missing experiment.
- `measurements/refinement-v8-2026-12-15/silent-first-wake/README.md`: eight seconds of zero before the dense C.11 input changes the retained reference response at 48/96 kHz, while the entire live C0 suffix remains byte-identical. Silent-first effective cancellation sums are near 592/593 and 149/149 rather than cold 586/618 and 114/84. These are conditional effective transfers, not exact words or intended targets.
- `measurements/refinement-v8-2026-12-15/high-color-silent-first/{REPORT.md,DECLARATION.json}`: 44 actual recordings and 28 native predictions completed C0/.5/.75/1 dense tests after eight seconds of zero. All 16 baseline silent-first recordings reproduced native predictions; 15/16 complete baseline/reference scores pass 1e-6. C.5/full/96k fails with maximum `1.259148120880127e-6` FS. All live full/half comparisons are exact; reference prefixes retain the approximately 1e-18 floor. The report explicitly says the impulse complement was not rendered. No frozen input or plan for that complement was found in this bounded audit.

The sealed reservation is **dense C=.067, not an impulse set**:

```
measurements/refinement-v8-2026-12-15/dense-lf/plan-reserved-reference.json
measurements/refinement-v8-2026-12-15/dense-lf/plan-reserved-fatstack.json
measurements/refinement-v8-2026-12-15/dense-lf/inputs/reserved/44100/full.wav
measurements/refinement-v8-2026-12-15/dense-lf/inputs/reserved/44100/half.wav
measurements/refinement-v8-2026-12-15/dense-lf/inputs/reserved/48000/full.wav
measurements/refinement-v8-2026-12-15/dense-lf/inputs/reserved/48000/half.wav
measurements/refinement-v8-2026-12-15/dense-lf/inputs/reserved/96000/full.wav
measurements/refinement-v8-2026-12-15/dense-lf/inputs/reserved/96000/half.wav
```

Those 22-second new-phase waveforms use seed 2026121591, with six potential outputs per product, twelve total. Existing declarations and reports say they remain unrendered until a general deterministic model is frozen. This audit found no `C0p067` output path under `dense-lf/renders`. The reservation remains sealed. The historical `unseen-*/bus_chirp_impulses.wav` tests already have rendered reference outputs and are not unused coefficient-identification reservations.

## Smallest proposed execution

Use independent fresh instances at 96,000 Hz, block128, warmup0. Request Fatness0 and Color1 before preparation. Reference normalized Gain is exactly `0.3327597677707672` (bits1051352957) for quarter and `0.2491404414176941` (bits1048518316) for eighth. These are existing public-helper bins, not values selected from new reference audio. An unchanged raw209 baseline must use its verified corresponding public parameter map and exact 0 dB Output anchor; do not reuse unrelated wrapper ranges or Output controls.

For each of the five original v6 `impulse-study/input/{zero,positive_full,negative_full,positive_half,negative_half}.wav` files, take its first 256,421 frames without modifying a word, and prepend exactly 768,000 frames of float32 positive stereo zero. This newly declared C1-only duration ends after the old C1 16,384-sample response and 37 trailing frames, before any later .04 probe or request. No recorded sample of the new file is discarded for scoring.

| Item | Relative original frame | New frame |
|---|---:|---:|
| Guard starts; first possible activation | 0 | 768000 |
| Guard prime ends | 24000 | 792000 |
| Same-Gain no-op request | 168000 | 936000 |
| Left binary impulse | 240000 | 1008000 |
| End, exclusive | 256421 | 1024421 |

The right guard is the retained 6720 Hz literal float32 waveform: requested peak .03125 for .25 seconds, then raw9.8e-6. The left impulse is zero, ±2^-17, or ±2^-18; right input does **not** change between the left full/half probes. Keep the existing same-Gain request at its shifted frame so host-call splitting matches. Drop the original four-second Color event because it is outside this declared file. Prefix length is exactly 6000 host blocks and a multiple of32/64; it preserves relative host/control phase and block parity. Construct by byte copying decoded float words, not regenerating a sine from an absolute shifted clock.

This is ten new reference recordings: two scalar plans × five files. To make complete plugin accuracy claims, also freeze ten unchanged raw209 native predictions and verify ten actual raw209 baseline recordings against them before new reference rendering. That makes twenty actual recordings total. No C.5/.75, low Color, additional rate, guard retune, or reserved .067 render belongs to this first lock.

## Gates before coefficient interpretation

Freeze all scripts, plans, exact input data words, public parameter bits, current source snapshot, host/artifact hashes, old-reference operands, extraction family and scoring before any output. Pin the actual library/host versions rather than assuming the historical host path still has its original bytes. Report any changed host as a limitation of the old-versus-new intervention.

Reevaluate the shifted isolation; the old successes are supporting evidence, not fresh passes. At minimum retain:

1. Every complete stereo recording, manifest, exact requested public float word, event frame, format, shape, finite check, peak and zero-prefix sample. Prefix need not render as zero. Do not infer literal zero reference state.
2. Exact right-channel quarter = 2×eighth output bits in the probe window, plus complete raw max/RMS outside it. Require all new left probes to leave right output bits unchanged against the matched zero-left recording.
3. Quarter stereo peaks below `0x1.4f8bp-17` throughout the 16,384-sample probe interval. Record the right pre-Gain activity inferred from both known scalars, its quiet-run lengths, and the complete prime→probe interval. The original sub-threshold raw guard and measured timeout provide the causal model; do not silently assume that a new first-wake history preserves it.
4. Every signed/full/half left pulse-minus-matched-zero response, rescaled only by known4/8, with exact bits and max/RMS. Retain the previous 2e-17 FS scalar corroboration limit, sign/half comparisons, raw even components and every zero trace. Subtraction/odd response is a labeled identification diagnostic only.
5. If the new local evidence does not corroborate the isolation, stop extraction. In particular, a quiet output alone is insufficient. This C1-only lock does not rerender all old C0/LF/midpoint negative controls; do not label all seven old preflight predicates as newly revalidated. If full revalidation is needed after a failure, declare those additional controls separately before outputs.

Primary accuracy scores compare each complete 1,024,421-frame raw stereo baseline/reference pair, including all eight seconds of prefix, prime, idle, probe and tail. Retain exact sample counts, max/RMS, relative RMS, >1e-6 counts and near-zero-inclusive float-word distances. Quiet 1e-6 passes are not evidence of exactness. No alignment, output fitting, scaling except declared diagnostic4/8 factors, latency shift, bias injection, waveform retuning or startup deletion is allowed.

Separately compare the known post-prefix suffix with the corresponding first256421 frames of the existing cold reference. This is a planned input-history intervention, not an aligned accuracy metric. Report the full common suffix and the complete probe window, including zero/even residuals. Own-static equality is a diagnostic, not a rejection requirement; every modeled history must be compared with its corresponding reference history.

## What it can decide

First test the fixed existing C1 vector/kernel against the new complete raw excited probe windows, preserving its known tiny zero-history failure. If the new words match the old endpoint, that constrains first-wake accumulation but does not prove a target formula. If the new first feedthrough or subsequent impulse differs consistently across signs/scalars with passed gates, ordinary decaying left audio state alone is inadequate; coefficient/control history or its interaction becomes necessary. Coefficient changes versus audio arithmetic still require full recurrence discrimination, not a transfer fit.

Any word extraction should use a separately frozen finite-precision family, derive its bounds from the new signed full/half equations and keep all candidates/ties/edge flags. The old `b1=a1` and chained-FMA family are hypotheses to test. If no bounded candidate validates every excited sample, retain failure; do not widen or change the family to force the old assumption. Do not add a measured zero trace to predictions or force effective fitted cancellation sums onto a coefficient lattice.

After a candidate family is frozen, its fresh waveform validation needs an independent seed, both exact scalar settings and full raw zero/positive/negative evidence. Do not use the same impulse to select and validate a coefficient vector. A successful C1 result remains a measurement constraint for one shared target/update/audio algorithm; no endpoint table or per-setting correction follows.

C1 alone cannot distinguish public amplitude functions that coincide at C1. The mechanism audit finds the compared strict/adapted public power variants both produce `1.5848617553710938` at the relevant C1 amplitude node. A later, separately declared C.75 experiment could address that numerical graph if its lower-gain guard satisfies isolation. Do not change guard frequency or level after a failed gate. Existing C.5/.75 dense cold/silent records constrain that follow-up without consuming the sealed C.067 validation.
