# Closed equal-position Gain audit

**Frozen promotion result: FAIL (6/7 gates pass).** The sole failed gate
requires every declared static mapping guard, including the center anchor.
No thresholds, scores, sources or plans were changed after outputs.

All64 actual outputs and32 native predictions completed. The32 native
predictions were frozen before actual audio. Each of raw208 ARM, raw209 ARM
and raw209 Intel equals its native predictor in all16 recordings:
14,976,000 float32 channel words per role. Center Gain is unchanged.

| Complete raw comparison | Raw208 | Range-only raw209 |
|---|---:|---:|
| Mean recording RMS error | 0.0343698731065 | 2.36956185507e-06 |
| Worst absolute error FS | 0.793934330344 | 7.36713409424e-05 |
| Bitwise exact recordings | 2/16 | 10/16 |
| Recordings within1e−6FS | 2/16 | 12/16 |

All10 static Gain anchor recordings are bitwise exact to reference.
Both quiet off-grid automation recordings pass1e−6FS but differ in sample
words. The four hot automation recordings still exceed1e−6FS. All eight
non-center static RMS scores improve; every rate/family mean RMS improves.
Per-metric regressions retained: 0.

The declared waveform periodicity and full/half-linearity guards fail in
the reference and candidate identically at center Gain. At48kHz center
the fixed-half waveform difference reaches1.97464e−6FS; at96kHz it reaches
5.72810e−6FS. At+36dB these grow to0.000124604 and0.000361428FS.
Reference/candidate static recordings remain bitwise identical, including
these observations. Center-anchor guard propagation marks all relative
mapping rows invalid under the frozen rules. This is not evidence of a
candidate/reference difference, but the failed predeclared gate stands.
Headroom, activity and RMS full/half level guards pass.
Fixed72span diagnostic error is at most 0.000161837166559dB, below.005dB;
that diagnostic does not override its failed waveform guards.

| Promotion gate | Pass |
|---|---|
| architecture_and_center | True |
| all_reference_and_candidate_static_mapping_guards | False |
| fixed72_dB_span_within_point005_dB | True |
| all8_noncenter_static_complete_RMS_improves | True |
| each_rate_family_mean_complete_RMS_improves | True |
| no_individual_maximum_increase_above_1e_minus6_FS | True |
| no_lost_raw_1e_minus6_pass | True |

The first frozen analysis attempt failed only during JSON serialization of
NumPy boolean guard values, leaving an empty results file. Root approved
an additive, separately frozen adapter that converts only `np.generic`
scalars with `.item()`. It serialized240 booleans, kept `allow_nan=False`,
preserved the empty attempt and failure receipt, and reran the unchanged
analysis. No audio was rerendered. The original source/scorer hashes remain
unchanged. The earlier unfrozen input-period preflight failure and original
input hashes are also retained.

This is a closed finite cohort, not whole-plugin sample identity. No new
candidate, fit, mapping correction, source edit or output overwrite followed
the observed results. Remaining Gain arithmetic and nonlinear interactions
require a separately declared study.
