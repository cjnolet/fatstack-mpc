# One current-corrector whole-model comparison — source only

This prepares a prospective test of one fixed old-V12 coefficient corrector in
the otherwise unchanged current209 model. CPP preparation/build belongs to
`../current-corrector-runtime`; this harness never compiles. No new model,
library, audio, score or reference output has been produced here.

The core dataset is exactly V15's930 records and1,310,264,056 stereo words.
RECORDS/EXPECTED-INPUTS/COHORTS are unchanged byte copies. The exact V15
BASELINE-PARITY receipt `a7bfb376…`, canonical raw209/native4af1 source identity,
original parameters/events and manifest resolver supply known adopted baseline
metrics. There is no redundant full930 baseline rerender, audio decoding or
metric recalculation; the unchanged secondary response helper later reads its
needed baseline/C0 target WAVs. Every relevant original file hash must verify before candidate
output. Existing data and proofs are explicitly known evidence.

The fixed prospective gates in [PROTOCOL.json](PROTOCOL.json) require no old
peak-pass loss, every record's peak/RMS increase≤1e-6FS, strictly lower overall
mean RMS, each suite/full-cohort/individual-field mean≤baseline+1e-9FS, strict
RMS improvement on every one of the four96k immediate-low Color.125/.25
full/half targets, and strict reduction in both maximum gain and phase error
over all1536 original response rows. The1e-9FS allowance is absolute and
prospective; every strict regression remains recorded and inherited strict
`nonincrease` fields remain literal.

Pure V15 native API/metric/window/response/aggregate function bodies are copied
exactly and hash-receipted. The all1536-bin response remains secondary to the
complete raw comparisons. All original samples, startup, automation, silence,
tail and zero signs remain at original levels/positions. No alignment, gain
fit, normalization, trimming, floor trace or waveform correction is applied.

Passing these core gates means known-data partial acceptance. Before any
promotion, the same artifact also needs the separate unchanged V16 local8
companion with no old pass loss and≤1e-6FS peak/RMS increases; this is known data.
Separately fresh actual-artifact, heldout-reference and measured latency
validation remain mandatory. Neither a graph peak nor old reported latency0
is a newly measured transport delay. No installation, restart, publication or
production/Git/UI/device mutation is included.

All old V15 gates/results and earlier exact-scalar failures remain unchanged.
No failure permits a different program, data selection or threshold. Metadata
preparation uses `prepare.py prepare`; final freeze requires reviewed protocol
and the separately frozen runtime source. Future `run.py` stages require Root
GO: `verify`, `adopt-baseline`, then `candidate`. The latter requires one
source/library/build/candidate-lock provenance chain; every output is frozen
before target response scores.
