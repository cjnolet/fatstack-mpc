# Fresh validation of the minimal long-idle control-wake correction

**Pass: all twelve fresh raw-native conditions meet every declared gate.** The fixed candidate sharply reduces the six long-idle wake errors while retaining all six continuous-input negative controls word for word. This validates the raw-source correction on this new panel; actual candidate VST3/wrapper, state and callback-budget checks remain separate requirements.

## Independence and protocol

The unchanged candidate is copied from `main-core/minimal-wake/H1.cpp`; H0 is that experiment's current-main raw206 source. The patch counts own-stage asleep time and seeds current Gain/makeup/threshold controls on a stage wake after at least one second below its activity threshold. All ordinary per-sample recurrences, numerical audio path, public ranges/IDs, filters, Color and limiter remain unchanged.

This panel was independently prepared after the candidate's known114-record screen. Its source, protocol, new inputs and event plans were frozen before any native or reference output. Both models were compiled privately, then all24 complete native predictions were hashed in `PREDICTIONS-BEFORE-REFERENCE.json` before any reference capture. No reference-dependent fit, source adjustment, new variant or gate relaxation followed.

A genuine new deterministic seed202612170513 produces stereo multisines plus asymmetric kick-like transients. Each2.5-second input is continuous or has exactly1.25seconds of positive-zero prefix. Rates44.1/48/96kHz, block128, Color0, Gain0dB and Output0dB are fixed. Fatness0→50 occurs one sample before the prefix end; Fatness0→100 occurs65samples before it. The same event times on continuous inputs are negative controls. No old suffix, reserved/offgrid data or sealed response is reused.

The installed licensed Sausage Fattener1.4.1.0 is rendered only through the public JUCE8.0.12 host. All12 metadata records verify initial controls, event frames/values, rate, B128, warmup0, exact boundaries, no compensation and zero reported latency.

## Complete raw stereo results

| Rate / Fatness target | H0 full peak FS | H1 full peak FS | H0 full RMS FS | H1 full RMS FS |
| --- | ---: | ---: | ---: | ---: |
| 44.1k / 50 | .821679369 | .0000135898590 | .0340558383 | 2.08046387e-7 |
| 44.1k / 100 | .956670180 | .0000195503235 | .0336028873 | 1.25110217e-6 |
| 48k / 50 | .226963554 | 5.96046448e-8 | .00586100842 | 4.89337391e-9 |
| 48k / 100 | .964038840 | .0000178217888 | .0466022685 | 1.19557218e-6 |
| 96k / 50 | .227366799 | 5.96046448e-8 | .00587314753 | 4.85878475e-9 |
| 96k / 100 | .969665596 | .0000183582306 | .0477595367 | 1.08306657e-6 |

All six expired-wake targets improve complete peak and RMS by more than99.996%. All six continuous H1/H0 outputs remain word-identical. Every one of the12conditions passes strict full peak/RMS nonregression, no numeric-pass loss, and its appropriate target/negative-control gate. All outputs are finite. Full-peak1e-6 passes rise from3/12 to5/12; the remaining startup/dynamics mismatches remain failures, not sonic identity.

The native models and reference all first cross the separately declared1e-6FS signal-significance threshold at the exact known wake frame in all six expired-wake targets. No signal-significant pre-wake response is observed. Reference reported latency is zero. This bounded onset observation is separate from EQ phase, error maxima, wrapper delay or physical I/O latency; no alignment or compensation enters any score.

Primary scores retain the complete2.5-second stereo recording, including silence, event boundaries and tails. No trimming, normalization or gain fitting occurs. These large error reductions concern a specific recovered control-state bug and are not a sonic-similarity percentage across arbitrary material.

## Evidence and reproduction

`RECORDS.json` maps each index to exact input, reference, initial controls and events. `audio/H0/00.wav` and `audio/H1/00.wav` use two-digit record indices. `RESULTS.json` retains every complete raw score, pass, gate, onset and output hash. `PROTOCOL.json`, `FROZEN-BEFORE.json`, `BUILD.json`, `PREDICTIONS-BEFORE-REFERENCE.json` and `REFERENCE-PROVENANCE.json` preserve preparation/execution order and all pins.

Use `/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python run.py` with stages `prepare`, `build`, `predict`, `reference`, `evaluate`. To repeat from preparation, copy the script into a new empty directory and retain the relative parent-model location or explicitly document a path remapping. Existing freezes refuse overwrite. The study is not a portable self-contained plugin/data bundle.

`audit.py` separately reloads all24 saved native WAVs and12reference records, recomputes full peak/RMS and raw hashes, verifies every initial/event/latency/boundary metadata field, six exact negative controls, all target gates and signal-significant onsets. `AUDIT.json` passes, with every frozen source/input/prediction/reference hash unchanged.

No production/shared source, other experiment, Git branch, deployed plugin, device or release is modified by this validation. Native fidelity is established by the prior114-record main-cache controls, not a fresh actual-candidate VST3 build in this panel. No CPU/MPC scheduling or complete-release-readiness claim is made.
