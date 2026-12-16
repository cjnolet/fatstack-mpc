# Detector-input float boundary: rejected reused selection

The single frozen detector-input candidate **fails selection: 6 of 9 declared gates pass**. It changes only four hot Gain recordings, with small RMS improvements at 48 kHz and small regressions at 96 kHz. The targeted startup failure is byte-identical to baseline. Raw tolerance passes remain **58/67** and complete reference-word matches remain **17/67**. No candidate is promoted.

This is reused native selection, not new reference audio or actual-plugin validation. All original startup, automation, prefix, release and tail samples remain in primary complete raw stereo scores. There is no alignment, level fit, normalization, trimming or omitted case.

## Frozen hypothesis

H0 is raw209/H2, source SHA-256 `094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b`, from Git checkpoint `30ac3e959d77d0dabc5dd3a1bf74b753a89833ea`.

H1 source SHA-256 is `6f0442f1b9dd2bd8c40d4b0254a5ad8774af40a4a03f7e1ffd4ce0bfd2f576be`. At the identified measured-rate kernels only, it projects the two compressor detector operands through the existing `measuredAudioFloat` helper before the unchanged double abs/max and linear calibration. This matches the sample boundary already consumed by compressor audio. It does not round the calibrated detector level or change audio buffers, idle observations, activation, double envelope, attack/release, threshold smoothing, P-squared normalization, public power, limiter or fallback detector expression. The only other delta is private model version metadata 209 to 210; this is not a product release.

`FROZEN-BEFORE.json`, SHA-256 `4a5b580a4d8328c23edecf1ce0e93fa3e89765ecdf0e7a5babe6585fffc9d1b1`, pins source, helper/SDK/licenses, scripts, criteria, compiler commands, control plans and reused input/reference/golden hashes before compilation or new model output. H0/H1 use paired ARM64 builds with `-O3 -ffp-contract=off -fno-fast-math`. The H2 Gain bridge is unchanged.

There are 67 unique records per model:

- 16 v9 Gain-audit records: ten static anchors, two quiet automation conditions and four hot automation conditions at 48/96 kHz.
- 42 v9 Gain inverse-confirmation records: seven fixed Gain values, full/half inputs and matched fresh histories at 44.1/48/96 kHz.
- Nine v8 temporal-separation records: F0, F100 and F0-to-F100 across weak/key-A/key-B inputs, C0/Gain0, 96 kHz/block64. These are an expected-null detector projection. Historical FATSTACK207 audio is not used as a current H0 golden.

The 58 v9 H0 outputs reproduce their saved H2 native goldens byte for byte over 71,600,372 channel words. All 134 new native outputs are finite float32 stereo with the declared frame counts/rates. Each model contains 76,784,678 complete channel words. No reference output was rerendered.

## Complete raw results

| Metric | H0 | H1 |
| --- | ---: | ---: |
| Recordings | 67 | 67 |
| Maximum error at most 1e-6 FS | 58 | 58 |
| Complete reference-word matches | 17 | 17 |
| Mean complete recording RMS error, FS | 5.938606675088883e-7 | 5.938611998905969e-7 |
| Worst complete maximum error, FS | 7.367134094238281e-5 | 7.367134094238281e-5 |

All 67 per-record maximum errors are unchanged. RMS improves in two records, regresses in two and ties in 63. The count of words different from reference worsens in two records and ties in 65; none improves. Three records have at least one retained per-metric regression. No raw tolerance pass is lost.

H1 differs from H0 in only 695 channel words, all in the four hot Gain records. Their largest mutual sample difference is 1.2636184692382812e-5 FS. A sparse changed output need not be a one-ULP change.

| Hot condition | H0 RMS FS | H1 RMS FS | Unchanged maximum FS | H1/H0 changed words |
| --- | ---: | ---: | ---: | ---: |
| 48k F0 | 1.418773752492269e-5 | 1.4187697466096046e-5 | 7.367134094238281e-5 | 116 |
| 48k F71 | 4.709400286122273e-6 | 4.709254785445596e-6 | 3.236532211303711e-5 | 95 |
| 96k F0 | 1.4256694013190682e-5 | 1.4256798991334807e-5 | 7.319450378417969e-5 | 256 |
| 96k F71 | 4.7035077780498665e-6 | 4.703624028983542e-6 | 3.820657730102539e-5 | 228 |

The 48 kHz mean hot RMS changes from 9.448568905522482e-6 to 9.44847612577082e-6 FS. The 96 kHz mean changes from 9.480100895620274e-6 to 9.480211510159174e-6 FS. All four still exceed the raw 1e-6 FS maximum threshold. The 48k F71 word mismatch count grows by two; 96k F71 grows by eight. Both 96k RMS errors worsen.

