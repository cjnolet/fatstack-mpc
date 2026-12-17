| Agent | Tested idea | Records | RMS better / worse | Peak regressions | Outcome |
| --- | --- | ---: | ---: | ---: | --- |
| 01 | [Gain range and inverse](01-gain-mapping/REPORT.md) | 130 | 31 / 7 | 0 | Real range benefit; strict regression and compatibility limits |
| 02 | [Float compressor audio](02-float-compressor/REPORT.md) | 114 | 64 / 32 | 16 | Strict numerical rejection |
| 03 | [Exact Color unity subspace](03-unity-color/REPORT.md) | 114 | 14 / 22 | 0 | Strict numerical rejection |
| 04 | [Double FMA Color kernel](04-color-fma/REPORT.md) | 141 | 58 / 36 | 0 | Strict numerical rejection |
| 05 | [Limiter audio boundaries](05-limiter-boundaries/REPORT.md) | 141 | 85 / 38 | 17 | Strict numerical rejection |
| 06 | [Half-angle Color trig](06-color-halfangle/REPORT.md) | 141 | 34 / 38 | 0 | Strict numerical rejection |
| 07 | [Residual Color realization](07-color-residual/REPORT.md) | 141 | 39 / 50 | 0 | Strict numerical rejection |
| 08 | [Power-coordinate Color smoothing](08-amplitude-smoothing/REPORT.md) | 141 | 11 / 66 | 48 | Strict numerical rejection |
| 09 | [Log-frequency smoothing](09-log-frequency/REPORT.md) | 141 | 9 / 68 | 51 | Strict numerical rejection |
| 10 | [Smoothstep coefficient interpolation](10-color-easing/REPORT.md) | 141 | 24 / 53 | 17 | Strict numerical rejection |
| 11 | [Public-fastapprox sinh alpha](11-alpha-approx/REPORT.md) | 141 | 52 / 70 | 29 | Strict numerical rejection |
| 12 | [Double exp2 amplitude](12-exp2-amplitude/REPORT.md) | 141 | 8 / 5 | 0 | Strict numerical rejection |
| 13 | [Explicit envelope FMA](13-envelope-fma/REPORT.md) | 141 | 0 / 0 | 0 | No measurable output benefit |
| 14 | [Normalized Fatness decode](14-fatness-decode/REPORT.md) | 141 | 7 / 23 | 1 | Strict numerical rejection |
| 15 | [Normalized Color decode](15-color-decode/REPORT.md) | 141 | 0 / 0 | 0 | No measurable output benefit |
| 16 | [Float attack coefficient](16-attack-float/REPORT.md) | 141 | 38 / 32 | 0 | Strict numerical rejection |
| 17 | [Double expm1 release](17-release-expm1/REPORT.md) | 141 | 32 / 38 | 19 | Strict numerical rejection |
| 18 | [Exact short-initial-idle recovery](18-short-wake/REPORT.md) | 165 | 13 / 0 | 0 | Promising; see fixed-source follow-ups |
| 19 | [Bilinear measured-HP rate warp](19-hp-warp/REPORT.md) | 157 | 6 / 2 | 2 | 6/8 off-anchor improvements; 2 regressions |
| 20 | [Off-anchor public scalar](20-offrate-scalar/REPORT.md) | 157 | 0 / 8 | 5 | Strict numerical rejection |
