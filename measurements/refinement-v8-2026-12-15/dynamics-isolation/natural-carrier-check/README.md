# Owned ordinary-carrier HP check

The reconstructed float HP pair fails the four-ULP constant-magnitude gate for both period-2 `+−` and period-4 `++−−` ordinary power-of-two carriers. No inverse is used and no reference plugin is loaded or rendered by this check.

`FROZEN-BEFORE.json` pins the owned generator, dependency, 96 kHz rate, .0625 input amplitude, 288,017 frames and three reporting windows before simulation. The same measured float coefficients and explicit DFI/FMA order are used as frozen source207. Absolute magnitudes are also separated by carrier phase.

At 1.9–2.5 seconds, the period-2 HP-pair magnitude ranges from .0620929934 to .0629070103 FS, spanning 163,883 float words. Even-index samples alone span 72 ULP; odd-index samples span 37 ULP. Thus the variation is not explained solely by the period-4 quadrature phase difference. The period-4 pair also fails, spanning 78,032 words over that window. Every declared complete-window four-ULP gate fails.

Multiplying the owned period-2 HP output by the known public F0 scalar reproduces all 240,000 existing actual FATSTACK F0 right-channel samples before its first key change, bit for bit. This directly locates the behavior in the owned float HP kernels for this signal. It does not prove every proprietary internal operation or imply that an ideal infinite-precision LTI high-pass filter behaves this way.

`RESULTS.json` retains both stages, all windows and all phase-specific spans. NPY model arrays and the helper dylib remain local; source/text and hashes are checkpointed. No product, parameter, Git, device or reference-audio change occurred.
