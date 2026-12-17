# 15 — detector-only 10 Hz first-order highpass: rejected

One fixed, compiled candidate was tested on all 159 known regression records. It adds a per-channel double first-order detector filter `y=a*(yPrevious+x-xPrevious)`, with `a=exp(-2*pi*10/sampleRate)`, zero histories on reset, and unconditional state advance on every compressor frame, including sleep. The linked level becomes `max(abs(hpL),abs(hpR))*existingLinear`. Original audio samples feed the unchanged reduction/makeup path. Threshold, controls, gates, short-wake helpers and public parameter contract remain unchanged. No parameters were fitted or candidate revised after results.

The physical hypothesis was conventional additional subsonic rejection in a feedforward sidechain. It fails this screen; no adoption or further validation is proposed.

## Actual results

| Measure | Result |
|---|---:|
| Records / exact baseline goldens | 159 / 159 |
| Finite native outputs | All |
| Raw RMS improved / regressed / unchanged | 3 / 78 / 78 |
| Raw peak regressed | 77 |
| Existing ≤1e-6 peak passes H0 → H1 | 53 → 53 |
| Shared proxy mean loss H0 → H1 | 0.0190766613 → 0.0750094649 dB |
| Active proxy records | 141 |
| Proxy loss regressions | 81 |
| Proxy p95 guard failures (>0.25 dB) | 33 |
| Strong spectral improvements | 0 |
| Old strict / new proxy decisions | REJECT_OR_NO_BENEFIT / NO_PROXY_PROMOTION |

Worst RMS increase is `r44100/p8192/F100_before65/expired_wake`: 1.70950e-6 → 0.0177886 FS, peak 2.02656e-5 → 0.215070 FS. All three RMS improvements occur in v7 cases 0943/0946/0948; their proxy losses worsen. The largest RMS improvement (0948) is 0.0210165 → 0.0209855 FS, while proxy loss worsens 0.227750 → 0.283102 dB. No favorable case overrides the broad degradation.

## Prior coverage and limits

Reviewed the round1/round2/round3 experiment tables before testing, including prior normalized/power/log detectors and per-channel followers. Reviewed the exact earlier `FATSTACK-build/fatstack-mpc/measurements/sample-accuracy-2026-12-15/dynamics-v3/color_detector_check.py` and its README: that alternative substitutes a separate C0 F0 reference detector path while preserving the actual C50 audio path; its reported tone/noise maxima worsen to .277/.040 FS. This candidate retains the existing post-Color detector tap and adds a fixed conventional 10 Hz filter instead. General sidechain filtering is not claimed novel. Earlier failed results remain failed.

Bounded searches of current workspace Python/Markdown/C++ and earlier dynamics measurement JSON, and the assigned read-only worktree tools, did not locate an exact earlier preHP detector implementation. Thus exact preHP model review could not be completed; the coordinator was informed and requested no expanded search. This is a coverage limit, not a novelty claim. The candidate does not bypass the existing audio HP stages.

The shared perceptual method is a heuristic screen, not an audibility certificate. These are known selection/regression records; there is no fresh validation, human listening, or wrapper/MPC/CPU adoption evidence. No claim of inaudibility is made.

## Reproduction and retained evidence

Run `'/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python' fatstack-perceptual-round4-20261217/15-sidechain-highpass/run.py` only in a fresh owned folder, because the runner refuses to overwrite an existing frozen trial.

- `run.py`, `CANDIDATE.cpp`, `PROTOCOL.json`, `FROZEN-OUTER-BEFORE.json`, `VERIFIED-FREEZES.json`: exact fixed outer script/source/protocol/data freeze before outputs; all hashes verified unchanged afterward.
- `trial/H0.cpp`, `trial/H1.cpp`, `trial/H1.patch`, `trial/BUILD.json`, `trial/build/*/compile.log`: exact sources/patch and actual strict compiler commands/library hashes. Both compiled successfully with fast math/FMA contraction/reassociation disabled.
- `trial/RECORDS.json`, `trial/FROZEN-BEFORE.json`: exact 159 records, input/reference/golden, SDK/header and build-source hashes before compilation/output.
- `trial/audio/{H0,H1}/*.npy.gz`: complete raw stereo float arrays, compressed and hardlinked by the supplied runner to shared content-addressed storage. No alignment, gain fitting, trimming, or normalization in primary scores.
- `trial/RESULTS.json`, `trial/SUMMARY.json`, `trial/PERCEPTUAL.json`: complete raw metrics, all per-record proxy features, method hash, guard failures, and historical strict outcome.
- `ALL-REGRESSIONS.json`: all 159 paired raw/proxy summaries and every RMS/peak/proxy loss regression; `report_results.py` produces this derivative index.

Only the numbered experiment folder and the runner's mandated shared content-addressed audio store were written. No Git, product, reference plugin, SDK, or earlier study changes were made.
