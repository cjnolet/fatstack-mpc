# Actual VST3 equivalence and consistency tests

These tests compare the actual built FATSTACK VST3 with the locally installed Sausage Fattener VST3. The fitted Python coefficients remain unapplied; this report does not describe a compiled tuned build.

Across 490 cross-plugin cases, 49 met the raw maximum absolute sample-error tolerance of 1e-06; 0 were exactly sample-equal.

That total includes 49 silence cases. Among the 441 non-silence cases, 0 met the numerical tolerance and 0 were exactly sample-equal. Silence agreement does not establish agreement on audible material.

**The measured outputs do not establish numerical equivalence. Exact sonic equivalence cannot be claimed.**

## Silence separated from audio

Overall counts are preserved; non-silence errors are reported separately so silence passes do not imply audio equivalence.

| Cohort | Cases | Exact / numerical agreement | Mean / median absolute RMS level error (dB) | Median raw relative residual (dB) | Maximum sample error |
|---|---:|---:|---:|---:|---:|
| All cross-plugin | 490 | 0 / 49 | 7.794 / 6.741 | -0.580 | 4.0082 |
| Non-silence | 441 | 0 / 0 | 8.660 / 7.507 | -0.770 | 4.0082 |
| Silence | 49 | 0 / 49 | 0.000 / 0.000 | 0.000 | 1e-18 |

## Cross-plugin results

| Run | Rate / block | Cases | Exact / numerical agreement | Mean absolute RMS level error (dB) | Maximum sample error |
|---|---|---:|---:|---:|---:|
| matrix-44100-b32 | 44100 / 32 | 30 | 0 / 3 | 7.973 | 3.98642 |
| grid-44100-b128 | 44100 / 128 | 250 | 0 / 25 | 9.088 | 4.0082 |
| matrix-44100-b512 | 44100 / 512 | 30 | 0 / 3 | 7.973 | 3.98642 |
| matrix-48000-b32 | 48000 / 32 | 30 | 0 / 3 | 6.083 | 3.99304 |
| matrix-48000-b128 | 48000 / 128 | 30 | 0 / 3 | 6.083 | 3.99304 |
| matrix-48000-b512 | 48000 / 512 | 30 | 0 / 3 | 6.083 | 3.99304 |
| matrix-96000-b32 | 96000 / 32 | 30 | 0 / 3 | 5.789 | 3.84471 |
| matrix-96000-b128 | 96000 / 128 | 30 | 0 / 3 | 5.789 | 3.84471 |
| matrix-96000-b512 | 96000 / 512 | 30 | 0 / 3 | 5.789 | 3.84471 |

## Repeatability and block-consistency controls

The 310 control cases below compare repeat renders or block-size variants of one plugin. They are excluded from the cross-plugin agreement counts.

| Control run | Kind | Cases | Exact / numerical agreement | Maximum sample error |
|---|---|---:|---:|---:|
| reference-fresh-instance-repeat | repeat | 10 | 10 / 10 | 0 |
| reference-44100-block32-vs512 | reference_block_consistency | 30 | 18 / 30 | 5.38364e-10 |
| candidate-44100-block32-vs512 | candidate_block_consistency | 30 | 30 / 30 | 0 |
| reference-48000-block32-vs512 | reference_block_consistency | 30 | 18 / 30 | 4.80355e-10 |
| reference-48000-block128-vs32 | reference_block_consistency | 30 | 18 / 30 | 4.80355e-10 |
| candidate-48000-block32-vs512 | candidate_block_consistency | 30 | 30 / 30 | 0 |
| candidate-48000-block128-vs32 | candidate_block_consistency | 30 | 30 / 30 | 0 |
| reference-96000-block32-vs512 | reference_block_consistency | 30 | 18 / 30 | 1.78986e-10 |
| reference-96000-block128-vs32 | reference_block_consistency | 30 | 18 / 30 | 6.07486e-10 |
| candidate-96000-block32-vs512 | candidate_block_consistency | 30 | 30 / 30 | 0 |
| candidate-96000-block128-vs32 | candidate_block_consistency | 30 | 30 / 30 | 0 |

## Largest measured level differences

| Run | Setting | Probe | Absolute RMS level error (dB) | Raw relative residual (dB) |
|---|---|---|---:|---:|
| grid-44100-b128 | F50_C0_G0 | signed_impulses.wav | 27.576 | -0.013 |
| matrix-44100-b32 | F50_C50_G0 | signed_impulses.wav | 27.418 | -0.022 |
| grid-44100-b128 | F50_C50_G0 | signed_impulses.wav | 27.418 | -0.022 |
| matrix-44100-b512 | F50_C50_G0 | signed_impulses.wav | 27.418 | -0.022 |
| grid-44100-b128 | F50_C25_G0 | signed_impulses.wav | 27.404 | -0.015 |
| grid-44100-b128 | F50_C75_G0 | signed_impulses.wav | 27.320 | -0.007 |
| grid-44100-b128 | F50_C100_G0 | signed_impulses.wav | 27.006 | 0.011 |
| grid-44100-b128 | F25_C100_G0 | signed_impulses.wav | 26.277 | -0.018 |

## Method and interpretation

- Raw sample equality and a maximum absolute sample error of at most 1e-06 are separate tests. The latter is a numerical comparison tolerance, not an audibility threshold or a definition of exact identity.
- Input sample rate, channel count, render boundaries, finite samples, manifest file sets, and paired output lengths are checked before analysis. Control identities and normalized settings are preserved in results.json.
- Reference Gain remains at its factory normalized midpoint (0.5); FATSTACK input Gain and Output are 0 dB. The reference exposes no calibrated dB text mapping. These are specified knob positions rather than demonstrated matched gain calibration.
- Raw level and residual metrics apply no gain normalization or latency compensation. Residuals are relative to reference RMS; amplitude ratios use a 1e-12 floor. Exactly zero residual is displayed as -240 dB, including pairs of silence.
- Bounded integer-lag alignment and least-squares candidate gain are diagnostics only. They cannot turn a failed raw agreement test into a pass. Periodic probes can have ambiguous lag estimates; gain fitting may also invert polarity or trivially suppress a silent-reference mismatch.
- Alignment is bounded to ±64 samples and uses the reference channel with greatest energy. Silence is left unshifted. Signed lags indicate samples removed from the reference for positive lags or candidate for negative lags.
- Repeated-reference renders establish host/plugin repeatability. Block-consistency controls assess one plugin across block sizes. Neither establishes equivalence between different plugins.
- Synthetic and procedurally generated audio are not substitutes for blind listening on representative recorded music. No universal perceptual identity claim follows from this suite.

Detailed per-case metrics are in results.json and cases.csv. Aggregates by run, setting, and probe family are available in results.json.
