# High-Color silent-first identification

The bounded experiment completed all 44 actual recordings and 28 prepublished native predictions. All 16 actual raw208 silent-first outputs match native predictions exactly. No target law, correction, lookup table or production candidate was selected.

Complete 30-second raw actual-baseline/reference comparisons pass 1e-6 FS in 15 of 16 conditions. The remaining case is Color .5/full at 96 kHz, with maximum error 1.259148120880127e-6 FS. These are identification results, not a full-match or promotion claim.

Counts are 16 actual baseline silent-first, 16 actual reference silent-first, and 12 actual reference immediate positive-Color recordings. Four frozen reference C0 cold controls are reused. Native predictions include the 16 silent-first conditions and 12 cold positive-Color conditions; the latter have no new actual baseline counterpart.

The first eight seconds of every silent-first input are literal positive digital zero. The next 22 seconds are the unchanged dense input bytes used for immediate recordings. Fatness 0, Gain 0 dB, and Color 0/.5/.75/1 are fixed before preparation; there is no warmup, parameter event, early guard or input retune.

The following primary scores average the full/half recording RMS errors and retain the larger raw maximum. All prefix, startup, live audio and tail samples remain included.

| Rate | Color | Mean complete raw RMS, FS | Worst raw maximum, FS | Passes ≤1e-6 |
|---:|---:|---:|---:|---:|
| 48000 | 0 | 5.16397803152e-19 | 1.00000004581e-18 | 2/2 |
| 48000 | 0.5 | 2.25584116415e-08 | 5.96046447754e-07 | 2/2 |
| 48000 | 0.75 | 1.11467396744e-08 | 3.79979610443e-07 | 2/2 |
| 48000 | 1 | 1.17631592101e-08 | 2.68220901489e-07 | 2/2 |
| 96000 | 0 | 5.16397803152e-19 | 1.00000004581e-18 | 2/2 |
| 96000 | 0.5 | 5.54156008058e-08 | 1.25914812088e-06 | 1/2 |
| 96000 | 0.75 | 1.18211591828e-08 | 3.94880771637e-07 | 2/2 |
| 96000 | 1 | 1.19540977921e-08 | 2.71946191788e-07 | 2/2 |

Every observational guard passes. The largest output peak is 0.05801855027675629 FS, well below the fixed .5 FS guard. All 64-frame live activity checks pass. All 24 live, first-128, first-4096 and held-window full/half comparisons are bitwise exact after the declared factor of two. Complete-record equality is 16/24: the eight reference silent-first prefixes retain the amplitude-independent ±1e-18 floor and fail exact power-of-two equality. These failures remain in the data.

All four new C0 reference recordings reproduce their prior complete silent-first recordings bit for bit. Their complete 22-second live suffixes also equal the reused immediate C0 controls exactly. Positive Color retains measured cold/silent differences. Complete onset-intervention maxima reach about .0261 FS and include startup; they are distinct from the held transfer contrasts below.

| Rate | Color | Cold fitted pole frequency, Hz | Silent-first fitted pole frequency, Hz | Held 14–22 s maximum amplitude difference, dB | Maximum phase difference, degrees |
|---:|---:|---:|---:|---:|---:|
| 48000 | 0.5 | 757.312011958 | 757.370324201 | 0.000362245890498 | 0.00207745834889 |
| 48000 | 0.75 | 2685.93020331 | 2685.94229611 | 0.000159406508337 | 0.000730216804639 |
| 48000 | 1 | 6720.04986092 | 6720.05093236 | 4.53742370608e-06 | 2.55654555024e-05 |
| 96000 | 0.5 | 756.936890215 | 757.371232997 | 0.00256855444635 | 0.017386240465 |
| 96000 | 0.75 | 2685.97374013 | 2685.94003402 | 0.00058525761317 | 0.00234909820635 |
| 96000 | 1 | 6720.05680425 | 6720.04998162 | 4.5599212059e-05 | 0.000210271218943 |

The generic five-coefficient fits converge with full rank, stable poles and no active bounds. Jacobian condition numbers span approximately 12.67–19.99. The fixed physical frequency bounds are 5 through min(18000,.45×rate), with the previously declared damping/numerator bounds and one nominal initialization. No b1=a1 constraint, C0 fit, adaptive restart, fitted output gain or bandwidth search was introduced.

Primary fits use left/full live 14–22 seconds. Other time/channel/half measurements and six correlated full-level fits retain covariance and variability. The 18 primary fits, 216 transfer rows and 72 history-transfer contrasts remain in RESULTS.json. Fitted pole frequencies and coefficients are conditional effective transfers. Waiting eight seconds does not prove that they are intended internal targets: updates during sleep, first-wake handling, coefficient accumulation and audio-state rounding remain possible contributors. DC is extrapolated, and nearest float words are diagnostics only.

The 12 native-only cold positive-Color predictions have mean complete raw RMS error 2.191939923877904e-7 FS and worst raw maximum 0.00017263460904359818 FS against reference. They remain explicitly separate from actual-baseline accuracy. No data were aligned, scaled, normalized, gain-fitted or trimmed.

The original dependency freeze and separately frozen C0 repeatability supplement preceded every new native or actual output. All source, inputs, plans, fitter bounds, artifacts and scoring remain unchanged. No reserved .067 output or impulse complement was rendered.

RESULTS.json SHA256: `303fe71b64a8929fc6eee1a6b9b4ef69063f089c2d5e7fa6125a9cac5c3d7d5e`

FINAL-HASH-AUDIT.json records the retained dependency/output audit. CHECKPOINT-MANIFEST.json selects regular source/text evidence only; all audio and input symlinks remain local with provenance hashes.
