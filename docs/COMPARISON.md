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
Reports include peak and RMS levels, lag, waveform residual and harmonic amplitudes. Inspect sine levels for static transfer, steps for compression timing, sweep/noise for tonal and aliasing behavior. These latter probes currently have aggregate metrics only; detailed spectral/attack/release fitting is future work. Alignment uses bounded cross-correlation and may be ambiguous for periodic signals. No gain normalization is performed. A low residual is not proof of perceptual equivalence. Use level-matched blind listening on drums, bass, vocals and synths as a separate test. The script does not automate proprietary plugin rendering or fit DSP parameters yet. No comparison has been run against the original.

## Automated hosting (VST3 / macOS AU)
Install and authorize your own Sausage Fattener copy. Use a Python architecture compatible with the plugin. Pedalboard does not host VST2; if your version only ships VST2, use the manual DAW route above. Inspect parameter names and units first:

```sh
python3 -m pip install -r tools/requirements.txt
python3 tools/compare.py generate measurements/input
python3 tools/render_reference.py "/path/to/Sausage Fattener.vst3" --list
python3 tools/render_reference.py "/path/to/Sausage Fattener.vst3" --confirm-gain-db --fatness 25 50 75 --color 25 50 75 --gain 0
python3 tools/tune.py measurements/input measurements/reference measurements/tuned.json --max-evals 100
```
Use --fatness-param, --color-param, --gain-param for discovered names and --percent-scale 1 if the plugin exposes fractional values. Gain must actually be in dB; otherwise do not use this script until its mapping is adapted. Omit the three grid flags for the full 75-setting sweep. Use --overwrite to repeat a render. Each probe uses a fresh instance and writes a float stereo WAV plus a per-setting manifest. No automatic latency correction is applied to reference renders; use matched render boundaries and inspect latency before fitting. The hosting script has not been tested against the proprietary plugin.
