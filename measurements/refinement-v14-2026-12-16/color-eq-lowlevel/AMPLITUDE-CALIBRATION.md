# Native-only amplitude calibration before any reference output

The original `../color-eq-verification` experiment failed its declared complete
low-signal output-headroom gate. All 84 native predictions were retained, with
197,135,072 raw stereo words. Six full-level immediate 44.1 kHz LOW cases have
complete peaks from 0.35267361998558044 through 0.3594743013381958 FS, exceeding
the fixed 0.2 FS bound. The original source, inputs, native WAVs, source freeze,
prediction lock, failure receipt and logs remain unchanged and failed. No actual
H2 or Sausage Fattener reference was rendered in that experiment.

This separate successor changes one physical input setting: every LOW probe's
per-tone amplitude is globally halved from 1/2048 to 1/4096. Both whole-record
levels change by the same exact power of two, at every rate, history and Color.
The old half level's native controls already pass, so this is an explicitly
known-native feasibility calibration, not a blind native test or a value fitted
to reference output. All fresh native predictions must still pass independently
under the new source/input freeze before any actual H2/reference output.

The frequency bins and seed, phases, complete record timings and prefixes,
full/half level relation, dual-mono layout, all 84 conditions, public parameters,
high-drive controls, spectral workers, primary accuracy metrics and every guard
threshold are unchanged. In particular the complete 0.2 FS headroom bound is
retained, rather than relaxed or restricted to a favorable held window. Original
cold-start transients remain in all new complete raw comparisons. No alignment,
normalization, fitted output gain, trimming or waveform correction is introduced.

The original failure is hash-bound by this successor's protocol and freeze.
Execution, analysis and plotting workers are byte-identical copies using their
own dynamic output directory. Only input preparation amplitude and explicit
provenance/bookkeeping differ. No plugin model, Color target law, coefficient,
state, runtime source, build, UI, Git or device change is involved.
