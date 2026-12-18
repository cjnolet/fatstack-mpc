# Black-box comparison against Sausage Fattener
Install a licensed copy of Sausage Fattener in a desktop DAW that can also load the SDK desktop FATSTACK VST2 build. Use identical 44.1 kHz stereo sessions, no other effects, no normalization, unity faders, identical render boundaries, 32-bit float WAV. Disable any DAW dithering. Reset plugin state between renders.
```sh
python3 -m pip install -r tools/requirements.txt
python3 tools/compare.py generate measurements/input
```
Render each input WAV through both effects, preserving filenames, into measurements/reference/F50_C50_G0 and measurements/candidate/F50_C50_G0. Match displayed input gain in dB; FATSTACK Output must be 0 dB. Record plugin versions, host, settings and sample rate. Repeat Fatness and Color at 0,25,50,75,100 percent and Gain at -12,0,+12 dB (or shared available values).
```sh
python3 tools/compare.py compare measurements/reference/F50_C50_G0 measurements/candidate/F50_C50_G0 measurements/reports/F50_C50_G0.json
```
Reports include peak and RMS levels, lag, waveform residual and harmonic amplitudes. Inspect sine levels for static transfer, steps for compression timing, sweep/noise for tonal and aliasing behavior. Alignment uses bounded cross-correlation and may be ambiguous for periodic signals. No gain normalization is performed. A low residual is not proof of perceptual equivalence. Use level-matched blind listening on drums, bass, vocals and synths as a separate test. `tune.py` fits seven coefficients of the existing model using windowed RMS and spectral-band features; it does not change DSP topology or apply the resulting coefficients automatically.

## Automated hosting (VST3 / macOS AU)
Install and authorize your own Sausage Fattener copy. Use a Python architecture compatible with the plugin. Pedalboard does not host VST2; if your version only ships VST2, use the manual DAW route above. Inspect parameter names and units first:

```sh
python3 -m pip install -r tools/requirements.txt
python3 tools/compare.py generate measurements/input
python3 tools/render_reference.py "/path/to/Sausage Fattener.vst3" --list
python3 tools/render_reference.py "/path/to/Sausage Fattener.vst3" --confirm-gain-db --fatness 25 50 75 --color 25 50 75 --gain 0
python3 tools/tune.py measurements/input measurements/reference measurements/tuned.json --max-evals 100
```
Use --fatness-param, --color-param, --gain-param for discovered names and --percent-scale 1 if the plugin exposes fractional values. Gain must actually be in dB; otherwise use the normalized JUCE-host route below. Omit the three grid flags for the full 75-setting sweep. Use --overwrite to repeat a render. Each probe uses a fresh instance and writes a float stereo WAV plus a per-setting manifest. No automatic latency correction is applied to reference renders; use matched render boundaries and inspect latency before fitting.

## JUCE host for Sausage Fattener 1.4.1

The local Sausage Fattener VST3 1.4.1.0 aborts in Pedalboard 0.9.26 while loading, but loads and renders with the JUCE 8.0.12 host in `desktop/OfflineRender.cpp`. Build `FatstackRender` using the CMake setup in `desktop/README.md`:

```sh
cmake --build build-mac --target FatstackRender -j 6
build-mac/FatstackRender_artefacts/Release/FatstackRender \
  --plugin /Library/Audio/Plug-Ins/VST3/SausageFattener.vst3 --list
```

