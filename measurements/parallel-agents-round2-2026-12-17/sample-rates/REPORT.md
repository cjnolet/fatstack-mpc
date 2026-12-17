# Off-anchor sample-rate generalization

**Reject this candidate.** Replacing the fallback high-pass design with one nominal Float32 law worsens every tested 88.2/192 kHz recording. The new recordings also expose a useful coverage gap: accepted H2 passes all eight tested anchor-rate recordings but none of the eight off-anchor recordings at a full-peak tolerance of 1e-6 FS.

## Fixed hypothesis

Accepted sonic H2 is raw source SHA256 `677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6`, checkpoint `477e169d`. It has identified Float HP kernels at 44.1/48/96 kHz, and interpolated physical parameters with Double HP signal arithmetic elsewhere.

The private candidate substitutes a general nominal 20/30 Hz, Q=2/3 RBJ Float coefficient calculation and the existing Float DFI signal kernel only outside the measured anchor neighborhoods. It leaves all established anchor paths, gain/calibration, Color, compressor, limiter, controls and identities unchanged. It changes design and precision together, so this trial does not isolate their individual effects. There is no fitted coefficient, per-rate lookup, waveform correction, gain fit or time shift.

Earlier anchor/kernel/rate work was reviewed. No admitted existing 88.2/192 kHz captures were found in the inspected equivalence cohort; sealed/reserved/offgrid-heldout datasets and ongoing V24 packets were not used.

## Fresh black-box experiment

Sixteen new two-second, Float32 stereo recordings cover 48/88.2/96/192 kHz, Fatness0/50, Color0, Gain0 dB, Output0 dB and block128. The two independently generated fixed probes are a quiet stereo multisine and signed steps with tails. Source, probe words, plans, comparison rules and binaries were frozen before any build, native output or reference capture. These are new **selection** data, not independent validation of a fitted model.

The installed licensed Sausage Fattener1.4.1.0 is accessed only through the existing JUCE8.0.12 public offline host. All16 metadata controls verify exact rates, normalized parameters, B128, warmup0, no latency compensation, two-second boundaries and zero reported latency. No proprietary source or machine code was inspected.

Native H0 and H1 compile privately with strict established CLT-O3 flags. This trial does not build a fresh actual-H2 VST; H0 source/bridge match the previously validated native pathway. Eight anchor H0/H1 complete outputs match word for word.

| Rate | Records | H2 mean full RMS FS | Candidate mean full RMS FS | H2 worst peak FS | Candidate worst peak FS | H2/candidate passes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 48,000 | 4 | 4.97651319e-13 | same | 2.26769714e-11 | same | 4/4 |
| 88,200 | 4 | 4.29040925e-6 | 7.99435636e-6 | 4.76875575e-5 | 8.08062032e-5 | 0/0 |
| 96,000 | 4 | 7.48077159e-12 | same | 5.00815389e-10 | same | 4/4 |
| 192,000 | 4 | 9.85575092e-6 | 5.51742060e-5 | 3.50616407e-4 | 5.47252683e-4 | 0/0 |

Every off-anchor complete RMS and peak error regresses:8/8 on each metric. The predeclared screen required every off-anchor peak/RMS to avoid regression, each off-anchor rate mean RMS to improve at least1%, all values finite and established anchor words unchanged. The candidate fails outright; no second law or retune follows. All32 native outputs remain finite. Complete primary scores retain all stereo frames and tails without alignment, normalization, trimming or fitted gain.

The larger fallback discrepancy is a promising identification target, not evidence that nominal Float RBJ is the correct extrapolation or a measure of audible difference. A further study should identify one general rate-dependent transfer mechanism and validate it separately; this failed experiment supplies no product coefficients.

## Evidence and reproduction

`run.py prepare`, `build`, `reference`, `evaluate` are separate stages. Preparation refuses to overwrite the freeze. Use `/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python`; compilation and the installed reference host/plugin must be available at recorded local paths. To repeat from preparation, copy the program to a fresh empty study directory. Do not rerun reference into immutable original output paths.

`RECORDS.json` maps each index to input, reference, initial controls and rate; `audio/H0/00.wav` and `audio/H1/00.wav` use two-digit indices. `H1.patch` is the full private source change. `FROZEN-BEFORE.json`, `PROTOCOL.json`, `BUILD.json` and `REFERENCE-PROVENANCE.json` retain all source/input/library/metadata pins. `RESULTS.json` retains every case. `audit.py` independently reloads the32 saved native WAVs, recomputes full RMS/peak/raw hashes, checks16 reference metadata records,8 exact anchor controls and all frozen source/reference hashes; `AUDIT.json` passes.

No production source, shared research packet, Git branch, deployed plugin, device or release was changed.
