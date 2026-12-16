# Four-case full-waveform review

The independent numerical/source audit passes with no blocker. Only the four
accepted-H0/reference cases and their inputs were decoded. No candidate output,
sealed data, renderer or chart helper was loaded or executed.

| Existing accepted-core example | Complete stereo peak error FS | Complete stereo RMS error FS |
| --- | ---: | ---: |
| Static, 96 kHz, Fatness 50%, Color 25%, Gain 0 dB | 0.0598739982 | 0.00793755246 |
| Rapid automation, 44.1 kHz, post-hoc worst case | 0.967933502 | 0.0181293006 |
| High-drive stress, 96 kHz, Gain +36 dB | 0.116742864 | 0.0142405064 |
| Centered controls, 48 kHz, chosen by coordinates | 0.0000882148743 | 0.00000657980666 |

These categories remain distinct. The automation example is the largest peak
and RMS error in the closed 930-record accepted-core metrics. The high-drive
example has the largest static-grid RMS. The centered-controls example was not
chosen for a large error. All are synthetic benchmark signals, not representative
music listening tests. Residual size and graphical magnification do not establish
audibility or a sonic-similarity percentage.

All original file hashes and accepted209 raw-PCM proof hashes match. Complete
stereo and per-channel peak/RMS/reference-RMS, exact-word counts, threshold
counts, ordered Float distances and maximum-error witnesses match the closed
metrics. The global peak samples and signed FATSTACK-reference errors were
verified directly. Independent `fsum` RMS calculations agree within the stated
1e-15 FS numerical check. FS-to-dBFS and error/reference-RMS dB labels agree.

Every one of the 4,096 overview bins was checked against its original source
slice: all 49,152 min/max bounds are exact, the bins cover every original frame,
and channel/product/residual extrema are preserved. Residuals are computed from
full-resolution Float64 subtraction before binning. No decimation, fitted gain,
latency shift, startup removal or tail trimming is used.

The 50 ms interval exactly matches the declared first-argmax Float64 cumulative
stereo-energy rule. The 256-sample peak zoom has its original frame interval.
Source review confirms both zooms draw all original samples with simplification
disabled; no interpolation or waveform transformation is introduced. Peak
location is not a measured audio latency.

Both products share the stated output scale. Every per-case residual scale and
its display magnification is correct and explicitly labeled; the centered case
uses about 11,206 times the output-panel visual magnification, without amplifying
its audio. This distinction matters when comparing visually similar residual
heights between cases.

All eight figure hashes and the four-page PDF hash match the pinned chart
receipt. Root reports inspecting the static96k and automation44k layouts without
overlap; this independent review checks PCM, source, numerical exports and
artifact integrity rather than pixels. The original source-only plan remains
unchanged. No chart source/output, model, V17 file, production state, build,
Git state or device was changed by this review.
