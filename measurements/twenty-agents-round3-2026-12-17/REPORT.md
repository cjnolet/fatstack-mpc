# Third twenty-agent sonic matching study

All twenty distinct workers completed actual experiments from fatstack-mpc main `4064ce92456332b7dcc0f04b260033f072adf453`, with unchanged DSP SHA256 `c655edd3a7a0c4687ef8408e7b8e6c51e4543b8b76605ec5af94f9e021452be6`. Three workers ran concurrently in overlapping waves. Nineteen DSP candidates and one spectral diagnostic were tested. **No candidate is ready for product adoption.** Runtime source and main remain unchanged; no merge, push, install, deployment or restart occurred in this new round.

[The complete twenty-row results table](EXPERIMENT-TABLE.md) links every report. Each folder retains its precise source/patch, frozen protocol, native build commands, complete raw scores, indexed lossless stereo outputs, failures and limitations. Related previous work and prospective hypothesis substitutions are disclosed; this is not a claim that every broad conceptual topology is unprecedented.

Two off-anchor ideas initially looked useful. Log-rate HP parameter interpolation improved four known records without regressions; public-fastapprox control decay passed the separate engineering selection screen, retaining one tiny strict RMS regression. Both fixed sources then failed genuine fresh licensed-reference validation. The HP law regressed fifteen of35 new records, while the decay candidate had six RMS regressions among20 new records, including a192k automation case worsening RMS by0.001045FS and peak by0.01846FS. Their measured anchor paths stayed exact. These failures are retained, with no tuning or retrospective gate changes. Neither candidate should replace main.

The other candidates tested Color control sleep lifecycle, normalized-knob frequency smoothing, knee headroom coordinates, fused DF2 and coupled-rotation realizations, pole/zero ramps, alternative detector/link/release models, compressor/limiter knee shapes, threshold/makeup smoother coordinates, numerator/denominator precision isolation, and prewarped bandwidth edges. None passed the required complete-record screens. Some improve individual conditions substantially while losing accurate controls elsewhere. Neither a favorable setting nor a tiny numerical gain earns promotion.

The diagnostic provides a more focused next direction. In the existing27-record matched-Gain0 benchmark, pooled full-record residual energy is distributed as follows:

| Frequency band | Residual energy share |
|---|---:|
|0–40Hz|0.18%|
|40–100Hz|37.65%|
|100–300Hz|37.17%|
|300Hz–1kHz|20.58%|
|1–3kHz|3.45%|
|3–10kHz|0.73%|
|10kHz–Nyquist|0.24%|

The same benchmark's FFT magnitude/phase decomposition assigns94.58% of residual energy to the phase term, versus5.42% to magnitude. Thus74.82% of benchmark error energy is between40 and300Hz. Across all159 existing records, phase accounts for75.07%, and81.03% of residual energy is below100Hz. These are descriptive mathematical decompositions of complete raw recordings, weighted by sample count. They are not perceptual audibility estimates, direct private coefficient observations, proof of a delay error, or evidence that a phase correction alone will fix the plugin. No alignment, gain fit, trimming or window selection was applied. The next investigation should discriminate low-frequency state/history mechanisms under controlled excitation rather than assume a static magnitude retune.

The coordinator independently reloaded/scored3,303 paired-record executions across24 panels, including repeats, baseline controls and20 explicitly labeled placeholder prediction records that are excluded from reference-accuracy conclusions. All recorded raw RMS/peak scores matched; applicable current-c655 baseline goldens and finite output checks passed. The55 new scored reference recordings are the35 HP and20 decay validation cases; existing159 and known16 rate records remain selection/regression data. `AUDIT.json` and its script preserve the complete panel breakdown. `AUDIT-SPECTRAL.json` independently reproduces benchmark spectral percentages using a full complex FFT and residual FFT rather than the worker's rFFT implementation.39 file-map freeze manifests show no changed files; `AUDIT-FREEZES.json` records those checks, with custom initial-wave recovery/outer-script checks in `AUDIT-STORAGE-RECOVERY-SCRIPTS.json`.

Storage filled during the first wave. Original failed compilations/truncated writes remain retained. Exact frozen libraries/sources were recovered through storage-only scripts, and all completed primary arrays were audited. Later executors use gzip-compressed NumPy payloads and content-addressed hard links for identical outputs; no samples were quantized. To free space,6,307 previous round2 `.npy` payloads were losslessly moved to sibling `.npy.gz` paths and deduplicated into1,684 unique inodes. Every decompressed original SHA256/size was independently rechecked in `STORAGE-RECOVERY-FINAL.json`; original raw hashes remain valid. Historical direct paths must now be loaded through their gzip siblings, as documented in the previous study's `STORAGE-RECOVERY.md`. No evidence was discarded. Compression/dedup journals and interrupted attempts remain here.

Diagnostic20 initially hit two analysis implementation checks: an overly strict relative Parseval check at a tiny residual, then a Nyquist endpoint roundoff boundary. Its original scripts/failures were preserved; separately frozen continuations account for absolute closure and endpoint rounding. These were analysis corrections after native rendering, not new unseen model validation or a DSP improvement. The final benchmark decomposition was independently recomputed.03 also corrects an original protocol prose error about the exact Color0 headroom identity; its fixed graph was not changed, and the stronger exact control check passed. All such limits remain in the reports.

The current useful outcome is a narrower modeling target and two independently rejected off-rate generalizations. The earlier ±36dB Gain compatibility problem and broad Color/dynamics discrepancies remain open. This study establishes no new release and no whole-plugin sonic identity.
