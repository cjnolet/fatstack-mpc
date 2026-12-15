# Sausage Fattener reference tuning — December 14, 2026

Completed against the locally installed Sausage Fattener VST3 **1.4.1.0** at `/Library/Audio/Plug-Ins/VST3/SausageFattener.vst3`.

The optimizer converged after 39 objective evaluations (275.2 seconds). It fitted seven coefficients using 136 training probes; 35 additional probes from the same nine settings were reserved by the tuner's internal split. Another **114 probes at six entirely separate settings** were used only for final evaluation.

On the four intermediate held-out settings (76 probes), weighted feature error decreased **21.3%**. Mean absolute RMS level error decreased from **8.68 dB to 5.35 dB**. This remains a substantial mismatch. Tone frequency, threshold depth, and drive reached or approached search limits. At Fatness 0, the model always passes input through, unlike the reference; coefficient fitting cannot resolve that structural difference.

- [Detailed evaluation and coefficient table](evaluation/REPORT.md)
- [Fitted coefficients and optimizer scores](tuned.json)
- [Per-case evaluation JSON](evaluation/evaluation.json) and [CSV](evaluation/cases.csv)
- [Optimization log](tuning.log)
- [Provenance, dependency versions, render checksums](provenance.json)
- [Baseline model versus actual FATSTACK VST3](model-vs-vst3.json)
- [Actual VST3 waveform and harmonic comparison at 50/50](actual-vst3-baseline-comparison.json)
- [Reference control discovery](reference-parameters.json) and [gain characterization](gain-characterization.json)

`reference/` contains the 171 fitting/internal-holdout renders. `heldout-reference/` contains the 114 fully unseen renders. `evaluation/baseline/` and `evaluation/tuned/` contain matching predicted WAVs for listening. No level normalization was used.

Reference Gain remained at its factory normalized value 0.5. FATSTACK Gain and Output were 0 dB. The reference exposes no dB text mapping, so this is a fixed comparison convention rather than calibrated matched gain. Color and Fattness use normalized knob positions, with `0` = 0% and `1` = 100%. `G0` in folder names denotes the candidate setting.

Pedalboard 0.9.26 aborted during reference initialization. The working renderer is the JUCE 8.0.12 `FatstackRender` CLI in `desktop/OfflineRender.cpp`. No proprietary plugin files were modified.

## Reproduce from the repository root

Configure CMake as described in `desktop/README.md`, then build the renderer and use Python with `tools/requirements.txt` installed:

```sh
cmake --build build-mac --target FatstackRender -j 6
build-mac/FatstackRender_artefacts/Release/FatstackRender \
  --plugin /Library/Audio/Plug-Ins/VST3/SausageFattener.vst3 \
  --input "$PWD/measurements/tuning-2026-12-14/input" \
  --output /absolute/fresh-reference \
  --plan "$PWD/measurements/tuning-2026-12-14/training-plan.json"
python3 tools/tune.py measurements/tuning-2026-12-14/input \
  /absolute/fresh-reference /absolute/fresh-tuned.json \
  --max-evals 100 --seconds 3 --workers 6
python3 tools/evaluate_tuning.py measurements/tuning-2026-12-14/input \
  measurements/tuning-2026-12-14/heldout-reference \
  /absolute/fresh-tuned.json /absolute/fresh-evaluation
```

The fitted coefficients are saved for review. They have **not been applied to the C++ DSP, rebuilt, or deployed to the MPC**.