The targeted `confirmation/r44100/G4/full.wav` startup failure is entirely byte-identical H1/H0. Its raw maximum remains 6.192922592163086e-5 FS and RMS remains 1.477993589259211e-6 FS. The maximum stays at original frame 353927, right channel. The earlier frozen confirmation study locates this discrepancy within the first 4096 live frames after its prefix; no prefix or startup was removed here.

All 42 complete confirmation outputs remain identical H1/H0, and all 42 declared held windows are identical as well. The ten static and two quiet audit outputs remain identical H1/H0. All nine temporal null outputs are identical H1/H0; their existing reference accuracy remains 5/9 within 1e-6 FS. The intervention therefore leaves the earlier moving-threshold residual unresolved.

## Declared decision

| Frozen gate | Pass |
| --- | --- |
| All 58 H0 outputs exactly reproduce H2 goldens | Yes |
| All nine temporal null outputs exactly equal H0 | Yes |
| Ten static and two quiet audit outputs exactly equal H0 | Yes |
| All 42 held confirmation windows exactly equal H0 | Yes |
| Targeted startup maximum and RMS both strictly improve | **No** |
| Mean hot RMS strictly improves at each rate | **No** |
| No complete-record RMS regression | **No** |
| No complete maximum increase above 1e-6 FS | Yes |
| No lost complete raw 1e-6 pass | Yes |

No criterion, source constant or score was changed after outputs. `RESULTS.json` retains all 67 raw comparisons, all auxiliary held-window scores, every failed gate and the three regression-bearing records. The failure rejects this isolated detector boundary as the proposed improvement. It does not uniquely identify the remaining compressor law.

## Prior rounding evidence and source distinction

The earlier v8 `stage-rounding/H1.patch` did round the Input Gain output before the detector. It simultaneously rounded Color and all other module buffers, affected Input Gain idle-end observations and used raw207's older scalar audio graph and Gain range. Its broad 831-audio-record raw pass count stayed 105, with 456 RMS improvements and 375 regressions. That confounded precision study was retained without promotion. It did not contain the later v9 hot +/-36 dB Gain cohort.

The accepted v8 `scalar-audio-graph` candidate corrected compressor/limiter audio multiplication and rounding while retaining the detector. The present experiment isolates only the remaining detector operand projection on current raw209/H2. It does not reverse the accepted audio graph or reuse an earlier rejected float-envelope/retuned-attack candidate.

Fatness zero still compresses a signal that exceeds its threshold of one. Hot positive Gain and large 44.1 kHz HP startup excursions can engage it. F0 failures are therefore compatible with a dynamics error, while the current boundary change demonstrably does not solve them.

## Independent audit and retained scope

A separate read-only source/plan review checked the exact two-hunk patch, H2 bridge, all 67 records, nine criteria and 211 frozen dependency hashes while root proceeded with the run. That review did not inspect outputs and did not claim to precede output generation.

After completion, the dynamics reviewer independently:

- Rehashed all 211 frozen dependencies, all 134 output files, both compiled libraries and both compile logs; all match their locks.
- Reread all 67 input/reference/H0/H1 sets as declared-rate, declared-shape, finite float32 stereo and checked every output's raw audio hash.
- Recomputed all 201 full-record pairwise metric groups and all 42 held-window groups, including maximum frame/channel and literal uint32 mismatch counts; every published value matches exactly.
- Independently verified all 58 H0/H2 golden comparisons, summary values, all regression flags/list membership, hot means and all nine gate decisions.

The successful audit used the existing SDK environment's Python 3.13.5, NumPy 2.5.5 and SciPy 1.18.1 at `../mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python`. An initial audit invocation used system `python3` and stopped at `import numpy` with `ModuleNotFoundError`, before audio reads, scoring or file writes. The same read-only audit was rerun with the existing environment; no study artifact was changed to recover.

Key retained hashes:

| File | SHA-256 |
| --- | --- |
| RESULTS.json | `7517800429f2c727d73ffee9331a7dc19752d719177b0efc0908e0dcc23c480b` |
| OUTPUTS-FROZEN.json | `8c6f9a45a1fb1d9444ad0accf193a5e81a77711e6d3163724b6c1a39495394f9` |
| COMPILED-BEFORE-AUDIO.json | `3a94a2005848fe64159ad4338f75ca22191c019e9bae143260c43646ccf9bbfb` |

`CHECKPOINT-MANIFEST.json` selects local text/source/licenses/logs and preserves hashes/provenance for the locally retained audio and libraries. It excludes WAVs, compiled libraries and caches. Referenced historical evidence remains in its original frozen directories.

This closed finite cohort contains C0 only. No positive-Color, fallback-rate, in-place or sanitizer safety validation is claimed. No production source, Git history, UI, installed plugin, MPC, catalog or device state was changed by this study. Further general hypotheses belong to separately frozen studies. This candidate receives no promotion.

