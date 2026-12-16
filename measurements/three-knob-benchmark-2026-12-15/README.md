# Three-knob benchmark: current-build baseline

Actual FATSTACK 0.2.9 versus SausageFattener 1.4.1.0: 2,100 public VST3 renders, including 978 primary paired comparisons and 72 paired block-size/repeat controls. This checkpoint adds evidence and test instruments only; production DSP, UI, versions and installed plugins are unchanged.

The suite covers all 125 Cartesian combinations of Fatness/Color at 0/25/50/75/100% and Gain at −36/−18/0/+18/+36 dB, plus 32 seeded Latin-hypercube off-grid points and six automation paths. It uses 44.1/48/96 kHz, immediate/delayed first audio, 128-frame blocks and additional 63-frame automation checks. The stereo probe includes quiet 20 Hz–20 kHz sweeps, level steps, stereo keys, broadband material, transients and release.

| Primary family | Recordings | Peak-error passes, ≤1e−6 FS |
| --- | ---: | ---: |
| Three-knob grid | 750 | 78 |
| Off-grid combinations | 192 | 6 |
| Automation | 36 | 0 |

Overall: **84/978 peak-limit passes**, 79/978 passes with the additional −100 dB relative RMS criterion, and zero whole-record bitwise matches. These are numeric acceptance rates, not percentages of sonic similarity. Some errors are substantial: the largest automation transient differs by 0.967933502 FS. Every original sample remains in the scores, without alignment, gain fitting, normalization or startup trimming.

Both plugins reproduce all 36 selected repeatability conditions bit for bit. An independent scoring audit rechecked all 2,100 WAV hashes, all 1,050 paired whole-recording scores and all 72 plugin-specific repeat comparisons. This finite synthetic-audio suite does not prove equivalence for every possible configuration, signal or history, and does not replace listening/ABX tests. Its counts are not directly comparable with older, different cohorts.

## Reading the checkpoint

- [REPORT.md](REPORT.md): scope, results, largest failures and audit details.
- [report.html](report.html): self-contained offline interactive Fatness × Color heatmap; select Gain, rate and startup history. Download and open in a browser; no server or network connection is needed.
- [results.csv](results.csv) and [RESULTS.json](RESULTS.json): individual complete-recording scores, with phase and six-band residual scores in JSON.
- [PROTOCOL.json](PROTOCOL.json), [JOBS.json](JOBS.json), `plans/`: controls and acceptance criteria fixed before output.
- [FROZEN-BEFORE.json](FROZEN-BEFORE.json), [OUTPUT-HASHES.json](OUTPUT-HASHES.json): original instrument/input/plugin and rendered-output bindings.
- [PLAN-INPUT-AUDIT.json](PLAN-INPUT-AUDIT.json), [SCORE-AUDIT.json](SCORE-AUDIT.json): independent checks; `logs/` contains original renderer logs and command receipts.
- [host-manifests.tar.gz](host-manifests.tar.gz): all 2,100 original host manifests, losslessly archived without audio. [MANIFEST-ARCHIVE.json](MANIFEST-ARCHIVE.json) records every member's SHA-256 and exact roundtrip verification.
- [CHECKPOINT.json](CHECKPOINT.json): publication inventory, original local directory, environment and source ancestry.

All 125 original text files are retained byte for byte. The original run's `CLOSEOUT.json` describes the completed local benchmark; this publication check-in happens afterward. Raw WAVs, generated input audio, compiled host and plugin binaries stay local. No proprietary binary or implementation is included.

## Reproducing or extending

The exact tested Fatstack executable SHA-256 is `60dca9648164b7601dc1b03803ab8b590214eafc6c70cbbbcbbd2c8afd071eaa`, from source checkpoint `30ac3e9`. This evidence branch is based on `fc50815`, which preserves that production source and records subsequent rejected research. No provisional v10 candidate is selected here.

The frozen `benchmark.py` and `audit_scores.py` deliberately retain their original absolute paths and original version checks. For another run, copy them into a **fresh local output directory**, adapt `REPO`, `HOST_SOURCE`, bundle paths and expected versions as needed, and freeze that new instrument independently. Do not overwrite this run or edit its frozen evidence in place. The reference must be a locally licensed normal VST3 installation; the generic host is built from the repository's `desktop/OfflineRender.cpp`.

The measured environment is Python 3.13.5, NumPy 2.5.5, SciPy 1.18.1 and the pinned ARM64 JUCE 8.0.12 host. Byte-for-byte reproduction also requires the pinned binaries, input generator and environment. In the new directory, run:

```sh
python benchmark.py prepare
python benchmark.py render
python benchmark.py analyze
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 python audit_scores.py
```

`prepare` writes inputs, controls, protocol and hashes before new output. `render` uses two host processes at most; `analyze` retains every failure. Existing output paths are rejected. Future DSP comparisons should preserve this suite as a fixed regression baseline and keep additional unseen validation separate.
