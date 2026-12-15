# Additional FATSTACK / Sausage Fattener tests

Completed December 14, 2026 using the actual FATSTACK 0.1.0 VST3 and Sausage Fattener 1.4.1.0 VST3.

**The plugins do not match exactly.** Of 490 comparisons, all 441 non-silence cases failed the maximum absolute sample-error tolerance of 1e-6. Mean absolute RMS level error on those audio cases was **8.66 dB**, with a median of **7.51 dB**. The other 49 cases were silence; their differences were at approximately 1e-18 and passed tolerance. No cross-plugin pair was sample-identical.

The host controls were consistent: all **310** repeated-render and block-size comparisons passed tolerance. The ten fresh-instance reference repeats were sample-identical. The largest block-size difference was approximately 6.1e-10, far below the cross-plugin differences.

## Coverage

- 25 Fatness/Color combinations (0/25/50/75/100 percent) at 44.1 kHz / 128 frames.
- Three settings (0/0, 50/50, 100/100) across 44.1/48/96 kHz and 32/128/512-frame blocks. The 44.1 kHz / 128-frame cases are shared with the grid, giving 490 unique comparisons overall.
- Ten deterministic, newly generated probe files/scenarios per rate: silence, signed impulses, quiet multitone, loud intermodulation tones, independent stereo noise, left-only excitation, unequal stereo transients, synthetic drum/bass and pluck examples, and overload recovery. These are procedural signals, not recorded music or a blind listening test.
- Exact render boundaries, short final blocks, finite stereo samples, actual control settings, and reported plugin latency are checked or recorded.
- Raw null residuals plus separate integer-delay and optimal-gain diagnostics. Compensated diagnostics do not change the acceptance result.

Reference Gain remains at its factory normalized value 0.5; FATSTACK input Gain and Output are 0 dB. The reference exposes no calibrated dB mapping. These tests specify knob positions rather than asserting calibrated identical gain.

At 50/50 and 44.1 kHz, actual-plugin level error was 9.07 dB for the synthetic drum/bass loop and 12.35 dB for the harmonic pluck. Even after optimal diagnostic gain and integer-delay compensation, relative waveform residuals were -2.21 dB and -6.44 dB respectively. Level compensation does not remove the waveform differences.

## Fitted-model check

The saved fitted coefficients were additionally evaluated on the 250 new-probe grid cases using the Python model at 44.1 kHz. Nine of the 25 control settings overlap fitting settings; 16 do not. All ten probe files differ from the fitting inputs, although some signal families overlap.

On that set, weighted feature error decreased 17.9%, and mean absolute RMS level error decreased from 9.09 dB to 6.48 dB (including silence cases). This is improvement, not equivalence. See the separate model report below. These predictions have not been compiled or installed. The actual VST3 and MPC plugin remain the original baseline.

Fatness 0 is a structural limitation: FATSTACK passes the input through at fixed Gain/Output for every choice of its seven fitted coefficients, while the reference processes audio there. Further coefficient optimization alone cannot make the current model identical.

## Results

- [Actual VST3 report](analysis/REPORT.md), [JSON](analysis/results.json), and [per-case CSV](analysis/cases.csv)
- [Additional fitted-model report](tuned-model-evaluation/REPORT.md) and [JSON](tuned-model-evaluation/evaluation.json)
- [Run matrix and plugin identities](run-index.json)
- [Audio checksums and binary provenance](provenance.json)
- `input-*/manifest.json`: generated source definitions and checksums
- `renders/`: local reference/candidate WAVs and per-setting manifests
- `tuned-model-evaluation/baseline/` and `tuned-model-evaluation/tuned/`: local model predictions

Generated WAVs and build binaries are excluded from Git; definitions, plans, metadata, metrics, and reports are versioned. No proprietary plugin files were modified or committed. No additional MPC deployment or restart was performed.

## Reproduce

Build `FatstackRender` using `desktop/README.md`, install `tools/requirements.txt`, and choose a fresh output directory:

```sh
for rate in 44100 48000 96000; do
  python3 tools/extended_probes.py --sample-rate "$rate" --out "measurements/new-comparison/input-$rate"
done
python3 tools/run_extended_comparison.py \
  --root measurements/new-comparison \
  --host build-mac/FatstackRender_artefacts/Release/FatstackRender \
  --reference /Library/Audio/Plug-Ins/VST3/SausageFattener.vst3 \
  --candidate dist/FATSTACK.vst3 --workers 2
python3 tools/check_equivalence.py \
  measurements/new-comparison/run-index.json measurements/new-comparison/analysis
python3 tools/evaluate_tuning.py \
  measurements/new-comparison/input-44100 \
  measurements/new-comparison/renders/grid-44100-b128/reference \
  measurements/tuning-2026-12-14/tuned.json \
  measurements/new-comparison/tuned-model-evaluation --mixed-settings
```
