# Final disposition of the fresh scalar v0.2.8 cohort

**Eight of nine declared gates pass. This cohort does not accept or promote the candidate as a full sample match.** The candidate remains an isolated measured precision improvement; no product source, installed plugin or MPC artifact was promoted by this study.

The failed gate required all three quiet F0/C0/G0 reference comparisons to be bitwise exact. The 44.1 kHz and 48 kHz recordings are exact. At 96 kHz one left-channel word differs by one ULP (5.551115123125783e-17 FS); the old implementation has the same word as the candidate. The complete raw recording and ±8-frame localization remain retained in `QUIET-WORD-LOCALIZATION.md`.

All 102 actual new ARM recordings equal the previously published native208 predictions exactly. All 102 actual Intel recordings equal ARM exactly: 33,901,536 channel words per comparison. All 24 own-product silence controls are numerically zero. These checks establish this cohort's predictor and architecture agreement; they do not establish reference identity.

Main-audio mean recording RMS error improves strictly at all three rates. Primary worst maxima stay within the declared 1e-6 FS regression bound, and static Color 0 tolerance-pass counts remain 9→9, 13→13, 13→13. All 22 per-case regressions remain reported (19 main, 3 reused odd). Main, silence and reused odd conditions remain separate in `RESULTS.json` and `REFERENCE-SUMMARY.csv`.

**Large combined Color/automation residuals remain the priority.** The main bus/chirp/impulse combined-events condition retains these full-recording errors:

| Rate | Worst raw absolute error, FS | Raw recording RMS error, FS |
|---:|---:|---:|
| 44100 | 1.4785397350788116 | 0.0088418893334144769 |
| 48000 | 1.3180976212024689 | 0.0097249537472763551 |
| 96000 | 1.1604278385639191 | 0.0090271810488852661 |

Every score uses the complete raw stereo float32 recording, including startup, events, quiet interval and reentry. No alignment, gain fit, output scaling, warmup or trimmed samples were used. The microscopic quiet-word remainder is not solved here, and the large automation residuals prevent a broad exact-match claim.

Two verifier failures are preserved. First, a double-relative peak check was stricter than public JUCE JSON decimal serialization; the separately frozen continuation instead requires the exact saved peak float32 word. Second, public VST3 actual-parameter metadata reflects the host's requested-value cache rather than the core SDK roundtrip; a second separately frozen continuation requires exact requested public float32 words. Both original failures, original driver and locks, successful host attempts, minimal diffs, public JUCE source provenance and licenses remain retained. All existing reference and baseline audio was reused without rerendering. Native DSP mapping, candidate audio, plans, scoring and acceptance gates were unchanged.

Independent read-only review reproduced all 102 raw record metrics and hashes, 60 summary rows, 120 actual manifests, all 22 regressions and 829 unique dependency/evidence hashes. The honest outcome remains 8/9, with no full-match or promotion claim.

`RESULTS.json` SHA256: `20b70f979fd46ee9a512d953e7674595d38e3917c5a4b8c9b7f2df8e731a1d41`

The original automatically generated `REPORT.md` remains unchanged because it was already frozen. This additive disposition is the final interpretation. `CHECKPOINT-MANIFEST.json` selects regular source/text evidence only; audio, binary arrays, compiled libraries and symlinks remain local and are represented by their existing provenance hashes. Completed cohort files are immutable after this closeout.
