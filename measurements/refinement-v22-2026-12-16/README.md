# V22: Color measurements and rejected smoothing models

No Color DSP correction is accepted. Canonical raw source remains H2,
`677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6`.
The generated MPC core, approved interface, 17 parameter IDs/order, defaults,
state and presets are unchanged. No version, installation, restart or release
accompanies this research checkpoint. Sonic identity is not established.

## Five necessary screens, five rejected graphs

The priority is the held 96 kHz, immediate-start, Color 25% error. The largest
complete error in this class is Fatness 100/Gain-normalized1: peak
0.11674286425113678 FS and RMS 0.014240506440888165 FS. It persists in the
post100ms window; this is not solely an automation failure.

Each candidate has the same six known selection records: Color 25% and 100% at
Fatness 0/50/100, 96 kHz, block 128, Gain-normalized1. Before candidate build or
audio, a fresh H2 build must reproduce every cached stereo Float32 word and
every original score. All five baselines pass that control. Each Color 25% peak
and RMS must improve by at least 1%; none of the six complete peak/RMS scores
or previous exact/numeric passes may regress. No failed gate is relaxed.

The table shows the same complete Fatness 100/Color 25%/Gain-normalized1 record:

| Source graph | Peak error FS | RMS error FS | Fixed screen |
| --- | ---: | ---: | --- |
| Accepted H2 baseline | 0.116742864 | 0.0142405064 | Baseline |
| Color control smoothing without stagnation snap, c76079b5 | 0.116778195 | 0.014245118 | Reject |
| Normalized-five current state with identity start, dfd0df0b | 0.198072776 | 0.0234617084 | Reject |
| Raw-six current state, Float normalization, a39313a5 | 0.0407192707 | 0.00126548007 | Reject |
| Raw-six current state, Double normalization, 94eb111a | 0.0407553911 | 0.00119451890 | Reject |
| Raw-six identity start, 4fd0be9b | 0.298247673 | 0.0358267088 | Reject |

The raw-six models retain `b0,b1,b2,a0,a1,a2` as Float current coordinates,
calculate Double targets/current-origin deltas every 32 frames, and normalize
after interpolation. The two normalization variants differ only in the five
final quotient casts. All other controls, audio kernels, clocks, stage gates
and unknown-rate fallback remain inherited. The separately declared identity
successor removes only the identified-rate first-activation snapshot; its reset
identity can evolve during preceding silence. Its large regressions remain
rejected, as do the older V16 raw-six previous-target and normalized-five trials.

The Double-normalization graph reduces Color 25% complete RMS by 94.769%, 93.525%
and 91.612% at Fatness 0/50/100, and improves all six peak errors. However, all
three Color 100% complete RMS scores regress. Those regressions also occur in
the fixed post100ms windows. Error reduction in three known recordings is not
a sonic-similarity percentage, a general match or permission to ship this graph.

## The wider spectrum diagnostic rejects generalization

A separately declared diagnostic evaluates the unchanged, already rejected
94eb graph on **all 84** existing V14 EQ cases. All 84 freshly rendered H2
recordings first reproduce their current accepted cache words and full scores
exactly. There is no new graph, reference capture, favorable subset or waiver
of the failed six-record screen.

| Complete 84-record result | H2 | Rejected94eb |
| --- | ---: | ---: |
| Mean of complete per-record RMS errors, FS | 0.00000290532790 | 0.00000384780110 |
| Worst complete peak error, FS | 0.00160321593 | 0.00324070454 |
| Largest absolute spectral magnitude error, dB | 0.257982399 | 0.683675200 |
| Largest absolute circular phase error, degrees | 1.51612025 | 4.50243365 |

There are 42 strict complete-peak regressions and 43 strict complete-RMS
regressions, versus 19 peak improvements and 23 RMS improvements. All 18 Color0
outputs stay word-identical to H2. No previous numeric pass is lost; that does
not override the regressions. The selected Color 25% improvement does not
generalize across Color values, sample rates and histories.

The 72 LOW cases retain all 96 original 20 Hz–20 kHz driven bins, both periods,
both channels, absolute Y/X and matched Color/C0 responses. The 12 HIGH cases
retain their original 1 kHz tone windows and harmonic 2–20 diagnostics; they are
not treated as 96-bin linear measurements. Every undefined point and failed
test is retained. The three roles together have zero failed observational
guards, zero failed full/half-level transfer tests, and 592 failed stationarity
bin tests. These include baseline/reference failures and are not discarded.
All ten original V14 tables and both reference-error tables remain available.

## Public history dependence, with its isolation limit retained

