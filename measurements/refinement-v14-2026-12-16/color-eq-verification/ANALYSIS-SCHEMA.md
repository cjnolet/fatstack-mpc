# Secondary Color analysis worker

`analysis.py --go ROOT-GO.json` requires the agreed `FROZEN-BEFORE.json` file
map, matching `frozen_before_sha256`, stage `analysis`, `raw_results_sha256`,
and an exact `analysis_output_WAV_sha256` map containing all 168 actual H2 and
reference WAVs. The 84 complete raw H2/reference scores remain external primary
evidence; this worker does not normalize, trim, align or fit those waveforms.
Native predictions remain the executor's separate baseline/artifact proof.

With stage `analysis` authorized, `--synthetic` runs only handdeclared coherent
gain, phase, width/censoring and signed-zero controls and writes
`analysis-synthetic.json`. It needs no actual output or raw-result receipt. No
numerical control has executed during source preparation.

The worker reads the frozen 84-record and 96-bin schemas. Every actual role,
period and channel is kept separately before any plot selection. Exact actual
quantized input FFTs provide absolute transfer, then matched C0 transfer provides
the explicitly secondary Color/C0 ratio. C0 is flat by definition in this ratio;
it does not imply whole-plugin unity. No coefficient or target-law fit occurs.

Outputs in `analysis/` are `absolute-response.csv`, `transfer.csv`,
`peak-width.csv`, `stationarity.csv`, `common-level.csv`, `guards.csv`,
`period-waveform.csv`, `linearity-waveform.csv`, `low-unexcited.csv`,
`high-thd.csv`, and `ANALYSIS.json`. The JSON's `files` maps relative CSV names
to exact hashes and `source_freeze_sha256` identifies the source. Plotting uses
this schema; no plotting library is imported here.

Transfer columns include role, history, rate, Color, whole-input level, period,
channel, actual frequency, real/imaginary ratio, dB magnitude and circular phase.
Undefined ratios stay as explicit empty values and failed observations. Peak
frequency is a measured grid point. Half-peak-dB crossing brackets and bounded
octave widths use adjacent measured points without interpolation or fitting;
missing crossings are censored. No exact bandwidth/Q or private coefficient
claim follows.

LOW headroom is reported separately for complete/active/settled output (<.2 FS)
and complete input (at most 1/32 FS). All active at-most64-frame input/output
chunk peaks must exceed the inherited boundary; every quiet range is retained.
These are operational observations under the existing topology, not access to
private activity state. Whole-record dual-mono word equality is retained.

Per-driven-bin late-period stationarity limits are .01 dB and .1 circular degree;
separate whole-input full/half-instance transfer limits are .05 dB and .5 degree.
All failures remain in JSON/CSV. Exact waveform period equality and full versus
twice-half equality are diagnostics only, including complete prefix/tail
comparisons; they are not substituted for those declared spectral limits.

Non-driven multisine-bin power includes DC/Nyquist, finite-word noise, state
drift, leakage and nonlinear products. It is not labeled unique distortion or
THD. THD is reported only on the coherent single-tone HIGH windows, orders2–20,
for both actual quantized input and output. Those rows describe level/Color
interaction; they do not uniquely isolate limiter-knee causality. All spectra
are secondary to complete raw primary comparisons and none establishes sonic
identity. Failures leave a receipt and existing outputs; no automatic retune,
alternate fit or waveform correction is implemented.
