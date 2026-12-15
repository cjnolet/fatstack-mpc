# Independent model prototype

**Superseded by `iteration2/README.md`: the final transient fit identifies an amplitude-domain envelope, which is much more accurate than the preliminary energy-domain model below.**

This research uses only generated input audio and observed output renders from the locally installed reference. No proprietary code or binary internals were inspected.

## Working signal path

1. Measured fixed fourth-order high-pass path and Color peaking filter (coefficients identified independently in `../linear/`). Fixed path gain is approximately +1 dB.
2. Input drive: `34 * fatness` dB, where Fatness is 0..1.
3. Linked detector: take the larger instantaneous squared amplitude of the left/right inputs; smooth this energy with attack/release coefficients; square-root the result.
4. Feed-forward compression: gain is unity below threshold, otherwise `(detected_amplitude / threshold) ** (1/ratio - 1)`.
5. Makeup gain: `5 * fatness` dB.
6. Soft limiter: ceiling `C=10**(-.1/20)`, knee `T=.9*C`, knee width `S=.1*C`; output is unchanged below T and otherwise `sign(x)*(T+S*tanh((abs(x)-T)/S))`.

The working center-Color fit with ratio fixed at 10 uses threshold **0.9513081367**, attack **4.127371805 ms**, release **20.49388962 ms**. For each time constant tau, the envelope update coefficient is `1-exp(-1/(tau*0.001*sample_rate))`.

`research_model_full.py` is an executable end-to-end Python prototype using actual input WAVs and the measured fixed filters. `research_model.py` is the earlier detector-family identification using F0 output as a surrogate linear path; its parameters are less reliable because some F0 outputs are already limited. `research_model_refine.py` compares linked-power detector and gain-domain alternatives. Max instantaneous stereo energy followed by asymmetric smoothing performed best among the tested families.

## Results

The full model was fitted to 15 steady cases at Color 50, Fatness 25/50/75: independent noise, unequal stereo transients, drum/bass loop, harmonic pluck, and quiet multitone. It achieved -38.11 to -61.14 dB relative waveform residual and maximum absolute level error 0.038 dB on those cases. Fixed-ratio-10 parameters are preferable to the small overfit improvement from a free ratio of 9.61.

Across all 25 Fatness/Color settings and ten extended probes at 44.1 kHz (225 non-silence cases), full-render mean absolute RMS level error was **2.202 dB**, median **0.0366 dB**. After excluding the first 0.5 seconds, mean error was **0.2497 dB**, median **0.00853 dB**, and median relative waveform residual **-47.33 dB**.

Most steady probe groups had mean level error below 0.034 dB. Remaining large errors were signed impulses (1.61 dB steady mean) and overload recovery (0.55 dB). Reference startup behavior is not reproduced: full-render signed-impulse mean level error is 16.74 dB and quiet-multitone error is 2.40 dB. The initial reference transient must not be presented as solved.

These are Python research predictions, not a compiled or deployed FATSTACK result. Color responses were measured at five known grid positions; interpolation and sample-rate generalization require independent validation. The first 0.5-second exclusion isolates settled processing and does not establish whole-render equivalence. Cross-grid tests include control/probe combinations used in fitting, so they are broad validation rather than a completely independent holdout.

Files: `full-model-fits.json`, `full-grid-evaluation.json`, `compressor-family-fits.json`, `fixed-ratio-fits.json`, and `refined-fits.json`.
