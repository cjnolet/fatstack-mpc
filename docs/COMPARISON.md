# Comparing and tuning FATSTACK against Sausage Fattener

Use your own licensed, authorized Sausage Fattener installation. No proprietary source or plugin binaries are included. All commands below run from the FATSTACK repository root. No actual reference comparison has yet been validated.

## Setup

Use a Python environment compatible with NumPy, SciPy, Numba, Pedalboard and your plugin architecture (on Apple Silicon, match the Python and plugin architectures).
```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r tools/requirements.txt
python tools/compare.py generate measurements/input
```
On Windows activate with .venv\Scripts\activate in cmd. The generator writes 19 deterministic stereo 44.1 kHz float WAVs: four sine frequencies at four levels, a sweep, amplitude steps and noise.

## Automated dual-plugin comparison (recommended)

Build the desktop FATSTACK VST3 following [desktop instructions](../desktop/README.md). Pedalboard supports VST3 and macOS Audio Units, not VST2. Use actual installed plugin paths; the examples assume macOS and the default CMake output.
```sh
REF="/Library/Audio/Plug-Ins/VST3/Sausage Fattener.vst3"
CAND="build-desktop/Fatstack_artefacts/Release/VST3/FATSTACK.vst3"
python tools/compare.py plugins "$REF" "$CAND" --list
python tools/compare.py plugins "$REF" "$CAND" --confirm-gain-db --fatness 50 --color 50 --gain 0
```
Inspect discovered parameter names and units before confirming. Override names with --reference-params FAT COLOR GAIN and --candidate-params FAT COLOR GAIN (replace placeholders with discovered names, in that order). Use --reference-scale 1 or --candidate-scale 1 for fractional Fatness/Color; default is 100. --candidate-output-param selects the output control, set to 0 dB. Both gain controls must actually expose dB; otherwise adapt the mapping before running. Multi-plugin bundles can use --reference-name and --candidate-name.

Full sweep (use a fresh output directory after the smoke test):
```sh
python tools/compare.py plugins "$REF" "$CAND" --confirm-gain-db \
  --fatness 0 25 50 75 100 --color 0 25 50 75 100 --gain -12 0 12 \
  --out measurements/full
```
75 settings x 19 probes = 1425 renders per plugin, 2850 total, approximately 3 GB of float WAV data. The default grid is 25/50/75 for Fatness and Color and 0 dB gain. Each probe gets a fresh plugin instance; parameter readback is checked. --overwrite explicitly allows replacing existing renders. Outputs: reference/F50_C50_G0/*.wav, candidate/F50_C50_G0/*.wav and reports/F50_C50_G0.json under the chosen output root (default measurements/dual). Each setting has a manifest.

## Reference-only rendering and tuning

No FATSTACK binary is required for the numerical optimizer:
```sh
python tools/render_reference.py "$REF" --list
python tools/render_reference.py "$REF" --confirm-gain-db --fatness 25 50 75 --color 25 50 75 --gain 0
python tools/tune.py measurements/input measurements/reference measurements/tuned.json --max-evals 100
```
Reference-only options: --fatness-param, --color-param, --gain-param, --percent-scale 1, --plugin-name, --inputs, --out, --overwrite. Omitting grid options runs all 75 settings. Each setting includes a manifest with file checksums. Alternatively tune from the dual-plugin reference directory:
```sh
python tools/tune.py measurements/input measurements/full/reference measurements/tuned.json --max-evals 100
```
The optimizer uses a Numba model of the shared C++ DSP and bounded SciPy least squares. It fits attack/release, tone cutoff, threshold depth, compression strength, saturation drive and color strength against RMS envelopes and spectral bands. It holds out every fifth case, reports baseline and fitted scores and writes coefficients to JSON. --seconds limits probe duration; retain full duration for dynamics. Lower error is better; scores are scaled feature residuals, not dB. Coefficients are NOT automatically applied to C++; review holdout results and manually update FatstackDSP.h, rebuild both targets, then rerun comparison. The Python model has not been verified against compiled C++.

## WAV-only comparison (DAW or physical MPC)

Use identical 44.1 kHz stereo sessions, unity faders, no normalization/dither/other effects, identical render boundaries, 32-bit float WAV and reset state. Match input gain in dB; FATSTACK Output must be 0 dB. Preserve filenames and use F50_C50_G0-style directories. Record versions, settings and host.
```sh
python tools/compare.py compare measurements/reference/F50_C50_G0 measurements/candidate/F50_C50_G0 measurements/reports/F50_C50_G0.json
```
This also works if your reference plugin only supports VST2. Reports include RMS, peak, lag, waveform residual and harmonic amplitudes. Cross-correlation alignment can be ambiguous on periodic signals; the tuning script does not correct latency automatically. Detailed aliasing and attack/release measurements remain future work. Check latency, listen to level-matched drums, bass, vocals and synths, and test unseen material before claiming sonic equivalence. All scripts remain runtime-unverified against the licensed reference.

## Native MPC build
The desktop VST3 does not use MPC skin assets. For the native plugin, see [MPC build guide](BUILD.md) and run `python3 tools/build_mpc.py --sdk ../mpc-plugin-builder-sdk` from the repository root after supplying the final artwork and installing Pillow.

## Control validation
On MPC verify touch drag, Q-Link and double-tap for Fatness, Color and Gain at minimum/midpoint/maximum; check Mix at 0/50/100, Auto Gain off/on, and Oversampling 1x/2x/4x. Feed silence and independent left/right tones at -60/-30/-12/0 dBFS; verify meter channel identity, peak decay and hold, and output response to gain. Check preset/state restoration and CPU. The SDK Meter widget is less tested; host refresh and actual visual behavior are unverified. Oversampling changes reset filter history and may produce a transient; change while stopped until tested. For reference matching use 4x, Mix 100%, Auto Gain off and Output 0 dB. The Python tuning model represents those defaults only. No hardware test has been performed for these changes.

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

The script measures steady-state coherent FFT amplitudes at integer-Hz fundamentals, harmonics and folded harmonic frequencies through order 20, excluding collisions with in-band harmonics. Alias and harmonic errors are in dB relative to the fundamental with a -140 dBc floor; fundamental error is separately reported. Ranking uses RMS alias-bin error, not minimum alias energy. Inspect harmonic and fundamental errors before choosing a factor. Quiet bins and the noise floor can dominate this metric; inspect individual rows and listen to real material. A matching alias fingerprint does not prove the reference's internal oversampling factor. The existing numerical tuning model remains fixed at its documented 4x configuration; this sweep does not modify DSP defaults or fit coefficients. No 8x candidate mode is implemented. Actual plugin execution and hardware CPU measurements remain unverified.
