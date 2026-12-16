# Fresh Color frequency-response verification

The measured low-level response is consistent with a broad peaking EQ: increasing
Color moves its boost upward in frequency and increases the peak. This verifies
the EQ-like weighting at the tested settings, levels and histories. It does not
establish that Color or the complete plugin is only an EQ, identify exact private
coefficients, or show that FATSTACK is sonically identical to the reference.

Independent earlier limiter isolation already supports Color-dependent knee
softness; see `measurements/sample-accuracy-2026-12-15/dynamics-v3/README.md`.
The fresh loud controls below show complete-chain nonlinear interaction, while
remaining insufficient to identify that controller independently.

## Inputs, calibration and provenance

There are 84 conditions per role: 72 LOW multisine cases and 12 high-drive tone
controls. All three rates (44.1, 48 and 96 kHz), both immediate/silent-first
histories, and six Color values are retained. Fatness is zero and Gain uses the
measured public quarter-gain bin, about −12.0413 dB. FATSTACK Output is nominal
0 dB. Both channels receive identical input words. Full and half levels run in
separate fresh instances at matched times and settings, so their common detector
drive changes along with the input.

Ninety-six coherent frequencies span 20 Hz–20 kHz. The same fixed phase seed and
two-second quantized period are used across rates, with second–fifth harmonic
collisions excluded after alias folding at every rate. Each input repeats that
period; the two periods after eight seconds of conditioning are analyzed
separately. A one-second zero tail is retained. Silent-first prefixes contain
353,024/384,000/768,000 zero frames at the three rates, aligning onset with an
even number of 128-frame calls. These histories remain separate; conditioning
does not prove a unique private settled target.

The [original instrument](../color-eq-verification/REPORT.md) fails six complete
native headroom controls before any actual H2/reference output. This separate
successor globally halves both LOW inputs, without changing any other physical
probe, analysis worker, threshold, condition or high control. New full inputs
equal the original half inputs word for word; high input WAVs are byte-identical.
This is disclosed known-native headroom calibration, not a reference fit. The
original source, 84 predictions and failure stay unchanged.

The new source/input freeze is
`5817b7d5b408e4df7ebddaa793987237156c74df29d62edbecd491a3df44d186`.
All 84 fresh native predictions pass the fixed controls. Maximum complete LOW
peak is 0.1797371506690979 FS, below the unchanged 0.2 bound; every active
64-frame chunk stays above the inherited activity threshold. Actual FATSTACK
then reproduces all 197,135,072 native stereo words exactly, with 48 metadata
manifests verified. Only then are all 84 fresh reference recordings produced
and their metadata verified. No plugin was rebuilt and no runtime DSP changed.

## Measured EQ-like weighting

The table selects the predeclared second measured period and left channel at
48 kHz/full input. Values are relative to matched Color0 within each product,
history, input level, period and channel. They are secondary spectral
descriptions; C0 is flat by definition in this ratio and does not mean that the
whole plugin is flat or unity. Frequencies are sampled grid maxima, not fitted
center frequencies or a new target law.

| Color | Sampled peak Hz | Immediate boost dB | Silent-first boost dB | Half-boost width bracket, octaves |
| --- | ---: | ---: | ---: | ---: |
| 0 | — | 0 by definition | 0 by definition | Undefined |
| 0.125 | 47.5 | 0.995971 | 0.998785 | 1.8033–2.0228 |
| 0.25 | 120 | 1.997942 | 1.996821 | 1.6953–1.9349 |
| 0.5 | 750 | 3.999060 | 3.999004 | 1.8115–2.0385 |
| 0.75 | 2700 | 5.999748 | 5.999727 | 1.8120–2.0383 |
| 1 | 6720 | 7.999905 | 7.999906 | 1.6987–1.9253 |

