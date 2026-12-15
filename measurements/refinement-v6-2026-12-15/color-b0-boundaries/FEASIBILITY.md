# Feasibility and bounded preregistration

This study targets direct Color feedthrough scheduling during a public Color .11→1 or 1→.11 transition at 96 kHz. It does not repeat the older HP-active C.04/C0 ratio experiment and does not select or fit any coefficient formula.

The earlier `color-isolation` and `color-closed-loop` studies validated a right-channel 9.8e-6 guard with the exact public quarter/eighth Gain bins. A .25-second .03125 right prime first activates Color. At Color1, the 6720 Hz guard is boosted before Gain; at low Color, a 40 Hz guard can retain that activity. Post-Gain output is below the activity threshold, allowing later stages to sleep. The new experiment must establish that these conditions also hold for Color .11 and its transition, rather than assuming the prior result transfers.

Two independent input families begin at the endpoint frequency and switch frequency at the 3-second Color event: up40→6720 Hz and down6720→40 Hz. The right waveform is identical across every signed left probe and both scalar cases within a family. There are only two directions and two exact public scalar settings; no guard amplitude, timing, endpoint, or model will be adjusted after seeing audio.

Fresh left probes are individual signed 2^-17 impulses at event offsets -1,0,1,2,30,31,32,33,34,62,63,64,65,94,95,96,97. Every impulse gets a new plugin instance and matched zero. This yields 35 inputs per family and 140 total reference recordings. The event is at global phase0 modulo32. These neighborhoods observe the first three nominal32-sample boundaries; they are not a dense curve or a new full-spectrum equivalence suite.

Interpretation is conditional on all of the following, with every failure retained:

- Exact quarter/eighth right power-of-two equality throughout frames240000 through the end, and unchanged right raw bits for every left probe.
- All post-settling quarter stereo outputs below the established 9.999959729611874e-6 activity boundary.
- Inferred pre-Gain right output has no complete one-second quiet64-frame run after the prime; separately record this condition over the validated post-settling interval. Failure prevents a claim that Color remained awake.
- Left signed differential responses agree between quarter/eighth after exact4/8 rescaling within2e-17 FS across the complete interval from the earliest impulse to the recording end.
- Positive and negative first-sample b0 estimates, with matched zero removed, round to the same float32 bits at both scalar settings. Report all four values and the signed-odd estimate. If they disagree, retain the values as observations without assigning exact b0 bits.

The guard does not prove a hidden implementation state directly. These are the same causal output tests used by the earlier stage-isolation evidence, now applied to each transition and full raw interval. If they fail, no isolated b0-law interpretation will be made, and no replacement guard or widened study will run under this declaration.

Status: feasibility and next-experiment declaration only. No new reference audio, input WAV, executable runner, plan, model, or result has been generated for this study. `DECLARATION.json` fixes the proposed scope and pins the existing supporting evidence. There is no measured b0(t) result here.

Before any future execution, the public host, runner, declaration, plans, input WAVs, reference binary hash, public-bin evidence and unchanged c6f candidate snapshot must be locked together. Only public parameter automation and float32 audio may be used. No product, Git, installation, device, target-law, bandwidth, or coefficient update is part of the study.
