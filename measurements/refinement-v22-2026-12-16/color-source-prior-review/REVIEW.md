# V22 Color source and bounded prior review

This review identifies an unclosed public behavior comparison; it accepts no DSP change. The accepted H2 raw source is `677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6`, verified from the canonical checkout. All reviewed files are pinned in `SOURCE-PINS.json`.

## Highest-priority gap

The held immediate 96 kHz/Color 25% whole-output error remains the priority supplied by Root. The earlier [static localization](../../refinement-v19-2026-12-16/static-localization/REPORT.md) shows a large error already at Fatness zero and a much smaller error after silent startup; it does not uniquely assign the cause to coefficients, controls, audio realization or later dynamics. Its post-100-ms windows establish persistence beyond startup, not general stationarity.

The bounded V6/V12 protocols below do **not** cover Root's current discriminator: initial held Color25 versus one genuine active Color100→25 assignment, under the same sustained-hot 96 kHz/Fatness100/Gain-normalized1 whole-output fixture and fixed later conditioning/input/cuts. This is noncoverage in the named sources, not a universal novelty claim. V17's actual transition terminates at Color100, rather than interior Color25.

| Prior | Exact controls and intervention | Coverage limit |
| --- | --- | --- |
| V6 `color-closed-loop/DECLARATION.json:12–15,25–73` | Fatness0, Color1→.04→1, zero/one/four loops, quarter/eighth Gain, tiny guarded probe; final return wait .25 s | All histories terminate at Color1; different drive and output instrument. |
| V6 `color-history/definition.json:7–16,70` | Initial .04/0/.86→final .04, Fatness0, Gain-normalized.5; active-gap, never-active and continuous-noise counterparts | Includes approach from above, but to .04 and at different drive; no strong terminal-C25 whole-output comparison. |
| V12 `color-state-law/DECLARATION.json:544–637` | Six C25 cold/silent8 coefficient-only histories; no Color/public events | Explicitly no unique measured C25 coefficient vector or audio score. |
| V12 `color25-instrument/DECLARATION.json:63–83` | Color.25, Fatness0, low prime/guard, `no_Color_event:true` | Instrument preparation, not genuine Color change. |
| V12 direct/direct-FTZ `PROTOCOL.json:20–37` and main plans | Held initial C25, Fatness0; only same-Gain no-op, cold/silent8 | Zero Color events. FTZ successor completed quarter/eighth Gain tiny-impulse/guard acquisition; predecessor stopped before actual/reference rendering. |
| V17 `README.md:7` | Active Color25→100, Fatness0; 147 tiny pulse ages and matched zero controls | Upward endpoint and guarded instrument, not descending interior endpoint under strong drive. |

A reference difference after the proposed fixed long hot conditioning would establish operational path dependence for that protocol. A null would narrow that explanation. Neither outcome alone identifies a coefficient recurrence or separates EQ from downstream state. Root owns preparation, source/host binding, predictions, controls and execution; this review creates no experimental packet.

## The Color-control stagnation snap is not independently closed

Current `Fatstack.cpp:150–152,313–315` applies explicit Float FMA **plus** `next==state ? target : next` to frequency/gain. It starts those controls at 40 Hz/0 dB. Shared use of the helper by separately measured Gain/Fatness controls does not by itself verify the snap for Color.

No completed Color-only no-snap control graph was identified in these bounded named sources:

- V3 `research_sample_linear_v3.py:32,67` retains the snap for both controls. Modes3/4 at line84 compare no-snap/snap **coefficient-state** smoothing, not control smoothing.
- V6 ramp `paired_hp_colour_ramp.cpp:128–130,327–328` and transient `declared-models.cpp:5,18` retain it. The previous-target generator changes coefficient accumulation only.
- V11 own-wake `models/own-wake/model.cpp:150–152,316–317` retains it. `SOURCE-DIFFS.patch:66–69` moves a **coefficient** snap to `awake && !colorHasRun`, using already-smoothed control coordinates. That flag resets only at model reset: this is first own wake, not every expired wake, and not control-state target initialization.
- V12 `color-state-law/PROPOSAL.md:64–66`, `REPORT.md:50–53` and its control implementation explicitly retain it.
- V16 current-corrector `model.cpp:150–152,318–319` and `README.md:33` retain unchanged Float control updates and original first-raw coefficient initialization.

Thus the newly specified Color-frequency/gain no-snap graph, alone or combined with own expired-wake target initialization, is not closed by these rejections. This is an uncertainty, not a recommendation to change DSP before the public discriminator. The audited C1 reports provide no numerical prediction for that exact no-snap control graph; no direct C1 endpoint contradiction can be claimed here without new authorized recurrence work. Existing direct C1 no-loop/loop anchors remain obligations for any later graph, with their original conditional interpretation limits.

## Other source distinctions

The owned Color path is an EQ plus a nonlinear control. `Fatstack.cpp:136–147,292–298` maps Color to a peaking EQ frequency and gain (constant BW1.893); it also maps Color into limiter knee. The EQ precedes input Gain and compressor/limiter (`:356–427`), so strong-drive Color scores cannot uniquely isolate EQ. Current coefficient targets use already-smoothed coordinates, double RBJ math and global32 double interpolation; first raw activation snaps endpoints to current smoothed coordinates (`:313–326`). Color's own gate does not target-initialize its controls. Low-level/static transfer, control motion/initialization and downstream dynamics therefore remain distinct uncertainties.

A block-reanchored Float cumulative ramp is distinct from the audited unanchored current/previous-target accumulators: V3 mode1 and V6 `MeasuredColourRamp::sample()` do not reanchor at each boundary; V12 `CoefficientProgram.sample():156–176` explicitly has no endpoint snap. No exact match was found in these named sources. However, at a truly fixed target, unconditional boundary reanchoring reduces to the rounded canonical target, and cannot alone create the tiny LEFT cold/silent separation when owned equal-target/zero-LEFT-state premises hold. No arithmetic or prediction was executed here.

Off-grid parameter transport is a separate concern. Raw core decoding uses Float FMA to plain percent and then double `.01` (`Fatstack.cpp:292,434–445`). Desktop `parameterRange():19–27` plus JUCE `AudioParameterFloat::setValue():98` already stores converted plain values; desktop `syncParameters():137–143` passes Color through `dsp.set`, and wrapper `Engine::parameters():47–48` does likewise. SDK `set():387` converts plain back to normalized, while direct `setNormalised():379–385` stores the incoming normalized Float. A core-only direct-normalized change cannot recover words lost upstream. Exact C25 is not explained by the off-grid issue. Identical outputs for two public inputs would not alone prove their mapping: later arithmetic may also collapse their difference.

## Closed results retained

V11 own-wake, V16 coupled/current-corrector and V18 composition rejections remain closed; none is retuned or relabeled. V20's exact same-value Color notification null and V21's RIGHT sign-flip null are not reacquired. The latter excludes that sign-sensitive cross-channel explanation, while retaining magnitude/even/linked alternatives. V20's owned equal controls/coefficients/taps and zero LEFT preprobe state constrain basis-only explanations but do not expose reference state.

This review used source and metadata text only. No PCM, DSP/model/scalar calculations, numerical searches, compilation, rendering, plugin loading, reserved data, canonical/Git changes or device operations occurred. The staging V20 README pointer was absent; the canonical committed V20 README was found and pinned instead. Hashing of reviewed source/metadata and these additive review artifacts is the only new computation.