At 96 kHz/Fatness 100/Gain-normalized1, compare initial Color 25% with Color 100%→25
at frame 96000. Both send the same Color 25% setter at that frame, receive the
same nine-second conditioning input and then the complete original input.
Reference repeats are word-exact. The later original suffix differs by
0.0627030730 FS peak and 0.00824527627 FS RMS between the two reference paths.

The initial exact-isolation study **failed**: native suffixes differ in two
RIGHT words at frames 928910 and 935975, peak 2.3283064365386963e-10 FS. Its
last two conditioning seconds and first100ms suffix match exactly. The failed
gate remains failed. A new observational protocol adopts these unchanged
buffers and reports the reference difference beside that residual; it does
not infer isolated controls, private coefficients, topology or state ownership.

A second experiment changes only the external nine-second prefix to literal
positive zero, retaining durations, matched setters, suffix and callback cuts.
The original/active cache controls pass first in both roles. After silent
prefixes the two reference paths are **word-exact throughout the suffix**;
native paths are also word-exact. Thus this contrast depends on active external
prehistory in this protocol. Internal forcing, filters, envelopes, lifecycle
and controls remain possible mechanisms. The silent-prefix native/reference
accuracy error still reaches 0.00385579467 FS; silence is not an accuracy fix.
Different-length full recordings are not compared as an improvement.

## Timing and latency remain separate

The compact phase study swaps the genuine Color 25%→100 setter and an empty
event at frames 240000/240013, preserving both callback cuts and the same Gain
no-op. At 96 kHz/block 127, 21 fixed pulse ages plus matched zero, two Gain bins and
two repeats produce 176 complete recordings per role. All 176 actual FATSTACK
files match native word for word before reference acquisition. Every role's
repeat, prefix, RIGHT, scalar/retention, headroom and onset controls pass.

In both products the phase 0 public first-sample proxy changes at age 1. For
phase 13 it is unchanged at sampled ages 1, 18, 19 and changed at 20. These sparse
observations support the existing placement of the tested response updates;
they do not observe missing ages or identify a unique private clock. Proxy
values still differ between products. No coefficient or endpoint is fitted.

All actual/reference manifests report zero plugin latency with compensation
off. Every excited-file combined and LEFT signal-significant onset is at its
known pulse position under the fixed 1e-12 FS threshold. Parameter response,
transport latency, filter phase and error-peak position remain distinct. No
waveform shift or delay correction is introduced. This is not physical MPC I/O
latency measurement; the existing wrapper's declared 32-frame delay is unchanged.

## Evidence and preservation

- [Initial two-screen and public-response independent audit](color-v22-data-audit/REPORT.md)
- [Raw-six screen independent audits](color-v22-raw-six-data-audit/REPORT.md)
- [Identity-start independent data audit](color-v22-raw-six-data-audit/REPORT-v3.md)
- [Timing observations](color-event-epoch-observation/ROOT-REPORT.md)
- [All 84 raw and spectral diagnostic summary](color-raw-six-spectrum-diagnostic/ROOT-COMPLETE.json)
- [Independent 84-case PCM and LOW-spectrum audit](additive84diag-review/REVIEW.json)
- [Raw-six identity source and failed execution](color-raw-six-identity-start/README.md)

Independent implementations reproduce all five screens' complete/channel/window
scores and gates, the sixteen public-response/prefix primary comparisons, and
all 84 wider raw comparisons. The wider audit also recomputes all 276,480 LOW
absolute, Color/C0 and reference-error spectral rows exactly. HIGH harmonic
tables are retained but were not independently recalculated. The timing study
has its own full controls and actual/native word parity; no independent private
state or coefficient identification is claimed.

Every primary score retains complete original stereo frames, levels, prefixes,
startup, events and tails. There is no alignment, fitted gain, normalization
of recordings, floor/trace correction, endpoint/history table, proprietary
source inspection or disassembly. Sealed/off-grid/C.067 datasets remain unused.

Source-only drafts, review corrections, original failures and failed/interrupted
auditor attempts stay preserved alongside their explicit successors. Audits
of known data are not labeled blind validation. Passing source/runtime checks
does not turn a failed scientific screen into a pass. No rejected candidate
receives an actual VST3/MPC build, stability/promotion claim or deployment.

The archive manifest records exact logical/physical hashes and lossless text
aliases. Audio, returned arrays, plugin libraries and build artifacts stay local
with their full file hashes. The frozen executors bind the historical d5460f88
checkpoint and original absolute paths; a later rerun needs that checkout or
a separately reviewed source/HEAD rebinding, not a silent guard change.
