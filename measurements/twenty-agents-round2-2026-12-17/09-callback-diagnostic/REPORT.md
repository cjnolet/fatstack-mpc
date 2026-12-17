# Experiment 09: actual full-waveform callback diagnostic

The large current-main Color25 errors do **not** depend on callback packing in this test. Every licensed-reference output is bitwise identical across blocks **31/64/96/127/128/129**, and each second-process repeat is bitwise identical to its first capture. Native current-main predictions are likewise bitwise identical across all six block sizes. This directly tests complete audible waveforms, extending the earlier feedthrough-proxy and tiny-floor experiments.

| Case | Full raw native/reference RMS FS | Full raw peak FS | Reference callback spread RMS/peak |
| --- | ---: | ---: | ---: |
| Fixed F50/C25 | 0.010303866960593775 | 0.04924064874649048 | 0 / 0 |
| Fatness automation, C25 throughout | 0.013241626101899556 | 0.09878629446029663 | 0 / 0 |
| Color automation, F50 throughout | 0.006904395402149273 | 0.0482405424118042 | 0 / 0 |

Each table value applies identically to every block size and repeat. All 36 native/reference complete-record comparisons fail 1e-6 FS. All 18 repeat comparisons and 36 comparisons to same-case b128 references are word exact, including startup, events and ending partial callbacks. No failed mismatch has been dropped or reinterpreted as agreement.

## Frozen design and measurements

One genuinely new stereo waveform uses NumPy default_rng seed **202612170920**, seven independent-phase tones from 29 to 13831 Hz, seeded broadband noise and asymmetric decaying transients. It has three amplitude regions, no initial silence, and **96173 frames at 96000 Hz**. The input is complete float WAV in `input/fresh.wav`; no prior data or reserved audio was used.

Fixed settings are F50/C25/G0 dB. Fatness automation starts F0/C25, then F50, F100 and F25 at frames **4097,30017,68333**. Color automation starts F50/C0, then C25,C75,C25 at those same frames. Output is native normalized .8 (0 dB), Gain .5 (0 dB). Public reference parameter IDs 0/1/2 are Fatness/Color/Gain. Every condition uses fresh host/plugin initialization, no warmup, no latency compensation. Each of the 12 host executions renders three cases; repeat one starts after all first-pass blocks finish.

The existing public JUCE host source was inspected: it accepts these exact arbitrary block lengths and splits callbacks at event frames, then resumes chunks from that event. The native bridge mirrors that schedule. `AUDIT.json` preserves expected callback count and callback-length counts per condition, confirms all 36 manifests have requested block/rate, all frames, zero reported latency, finite samples and unchanged prospective hashes. Callback counts are inferred from the inspected public host schedule, not proprietary plugin instrumentation.

`FROZEN-BEFORE.json` locks the runner, unchanged source, bridge, math header, SDK headers, protocol, input, records, host binary/public host source and licensed binary hashes **before native rendering**. `PREDICTIONS-BEFORE-REFERENCE.json` then locks all **18 complete native predictions** plus built dylib and build command **before first reference acquisition**. Both sets were rechecked after all measurements. The native source SHA256 is **c655edd3a7a0c4687ef8408e7b8e6c51e4543b8b76605ec5af94f9e021452be6**. No product patch was needed or made; this is the authorized diagnostic exception to candidate-change experiments.

## Evidence and reproduction

`RECORDS.json`, `PLAN.json`, `PROTOCOL.json`, `RESULTS.json`, `BUILD.json`, `AUDIT.json`, both prospective freezes, and `REFERENCE-PROVENANCE.json` hold complete machine-readable records, per-comparison metrics, commands and hashes. `native/00.npy` through `17.npy` preserve every complete native result. All **36 complete licensed-reference WAVs**, manifests and process logs remain in `reference-r{0,1}-b{31,64,96,127,128,129}/` and adjacent log files. Native files are lossless float arrays, references are full float WAVs. Every error is scored over all frames and both channels without alignment, trimming, normalization or gain fitting.

Run each following command in sequence from this folder on a fresh copy without previously generated artifacts (the prepare guard intentionally prevents replacing freezes):

```sh
PY='/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python'
"$PY" run.py prepare
"$PY" run.py predict
"$PY" run.py reference
"$PY" run.py evaluate
"$PY" audit.py
```

The exact strict C++17/O3/non-fast-math private native build command is recorded in `BUILD.json`; exact licensed host commands, successful return codes and output hashes are recorded in `REFERENCE-PROVENANCE.json`. Only public audio and parameter interactions were used. No Git, device, installer or original source modifications occurred.

## Limits

This rejects callback packing as an explanation for the large mismatch under these specific full-waveform 96 kHz initializations and event histories. It establishes neither universal reference callback independence nor whole-plugin identity. One fresh waveform, one sample rate, six block sizes and three histories were tested; the Color automation case also contains C0/C75 sections. The separate fixed and Fatness-automation cases retain C25 throughout. No model fitting, coefficient extraction, source promotion or CPU/device validation was performed.
