# Color response plotting worker

`plot.py --go ROOT-GO.json` runs only after the analysis stage. Root GO must
contain `frozen_before_sha256`, stage `plot`, and `analysis_results_sha256`.
`FROZEN-BEFORE.json` pins the plot source. `analysis/ANALYSIS.json` must contain
`source_freeze_sha256` and `files`, a map of relative CSV paths to SHA256 hashes.
The worker checks those hashes and never opens a WAV, DSP library or producer
module. Use the isolated Matplotlib interpreter provided for this study.

`analysis/transfer.csv` has columns `role`, `history`, `rate`, `color`, `level`,
`period`, `channel`, `frequency_hz`, `magnitude_db`, `phase_degrees`, `real`,
`imag`. Optional `unwrapped_phase_degrees` is preferred when present. Roles are
the actual `h2-arm64` and `reference` products. The displayed subset is fixed in
source: positive Color, period 1, channel 0. Every displayed curve retains all
96 bins on one common frequency grid. All other observations and failed guards
remain in the analysis tables; no metric selection or filtering occurs here.
Undefined responses remain gaps and are counted in the plot manifest.

Four two-row/three-column figures cover history × whole-input level. Columns
are sample rates; rows are Color/C0 magnitude and phase. Color is encoded by
color; the actual products use distinct line styles. Captions identify the
display subset and quarter-Gain/Fatness-zero conditions and direct readers to
all guard failures. These ratios do not assert whole-plugin unity or identity.

`plots/` must be absent before execution. Outputs are four scientific SVGs,
four local PNG previews and `PLOTS.json` with all source/table/output hashes and
environment versions. SVG date metadata is omitted and its hash salt is fixed;
determinism is within the recorded plotting/font environment. Existing partial
outputs are preserved on failure, with `FAILURE.json`. No source variant,
analysis change, audio rendering or retry is authorized by the plotting worker.
