# Current209 Float Color experiment: full regression checks

This is source and metadata preparation for one continuous DSP hypothesis. It
has not built a library, decoded samples, run numerical checks or rendered audio.
The authoritative source is the raw209 file in the Git worktree, never the stale
staging-root copy. Production files, versions, UI and devices are untouched.

The sole candidate preserves the complete `processUnityAware` identity condition
and shortcut and changes only its fallback from `process(x)` to
`processMeasured(static_cast<float>(x))`. The current coefficient update law,
parameter mapping, gain, activation, idle behavior and all other code remain.
The canonical snapshot, candidate, exact diff, unchanged bridge, framework,
licenses, strict compiler command and source freeze are in the sibling
`current209-float-color/` directory. The canonical snapshot is not rebuilt.

The inventory is 930 complete recordings and 1,310,264,056 raw stereo words:

| Suite | Recordings | Raw stereo words |
| --- | ---: | ---: |
| Existing broad benchmark | 822 | 1,082,388,776 |
| V12 signed/full/half Color25 and C0 controls | 24 | 30,740,208 |
| V14 calibrated Color EQ study | 84 | 197,135,072 |

`RECORDS.json` preserves every original input, actual H2 golden, reference,
normalized parameter/event plan, sample rate, block size, prefix and full frame
count. The V14 output paths and original record metadata are retained. All
original manifests, plan files and expected WAV hashes are pinned through their
immutable source freezes and render receipts. Metadata preparation does not
remeasure WAV hashes. Every expected file is fully hashed from disk before the
runner decodes any sample. None of the reserved 32 off-grid settings or C.067
data is opened.

The baseline explicitly reuses these exact known proofs:

- V13: `09636dc2d76ecf5ecade2e5701d66ef480dfcfba4c6660a03471c95660322c22`
  covers all 846 broad and Color25 recordings with the unchanged accepted
  native209 and a byte-identical current209 control build.
- V14 actual H2 receipt:
  `02271be67366dea086582a116fef7f8f1fa01da4f909cfbc0de57a764663f75c`
  proves all 84 calibrated recordings exact against that same accepted native.

The runner verifies each row against its original JSON identity, every original
expected file hash and the full prior receipt/source/library chain. It then
freshly computes every baseline/reference complete raw metric, per-channel
metric, diagnostic window and golden raw-audio hash. This is reuse of known
exact evidence, with fresh baseline metrics; it is not a new native render or a
blind test. Any mismatch stops candidate output.

Every complete raw candidate recording is retained at its original sample
positions without alignment, latency compensation, fitted shift, padding,
trimming, normalization or fitted gain. Primary guards permit at most 1e-6 FS increase in
each record's peak and RMS and forbid losing any old 1e-6 peak pass. Arithmetic
mean complete-record RMS must not increase overall, in each suite, in any of the
38 inherited full cohorts or in any individual cohort-field group. All strict
regressions remain listed even when within a per-record allowance.

The declared target is the four V14 96 kHz immediate LOW recordings at Color
12.5% and 25%, both full and half input. Each of their four complete-record RMS
values and their mean must strictly improve. In addition, maximum absolute Color/C0 magnitude and circular
phase errors must each strictly improve across all 96 original coherent bins,
two settled periods and both channels: all 1,536 diagnostic rows are retained.
The FFT comparison does not fit gain, align, interpolate bins or unwrap phase.
These secondary diagnostics do not replace any primary complete-record guard.

All 1,860 inherited actual H2/reference file records are explicitly checked
against pinned manifests: `latency_compensation=false` and reported
`latency_samples=0`. Reported latency is not measured causal onset. The one-line
candidate adds no buffer or padding. Root owns a separate causal-onset/latency
investigation, and promotion remains blocked until those measurements are
reported and reviewed. No apparent lag is attributed to an intentional delay
before investigation, and graph peak location is not treated as causal latency.

V12's fixed stationary DFI-family rejection, V13's input-floor rejection and
V14's failed predecessor headroom/stationarity guards remain unchanged. Earlier
V6/V8 audio-float trials remain failed: their missing later unity shortcut makes
this experiment distinct, without invalidating those results. Success here
would still require fresh independent validation and the separate measured
causal-onset/latency study before a production change.

Execution interfaces:

1. `prepare.py prepare` creates source and metadata only; `prepare.py freeze`
   locks them before any build or numerical execution. Both use only Python's
   standard library. They do not authorize the following stages.
   `prepare.py amend_latency` is the single preserved pre-freeze metadata
   amendment adding the user's latency requirements and four individual target
   RMS guards; it preserves the earlier metadata draft and never reads samples.
2. `run.py baseline` requires Root GO and adopts the complete prior exact proofs,
   then recomputes all 930 raw baseline/reference scores. It loads no DSP library.
3. `run.py build` requires Root GO and compiles the one frozen candidate with the
   explicit CLT compiler, SDK, C++ wrapper headers, `-O3`, `-fno-fast-math`,
   `-ffp-contract=off` and `-fno-associative-math`. It records the compiler output
   and source/library hashes, then stops without loading a DSP library.
4. Root must review the baseline and compiled receipts, then pin them and
   `CANDIDATE-LOCK.json` in GO before `run.py candidate` can render once.
   This stage writes every full raw output, freezes all 930 outputs, then
   evaluates the fixed target response and complete gates.

`ROOT-GO.json` must bind `frozen_before_sha256` and list explicit allowed
`stages` (`check`, `baseline`, `build`, `candidate`). Candidate additionally
requires exact `compiled_lock_sha256`, `baseline_parity_sha256` and
`candidate_lock_sha256`. The numerical runner uses the SDK environment's Python
with `-B`; its NumPy/SciPy dependencies are absent from system Python. No Root GO
file is created by preparation.

Failures use exclusive files and remain in place. There is no automatic source,
amplitude, threshold, cohort or topology retry and no promotion, Git mutation,
deployment, app restart, release or publication in these scripts.
