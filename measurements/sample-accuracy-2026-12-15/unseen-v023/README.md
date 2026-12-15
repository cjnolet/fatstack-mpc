# New frozen validation for 0.2.3

This suite was generated after model selection with seed 2026121503. Neither
plugin, its DSP source, nor the suite inputs/plans were changed after looking at
its results. No audio alignment, latency compensation, or level fitting was used.

Each candidate has 48 comparisons against the reference: 36 procedural audio and
12 named-zero cases. Three new signals cover 20 Hz through .49 Fs at 44.1, 48, and
96 kHz. They combine dense random phases, sparse multiband material, and alternating
stereo keys. Three static cases use Colors .19, .63, and .92; a fourth case moves
Fatness, Color, and Gain together at odd sample positions, including Gain ±7 dB.
Every recording is shorter than 2.402 seconds.

At a raw absolute sample tolerance of 1e-6, all 36 audio pairs fail for both
versions; all 12 zero-input pairs pass. The reference's tiny approximately 1e-18
zero-input floor explains the nonzero silence error and its uninformative 0 dB
relative error.

Version 0.2.3 improves RMS in 29 of 36 audio cases and maximum error in 23 of 36.
Mean audio RMS error falls by 65.0%, from .002184 to .0007649 FS. Median relative
RMS error improves from -47.06 to -59.52 dB. The worst sample error nevertheless
increases from .05078 to .05249 FS, in the same 44.1 kHz C92 alternating-key case
at frame 237. This is improvement with a measurable regression, not sample equality.

`report.json` lists every comparison, failure, sample count above tolerance, worst
position, raw metric, and output hash. `SUMMARY.md` contains the compact table.
`frozen-before.json` and `frozen-after.json` are identical and retain plugin-tree,
host, script, input, plan, and frozen source-manifest hashes. All 144 output WAVs
have independently verified hashes in `outputs-sha256.json`. `render-commands.json`
and the render logs retain the exact commands and successful exit status.

Reproduction script: `tools/validate_unseen_v023.py`. It refuses to overwrite an
existing frozen suite. Existing results must be preserved before running it in a
fresh output location. No hardware connection, installation, or deployment occurred.
