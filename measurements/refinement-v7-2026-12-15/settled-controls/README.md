# Held-final-control convergence measurements

FATSTACK v0.2.6 shows only sparse floating-point audio-state residue between the tested knob histories. At the 20-second hold, the largest raw difference is 9.313225746154785e-10 FS; the largest selected-tone amplitude difference is 5.085033736831953e-10 dB. These measurements support the intended static response for these settings and signal. They do not establish bitwise identity for every sample, all settings, or perceptual identity.

The Sausage Fattener public VST3 recordings have larger differences for some low-Color histories in this particular 96 kHz test. Their controls, signal phase, amplitude scaling and activity checks pass. This observation does not establish intended knob behavior, a unique hidden cause, infinite-time dependence, or audibility. It should not become a history lookup or a requirement that FATSTACK reproduce lasting tonal changes. The previous tiny isolated impulse-history results alone did not justify a claim about lasting or audible sound dependence.

## Fixed experiment

Before audio, `FROZEN-BEFORE.json` pinned the runner, public parameter plans, input WAVs, frozen generic ARM host, reference binary hash, unchanged c6f candidate snapshot and every v0.2.6 bundle file. There were 32 recordings per product: four final Color settings (0, .04, .11, 1), four histories, and two exact power-of-two input scales. Every recording uses a new plugin instance, 96 kHz/block128, zero warmup, Fatness0, Gain0 and nominal Output0 for FATSTACK.

The same continuous stereo multisine contains 20,40,80,160,320,640,1280,2560,5120,6720,10240,15360 and20000Hz. Its float32 words repeat every4800 samples; peak is .04FS, with an exact half-amplitude control. Every final evaluation window is24000 samples (.25 seconds, five periods), beginning2,10 or20 seconds after the final request at4 seconds. The input windows at all three waits are bitwise identical. No gain fitting, alignment, latency correction, windowing adjustment or time shift is used.

All cases receive an explicit Color setter every .5 seconds through4 seconds, including unchanged requests. Histories are:

- `static`: final setting requested before the first audio and held.
- `fromlow`: 0 until the final request.
- `fromhigh`: 1 until the final request.
- `cycled`: final setting initially, then0,1,0,1,0,1,0,final at the eight event frames.

Final0/fromlow and final1/fromhigh are intentional identical-plan negative controls. They match their static full recordings bit for bit for both products and both input scales. Consequently, the 12 nonstatic comparisons per wait include two duplicate controls; they are not12 independent transition types.

The reference maps Fatness/Color/Gain to public IDs0/1/2, with Gain normalized .5. FATSTACK uses its own named parameters: Fatness0, Color normalized0..1 corresponding to0..100%, Gain.5 for0dB and Output.8 for nominal0dB. The generic VST manifest displays Output as approximately+3.5762786865234375e-7dB because of its float range conversion. The frozen own DSP explicitly anchors that normalized representation of plain0 to exact0dB, giving unity output gain. No gain adjustment was fitted to the reference.

An initial preparation assertion selected the wrong dependency-list index before any lock or audio. `PREPARATION-ATTEMPT1.json` preserves that failure, and unused `plan.json` belongs to that attempt. Only `plan-reference.json` and `plan-fatstack.json`, both pinned in the successful lock, generated audio.

## Activity, headroom and linearity controls

Every manifest's parameters, event frames, final Color bits, sample rate, block size and zero warmup were checked. After the initial .25 seconds, every64-frame chunk on each input/output channel is above the established9.999959729611874e-6 activity boundary. The smallest output stereo chunk peak across all cases/scales is .0103527652FS for the reference and .0105820317FS for FATSTACK. Maximum output peaks are .0590861663 and .0590863489FS, respectively, below the fixed .2FS headroom limit.

Full output equals exactly2×half output, bit for bit, throughout the complete postinitial recordings and every final window, for every history and both products. Together with F0 and the low peaks, this supports the intended linear, active-stage condition here. These output checks infer activity; they do not inspect proprietary hidden state.

## Primary complete-window results

The table compares each full-level nonstatic history with the same product's static history at the same wait and phase. RMS is the largest recording RMS difference, not an average across settings. All raw channel samples in the fixed windows are included.

