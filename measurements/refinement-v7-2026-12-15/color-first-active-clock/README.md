# Rejected first-active Color clock reset

Resetting the Color coefficient clock at first raw activation fails the predeclared six-case discriminator. Neither full maximum error nor full RMS improves by the required 1% at any of the three combined-event rates; both metrics regress at 44.1 kHz. The variant is rejected, with no follow-up variants or regression expansion.

| Rate | Complete maximum H0 → H1, FS | Complete RMS H0 → H1, FS | Decision |
|---:|---:|---:|---|
| 44,100 | .2033824921 → .2034549713 | .003539120748 → .003539190947 | Both regress |
| 48,000 | .1541516185 → .1540839672 | .004678297758 → .004677198733 | Below 1% gate |
| 96,000 | .08154785633 → .08149981499 | .006281829762 → .006281691081 | Below 1% gate |

At 48 kHz, maximum/RMS improve only .043886%/.023492%; at 96 kHz, .058912%/.002208%. At 44.1 kHz they regress .035637%/.001984%. The three F0/C0 controls remain byte-identical to H0 across all 576,408 channel samples. H0 reproduces all six prior actual ARM goldens exactly, totaling 1,152,816 channel samples.

The only variant change appends `frameCount=0;` to the existing `newActivation` branch. Baseline H0 is the frozen 0.2.7 source `ced2fbc53d2e99fdeddacf2992fad0de21e7e36ca637c7840bc34cf210213857`; private H1 is `51add3028658f2fb78304771930fc876e01c73eda6942fe54744cfb0766c5d80`. First-Color coefficient snapping, all targets, smoothing, gates, coefficients and HP own-wake clocks are unchanged. No bandwidth, coefficient, endpoint or history lookup was fitted.

The study reuses only the existing V6 main/block128 `combined_events` and `F0_C0_G0` loud full-band chirp cases at 44.1/48/96 kHz. The exact inputs have 45 initial zero frames. Combined-event host splits at 1/31/63 make the first hot raw chunk begin at frame 31; the F0/C0 control's unsplit first hot chunk begins at frame 0. Thus the proposed reset retimes the combined Color coefficient epoch while leaving the controls' epoch unchanged.

`PRIOR-SEARCH.json` records the search for an earlier exact test. Existing joint HP own-wake variants retain the original Color clock; the prior first-Color-wake hypothesis instead removes the first coefficient snap. This single clock-reset discriminator had not been found in those source/script records.

`DECLARATION.json` and source/dependency hashes were frozen before new native audio. `BUILD-FROZEN-BEFORE.json` pins both compiled own-source snapshots before output generation. Acceptance required each combined case to improve both complete raw maximum and RMS by at least 1%, without a greater-than-1e-6 FS F0/C0 regression. First-20-ms errors were predeclared diagnostics only; `RESULTS.json` retains them without using them to override the primary rejection. No alignment, gain fit, output normalization or sample removal was used.

An independent agent checked the source/plan/gate before outputs, then independently reread all 12 native outputs and recomputed the full/20-ms metrics and H1/H0 differences. It confirmed the rejection, exact H0 golden reproduction, unchanged controls and all frozen hashes. `INDEPENDENT-REVIEW.json` records that review.

Only frozen existing reference WAVs were read. No new reference audio, input, control plan, production source, frozen release artifact, shared SDK, Git state or device was changed. Libraries and raw `.f32` outputs remain local; the handoff contains source/text/hash evidence. This rejects this proposed clock reset as the primary fix in these conditions; it does not identify the reference plugin's actual internal clock law.