The width intervals bracket measured half-peak-dB crossings. No interpolation,
parametric fit, coefficient extraction or source retuning follows. All rates,
histories, levels, periods and channels remain in the CSV tables. The four plot
pairs display the fixed second period/left channel and every one of the 96 bins
for each shown curve, with reference and FATSTACK traces kept distinct:

- [Immediate/full](plots/color-relative-immediate-full.png)
- [Immediate/half](plots/color-relative-immediate-half.png)
- [Silent-first/full](plots/color-relative-silent-first-full.png)
- [Silent-first/half](plots/color-relative-silent-first-half.png)

Each PNG also has an adjacent standalone SVG. `plots/PLOTS.json` binds all eight
artifacts to the original plot source and ten analysis CSVs.

## Level and stationarity limits

All observational input/headroom/activity/dual-mono guards pass. All 27,648
common full/half transfer tests pass their declared limits. The maximum reference
level-transfer discrepancy is about `9.64e-16` dB and `2.52e-15` degrees at the
recorded numerical precision. This supports scale independence for these quiet
probes, without proving arbitrary-input linearity or private precision/state.

Stationarity does not pass everywhere. Exactly 400 of 27,648 per-bin tests fail:
192 for FATSTACK and 208 for the reference, concentrated in the lowest measured
band at 96 kHz. Reference maxima are 0.024547463867230855 dB and
0.1628298069625834 degrees between the two declared periods; FATSTACK maxima are
0.022974570717074573 dB and 0.10336458706688194 degrees. The fixed thresholds
remain 0.01 dB/0.1 degree. All failures and period spectra remain visible. These
curves are observations of the declared windows, not proof of perfect
stationarity or a unique filter implementation. No affected frequency is
discarded, and no guard is relaxed.

Multisine off-bin power is also retained. It can contain rounding, residual
state/time variation and nonlinear intermodulation; intermodulation can hit
driven bins too. It is not uniquely THD or an independent proof of linearity.

## High-drive interaction controls

Dual-mono 1 kHz controls spend twelve seconds at peak1/32, then twelve seconds
at exact128× amplitude before the retained zero tail. The table gives the
reference's second measured period/left channel at 48 kHz/immediate history;
both histories and all rates remain recorded.

| Color | Low-drive output THD, dB | High-drive output THD, dB | High-drive THD ratio |
| --- | ---: | ---: | ---: |
| 0 | −148.0421 | −25.8944 | 0.0507316 |
| 1 | −144.3832 | −25.2372 | 0.0547189 |

Input THD is retained separately (about −153.15 dB here); output harmonics are
measured through order20. High distortion establishes nonlinear interaction of
the whole path under high drive. EQ before compression/limiting changes the
drive and harmonics itself, so this alone cannot attribute the difference to an
extra Color limiter control. The earlier isolated knee evidence owns that causal
claim. No fitted gain or reconstructed waveform is used in primary accuracy.

## Complete raw FATSTACK/reference accuracy remains separate

All 84 complete original stereo recordings remain primary, from frame0 through
prefix, conditioning, transitions and tails. No alignment, latency compensation,
normalization, fitted output gain, trimming or sample correction is applied.
Exactly 49/84 pass the 1e-6 FS complete peak-error criterion; none is wholly
sample-identical. Worst complete peak error is 0.0016032159328460693 FS in
`r44100-immediate-low/C0125/full.wav`. The EQ-like shape and quiet level tests
do not turn those complete-record failures into passes or establish sonic
identity. This finite suite is not an overall similarity percentage.

`RAW-RESULTS.json` preserves every complete/per-channel/fixed-window score.
`analysis/ANALYSIS.json` and its ten hash-bound CSVs preserve all guard failures,
periods, channel results, widths and harmonic diagnostics. `FINAL-RECEIPT.json`
binds source, original calibration failure, native/actual receipts, raw results,
analysis, SVG/PNG artifacts and execution logs. No new algorithm, parameter law,
product build, installation, restart, UI change or publication follows.
