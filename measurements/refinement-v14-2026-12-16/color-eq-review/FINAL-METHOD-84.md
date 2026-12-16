# Final Color EQ method review —84 conditions

This is the final source-only methodology recommendation for the root-approved separate-instance dual-mono design. It supersedes the matrix/paired-epoch recommendation in REVIEW.md before any input or output was generated. Earlier notes remain unexecuted. No inputs, model arithmetic, audio/WAV reads, plugin/build/render action or V13 change accompanies this review.

## Fixed matrix and lifecycle

The final matrix has72LOW conditions:3rates(44100,48000,96000) ×6Colors(0,.125,.25,.5,.75,1) ×2startup histories ×2whole-record low levels. Each level uses a separate reset instance and identical left/right input. Add12HIGH conditions:Color0/1 ×3rates ×2histories, with a low1k tone epoch then the high1k tone epoch under the fixed declared parameter settings. That is84 conditions per product. New actual H2 and reference output therefore total168 recordings, with84 native H2 predictions; this is not84 total two-product recordings.

Each LOW file contains8s nominal settling,4s measurement(two complete2s periods), then the fixed1s tail. The HIGH files contain low8s+4s then high8s+4s and1s tail. The final protocol must pin exact sample counts, levels, parameter Float words, epochs, callback plan and tail construction before input generation or model output. There are no swaps, simultaneous unequal channel levels, extra hidden warmups or adaptive epoch choices.

Whole-record global half-level inputs in separate matched instances remove the linked-stereo-drive and epoch-order confounds identified in the preliminary paired/swap proposal. Compare the same product/rate/Color/history/channel across those separate levels. Retain stereo equality/differences separately. Homogeneity and spectral agreement on these finite inputs still do not prove arbitrary-input linearity.

The silent-first prefix is ceil(8*Fs/256)*256 literal positive-zero frames:353024frames at44.1k,384000at48k and768000at96k. It ends at an even128-call boundary and matched64-chunk/global32 phase. Its44.1k duration is approximately8.005079s, explicitly not exactly8s. The immediate condition has no such prefix. Match the entire input/history/callback schedule across H2/reference and across each Color/C0 comparison. Retain the startup intervention rather than averaging histories.

## Coherent spectrum and level tests

Generate one quantized2s period and repeat those exact Float bytes. Derive the lower level from a known power-of-two copy of the whole input, not an output-normalization fit. Use the root's fixed required96-bin set and retain the explicit folded harmonic2–5 bins for every rate/period length. List actual coherent frequencies, collision cases and any diagnostic bin that coincides with an excitation line; such collisions cannot be silently treated as clean distortion measurements.

Use rectangular FFTs or equivalent complex projections over each exact complete input period. Compute inputX from the actual quantized input bytes; generated Float quantization can place small energy at nominally unexcited bins. Preserve those input/background levels and all output bins to Nyquist. No Hann/Welch averaging should conceal coherent phase, sidebands or period drift. At44.1k the2s input period is88200frames, not a multiple of32/128:it is FFT-coherent but not coherent with every host/control clock. Record each period's clock phase and report both late periods individually. Output nonperiodicity remains measured behavior; do not demand bitwise periodicity or classify every sideband automatically as a memoryless nonlinearity.

For every driven line retain absolute complex H=Y/X, magnitude, phase and input level. Compare the two whole-record levels using only their known input factor, including raw full-versus-scaled-half residuals as a separate diagnostic. A within-product Color/C0 complex quotient is useful for the effective Color effect only when matchedC0 has adequate response. Keep absoluteH too:the ratio must not hide a shared HP/scalar/C0 discrepancy. It is descriptive de-embedding, not an isolated private Color kernel or a sample correction.

Predeclare low-level headroom, persistent excitation/activity, late-period drift and approximate-linearity interpretation limits before outputs. Fatness0 and fixed attenuated Gain are useful operating conditions, not proof of private stage inactivity. If an activity, scale or stability assumption fails, retain it and report a conditional time/level-dependent effective response rather than selecting another level or late window. The8s interval is nominal settling and must earn that label through the fixed late-period checks.

## High-level controls and claims

The high1k files measure fundamental gain/phase, harmonic/alias generation and level-dependent recovery under the declared fixed settings. The low epoch in that same high-condition file gives a known own-record drive comparison; it must stay in the raw file along with the level transition and tail. Color0/1 differences can arise because EQ changes the signal entering a fixed limiter. They do not uniquely prove that Color changes a limiter-knee parameter. State that these are interaction controls, not knee-isolation tests.

Prior V6/V8 evidence already supports a frequency-selective EQ component, but Welch-only coverage, conditional effective second-order fits and the current FATSTACK source do not establish that the reference is solely a static EQ at every level/history. The V12 empty fixed unforced Float family remains unchanged. The new test can substantiate audible-band EQ behavior and quantify remaining Color/gain/phase/nonlinearity mismatches; it cannot establish exact sonic identity from magnitude curves.

## Execution and reporting gates

Lock every84 native prediction and its exact input/source/artifact hashes before actual H2. All84 actual H2 recordings must match those native predictions completely before reference output. Root must pin the executable, parameter metadata and exact event/callback plans; do not rely on decimal parameter equality. No source, level, phase, grid, history or analysis-window variant may follow output.

The primary score remains every complete raw stereo recording, from frame0 through prefixes, startup, transitions and tail, at original levels and positions. Report max/RMS, exact-word counts, error counts and every failure. Fixed late-period spectral views are additional diagnostics and do not delete startup or failed records. No aligned/gain-fitted/normalized score, measured-zero trace addition/subtraction, coefficient fit, LUT, promotion or device action follows from this review.