| Product | Hold seconds | Bitwise equal /12 | Largest raw difference FS | Largest RMS difference FS | Largest selected-tone amplitude difference dB |
|---|---:|---:|---:|---:|---:|
| FATSTACK | 2 | 4 | 1.862645149230957e-9 | 8.501837903892172e-12 | 4.454103205553184e-10 |
| FATSTACK | 10 | 7 | 5.820766091346741e-11 | 2.658101026213472e-13 | 3.1631869557823326e-11 |
| FATSTACK | 20 | 7 | 9.313225746154785e-10 | 4.251405522498049e-12 | 5.085033736831953e-10 |
| Sausage Fattener | 2 | 6 | .000891517847776413 | .00041339070877109197 | 1.013193920692874 |
| Sausage Fattener | 10 | 6 | .0008856635540723801 | .0004126167210515172 | 1.0319892952022298 |
| Sausage Fattener | 20 | 7 | .0008847936987876892 | .00041276590367765955 | 1.0168717412723869 |

For FATSTACK's largest20-second difference (Color.11/fromhigh), only4 of48000 raw channel samples differ from static. The RMS difference is about−188.93dB relative to that output. Tiny tone-analysis values near1e-15dB in exactly equal controls are FFT/division rounding; they are not measured output changes.

At20 seconds, the reference's Color0 and Color1 histories all match static bit for bit. Color.04/fromlow also matches. The largest reference contrast is Color.04/fromhigh: raw max/RMS .0008847936987876892/.00041276590367765955FS, with20Hz left amplitude−1.0168717412723869dB and phase+9.362644118531177 degrees relative to static. Other low-Color maxima are .0004500020295381546FS for Color.11/fromhigh and .0005610473453998566FS for Color.11/cycled. These are finite public-output observations, not a perceptual conclusion or a proven target-generation law.

Holding the controls longer does not make every complete output window bitwise stationary: even Color0/static changes by roughly2.47e-5FS maximum between the10- and20-second windows in both products, despite identical periodic input words. That common evolution means20 seconds cannot be called mathematically fully settled from these data. Audio filter state, floating-point behavior or other hidden dynamics can remain; the experiment does not uniquely separate them. Between-history contrasts are evaluated at the same elapsed time to control this shared evolution. Their magnitude and temporal trajectory are retained rather than extrapolated to infinite time.

## What the evidence supports

The current FATSTACK response supports the intended static-control behavior for this focused F0/G0 Color experiment: the largest measured tone-level history difference is5.085033736831953e-10dB. Exact sample agreement is stricter: several histories retain a few differing float samples. Natural audio-state and rounding differences must not be described as different intended knob settings.

For the reference, particular low-Color histories produce repeatable-in-this-render measurable differences through the20-second observation. A repeat render and further state-specific controls would be needed before attributing a cause or making a broader behavioral claim. Neither the numerical differences here nor a1e-6 tolerance proves whether a listener can hear a difference. No perceptual test was performed. Only one rate, one periodic stereo signal, four Color endpoints and these defined histories were measured.

`RESULTS-reference.json` and `RESULTS-fatstack.json` retain all192 complete-window comparisons, within-history2/10/20-second contrasts, all tone amplitude/phase diagnostics, full-recording contrasts, gates and raw SHA256 values. `WINDOWS-*.csv` is the compact raw comparison table. Complete recordings, including every transition, remain available locally. `CROSS-PRODUCT-WINDOWS.json` is secondary descriptive analysis at the explicitly mapped settings and does not replace the within-product question. `INDEPENDENT-AUDIT.json` independently rereads the WAVs, verifies periodic words/evaluation phase, recomputes every window max/RMS and confirms the duplicate controls. Both frozen-after files confirm unchanged dependencies.

Reanalyse existing audio without new recordings:

```sh
../mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python measurements/refinement-v7-2026-12-15/settled-controls/run.py analyze --product reference
../mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python measurements/refinement-v7-2026-12-15/settled-controls/run.py analyze --product fatstack
../mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python measurements/refinement-v7-2026-12-15/settled-controls/audit.py
```
