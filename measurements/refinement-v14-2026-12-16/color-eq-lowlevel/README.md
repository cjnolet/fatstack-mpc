# Low-level Color EQ verification — native headroom calibration successor

This separately frozen successor halves every LOW input globally. The original
`../color-eq-verification` source, 84 native predictions and six failed complete
headroom controls remain unchanged. Its actual H2/reference outputs are absent.
See [AMPLITUDE-CALIBRATION.md](AMPLITUDE-CALIBRATION.md) for the known-native
calibration and its limits. High controls and all analysis/guard thresholds are
unchanged. This is not a reference-fitted waveform or model change.

# Color EQ verification — frozen experiment preparation

This fresh black-box experiment asks whether Color produces EQ-like frequency
weighting under quiet, approximately linear conditions. It also retains loud
controls that show why a whole-plugin EQ-only interpretation would be too broad.
No DSP source, plugin build, parameter law or coefficient is changed.

Earlier work already supports a peaking-EQ model and independently identifies
Color-dependent limiter softness. V6's warmed noise/chirp spectrum tests cover
20 Hz through 0.49 Fs but use power bands; the current test adds coherent complex
response curves, matched whole-input levels, per-period stability and explicit
startup histories using the current accepted raw209 artifacts. V8 already showed
persistent startup differences, so histories remain separate. Existing isolated
limiter evidence is in `measurements/sample-accuracy-2026-12-15/dynamics-v3`;
high-drive harmonic changes alone do not independently establish its cause.

The 84 conditions per product comprise 72 quiet multisine cases and 12 high-drive
tone controls. Rates are 44.1, 48 and 96 kHz. All six Color settings use Fatness0,
the measured quarter-Gain public bin (about −12.0413 dB), and exact nominal H2
Output0 dB. The two whole-input levels use separate instances, avoiding shared
stereo-detector and cross-epoch timing confounds. Both channels contain identical
input words. Immediate and silent-first histories share identical active suffix
bytes; silence is rounded up to an even number of 128-frame calls before onset.

Each low input repeats one quantized two-second multisine period six times,
then retains a one-second zero tail. Conditioning lasts eight seconds; the last
two periods are analyzed individually. Ninety-six coherent bins span 20 Hz to
20 kHz, including the upper Color peak region near 6.72 kHz. Selection excludes
second–fifth harmonic collisions after alias folding at all three rates. The
fixed input uses seed `0xc010e014` and a constant per-tone amplitude, with no peak
normalization or output-dependent choice. The whole half-level input is an exact
power-of-two copy. At 44.1k, the two-second period is not a multiple of the host
or control clock; actual output drift/sidebands remain visible and are never
forced into a periodic model.

High controls use a coherent 1 kHz sine: twelve seconds at peak1/32, followed by
twelve seconds at exact128× amplitude, then a retained one-second tail. Color0
and Color1 run both histories at all rates. THD is diagnostic of the complete
interaction; EQ before a nonlinear stage itself changes drive and harmonics.

`prepare.py prepare` generates only inputs, plans and metadata. The pinned
existing native library produces all 84 predictions first, with a complete
output/hash lock and low-signal headroom/activity controls. Actual H2 then must
match every native output word and metadata before the reference can render.
No new compiler or plugin build is involved. Each stage needs the root's exact
source and prerequisite receipt pins in `ROOT-GO.json`:

```
SDK_PYTHON -B run.py native
SDK_PYTHON -B run.py h2-arm64
SDK_PYTHON -B run.py reference
```

The SDK interpreter is
`/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python`.
The source/input/artifact freeze also includes `analysis.py` and `plot.py`.
Their separately authorized stages consume hash-bound actual WAVs or analysis
tables. `SCHEMA.json` records exact GO field names.

Every primary H2/reference score retains the complete original stereo recording,
including zero prefixes, conditioning, level transitions and tails. No alignment,
latency compensation, normalization, fitted output gain or trim is used. The
secondary transfer plots use actual quantized input spectra and same-rate,
history, level and channel Color0 comparisons. A flat C0-relative trace means
unity relative to C0, not a flat or unity complete plugin. Sampled peaks and
half-boost crossing brackets describe the measured grid rather than a fitted
target law. All failed guards, censored widths, off-bin energy and raw errors
remain reported. No measured curve establishes exact private coefficients,
universal linearity or sonic identity.
