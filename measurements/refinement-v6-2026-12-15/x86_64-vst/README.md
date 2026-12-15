# Frozen Intel VST3 output verification

The unchanged universal v0.2.6 plugin and frozen universal generic host were rendered explicitly with `/usr/bin/arch -x86_64`. Rosetta successfully selected Intel execution on this arm64 Mac. No rebuild, reference render, new input, new plan, fitting, or product change occurred.

All 243 existing candidate cases were rendered: 216 audio recordings and 27 silence controls, at 44.1, 48, and 96 kHz, with the existing main block128 and odd block63/65 plans. Comparisons include the complete stereo float32 recordings, including startup; no alignment, gain adjustment, or sample removal was used.

Intel output differs from both the frozen native expectations and the previous actual ARM VST3 output:

| Rate | Recordings | Bitwise equal, including 9 silence controls | Maximum raw difference |
|---|---:|---:|---:|
| 44,100 | 81 | 10 | 0.000019490718841552734 |
| 48,000 | 81 | 11 | 0.000024557113647460938 |
| 96,000 | 81 | 9 | 0.000021755695343017578 |

Across 46,689,048 raw channel samples, 33,822,056 match bit for bit. Overall 30/243 recordings match, consisting of all 27 silence controls and 3/216 audio recordings. Mean recording RMS difference is 2.967278038093508e-7. The largest difference is the 48 kHz combined-events loud full-band chirp, present in all three block configurations. Every case and both comparisons are preserved in `RESULTS.json` and `RESULTS.csv`, including WAV/raw-audio SHA256 and maximum/RMS difference. Architecture-dependent math or compilation behavior has not been isolated by this experiment.

Full raw errors against the existing Sausage Fattener recordings were recomputed independently for the Intel output. Only 34/216 audio cases retain exactly the frozen ARM metric dictionaries. The largest absolute change in reported maximum error is 5.424022674560547e-6; largest absolute RMS-error change is 9.197021163877373e-7. These are changes in reference-error metrics, distinct from the Intel-versus-ARM raw difference above.

The following are Intel-versus-reference full raw errors. A pass requires every stereo sample within 1e-6 FS. Silence is excluded; odd block63/65 recordings reuse main inputs. `REFERENCE-SUMMARY.json` also records every sample-over-tolerance count. Earlier primary v0.2.6 acceptance statistics in `unseen-full-plugin/RESULTS.json` describe the native ARM candidate, whose bytes were previously verified against the actual ARM VST3. They must not be presented as universal architecture parity.

| Suite | Rate | Audio | Pass 1e-6 | Maximum error FS | Mean recording RMS FS |
|---|---:|---:|---:|---:|---:|
| Main | 44,100 | 56 | 5 | 0.2033824920654297 | 0.00024981311492146995 |
| Main | 48,000 | 56 | 10 | 0.15415161848068237 | 0.0002571037471768009 |
| Main | 96,000 | 56 | 10 | 0.08154785633087158 | 0.0007176640195960179 |
| Odd | 44,100 | 16 | 0 | 0.2033824920654297 | 0.0009396101292358744 |
| Odd | 48,000 | 16 | 0 | 0.15415161848068237 | 0.0009848104750361623 |
| Odd | 96,000 | 16 | 0 | 0.08154785633087158 | 0.002263640302550267 |
| Main+odd | 44,100 | 72 | 5 | 0.2033824920654297 | 0.00040310134032467095 |
| Main+odd | 48,000 | 72 | 10 | 0.15415161848068237 | 0.00041881635336777 |
| Main+odd | 96,000 | 72 | 10 | 0.08154785633087158 | 0.001061214304696962 |

`FROZEN-BEFORE.json` pins 781 dependency files, including all bundle files, host, script, inputs, plans, source snapshot, frozen native/ARM audio, reference audio, and previous evidence. All dependency hashes remained unchanged after rendering and verification. `RENDER-PROVENANCE.json` retains the nine commands, return codes, logs, and rendered-file hashes. `FINAL-HASH-AUDIT.json` freezes the completed evidence outputs.

This check establishes a cross-architecture discrepancy. Neither internal parity nor isolated sample equality establishes whole-plugin equality to Sausage Fattener.

Reproduce analysis without new audio:

```sh
../mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python measurements/refinement-v6-2026-12-15/x86_64-vst/run.py verify
```