The discovered stable IDs are `0` = `Fattness` (the plugin's spelling), `1` = `Color`, and `2` = `Gain`. The plugin exposes normalized values only, with no gain unit or dB text mapping. Factory Gain is 0.5. Gain characterization showed signal-dependent nonlinear changes; do not treat it as a calibrated output trim or assume a dB mapping.

The renderer accepts a JSON plan, such as:

```json
{"cases":[{"name":"F25_C50_G0","parameters":{"0":0.25,"1":0.5,"2":0.5}}]}
```

```sh
build-mac/FatstackRender_artefacts/Release/FatstackRender \
  --plugin /Library/Audio/Plug-Ins/VST3/SausageFattener.vst3 \
  --input /absolute/input --output /absolute/reference --plan /absolute/plan.json
python3 tools/tune.py measurements/input measurements/reference measurements/tuned.json \
  --max-evals 100 --seconds 3 --workers 6
python3 tools/evaluate_tuning.py measurements/input measurements/heldout-reference \
  measurements/tuned.json measurements/evaluation
```

`G0` in these case names means candidate input Gain = 0 dB. The reference is held at factory normalized Gain = 0.5; this is a stated comparison convention, not verified dB calibration. Candidate Output is 0 dB.

The December 14, 2026 run uses 19 three-second, 44.1 kHz stereo probes at nine fitting settings (Fatness and Color 25/50/75 percent). Six additional settings, including four intermediate pairs and two boundaries, are fully excluded from fitting. The tuner also retains its deterministic every-fifth-case internal holdout. Results, render plans, per-setting manifests, gain characterization, checksums, coefficient report, and predicted held-out WAVs are in `measurements/tuning-2026-12-14/`. See its `evaluation/REPORT.md` for results and limits.

`--workers` parallelizes finite differences and requires SciPy 1.16 or later. It does not change the objective. The Python baseline was also checked against the actual FATSTACK VST3 at Fatness/Color 50/50 using all 19 probes; see `model-vs-vst3.json`.

## Additional actual-plugin checks

`measurements/equivalence-2026-12-14/README.md` records a 25-setting actual-VST3 grid, sample-rate/block-size matrix, ten additional generated probe scenarios, and repeatability controls. All 441 non-silence comparisons failed numerical agreement; the mean absolute RMS level error was 8.66 dB. The 310 host/plugin repeat and block-consistency controls passed tolerance. The current plugins do not match exactly. The saved coefficients also improve, but do not eliminate, error on the additional probes; the fitted model is reported separately from the unchanged built/deployed plugin.

## Version 0.2 model redesign

The earlier reports above describe version 0.1. Version 0.2 replaces its topology with a measured filter/drive/compressor/limiter model and builds actual new MPC and VST3 binaries. Its results and remaining discrepancies are in `measurements/model-v2-2026-12-14/README.md`; do not confuse its compiled results with the earlier seven-coefficient Python prediction.

`tools/spectrum_validation.py` generates quiet broadband noise and quiet/moderate logarithmic chirps up to 0.49 times the sample rate, renders fixed normalized knob positions, and compares 16 audible bands, ultrasonic bands, near-Nyquist bands, and 96 fine frequency cells. Boundary-padded spectral windows include the ends of the sweeps. Reference bands below -120 dBFS are flagged and excluded from level aggregates, while all raw values and spurious candidate energy flags remain available. Final coverage at 44.1/48/96 kHz reaches 21.609/23.520/47.040 kHz respectively.

`tools/test_model_v2.py` compiles the actual DSP under address/undefined-behavior sanitizers and checks numerical lookup accuracy, parameter/audio extremes, resets, state recovery, sample rates, and identical-input in-place/out-of-place processing. The SDK simulator's separate level comparison uses persistent input phase/RNG across its two passes; the dedicated identical-input test resolves that diagnostic independently.

## Version 0.2.4 refinement

The [v4 validation](../measurements/refinement-v4-2026-12-15/README.md) separates previously used selection/regression data from a newly frozen, previously unseen suite. Primary acceptance compares complete renders without alignment, trimming, or gain fitting. Settled windows, automation event windows, and warmed full-spectrum renders are separate diagnostics. All non-silence cases still fail the 1e-6 maximum-error criterion; reports retain regressions and zero-input controls. The guarded Color alternative was tested as a compiled plugin and rejected.

## Version 0.2.5 activity model

The [v5 results](../measurements/refinement-v5-2026-12-15/README.md) add exact float-neighbor activation probes, separate stage timers, and a nominal Output-unity correction. A new seed with 72 complete idle/re-entry recordings is separated from reused data; 63/65-frame and odd-event host checks test scheduling. Broad matrix, fresh targeted tests, warmed full-spectrum diagnostics, and sanitizer/adapter parity establish different properties and remain separate. Neither the lower targeted RMS error nor the exact boundary proves complete sample accuracy.

## Oversampling and alias fingerprint comparison

Use the compiled desktop FATSTACK VST3 and your licensed reference. First discover exact exposed parameter names, values and units:
```sh
python tools/compare_oversampling.py "$REF" "$CAND" --list
```
Example only: if discovery confirms the oversampling values are strings "1x", "2x", "4x", and fixed controls accept these units, run:
```sh
python tools/compare_oversampling.py "$REF" "$CAND" \
  --oversampling-values '{"1x":"1x","2x":"2x","4x":"4x"}' \
  --candidate-fixed '{"mix":100,"auto_gain":false,"output":0}' \
  --rates 44100 --frequencies 10007 --levels -6 --fatness 75 --color 75
```
Adjust mappings to actual discovered values; gain must be in dB and mix must be fully wet. Remove the rate/frequency/level/fatness/color overrides for the full grid (216 reference probes and 648 candidate renders with three factors). Optional --reference-params and --candidate-params map Fatness, Color, Gain in that order; --reference-scale and --candidate-scale select percentage units. --reference-fixed supports additional reference controls. Use --out to retain separate reports.

The script measures steady-state coherent FFT amplitudes at integer-Hz fundamentals, harmonics and folded harmonic frequencies through order 20, excluding collisions with in-band harmonics. Alias and harmonic errors are in dB relative to the fundamental with a -140 dBc floor; fundamental error is separately reported. Ranking uses RMS alias-bin error, not minimum alias energy. Inspect harmonic and fundamental errors before choosing a factor. Quiet bins and the noise floor can dominate this metric; inspect individual rows and listen to real material. A matching alias fingerprint does not prove the reference's internal oversampling factor. The existing numerical tuning model remains fixed at its documented 4x configuration; this sweep does not modify DSP defaults or fit coefficients. This historical sweep defaults to three modes; the current MPC skin also supports 8x. Actual plugin execution and hardware CPU measurements remain unverified.

## Streaming checks without saved renders

`tools/compare.py plugins` now generates one original procedural probe at a time
when `--inputs` is omitted. It scores both plugin renders in memory, releases
them before the next probe, and writes JSON reports and parameter manifests only. `--inputs` reads
existing caller-owned fixtures without deleting them. Existing explicit capture
and manual export commands remain available for local research. See
[the test audio lifecycle](TEST-AUDIO.md).
