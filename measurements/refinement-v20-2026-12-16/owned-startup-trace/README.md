# Owned canonical209 startup trace — source preparation only

This is one instrumentation graph under V20. V19's single physical candidate
failed and stays failed; no branch, state policy, target, precision or production
source is changed here. V19 sources remain untouched. No C++ compile, native
load, numerical prediction, PCM decode/render or new reference operation ran
while preparing this packet. Root supplies the final current checkout HEAD and
producer freeze only after the V19 check-in. The57 accepted runtime bytes/modes
must remain unchanged, regardless of the new evidence-only HEAD.

The trace observes the **owned accepted canonical209 implementation**, never a
private reference node. It can show where that implementation generates or
amplifies an onset. It cannot alone identify which reference operation differs,
prove proprietary state or justify a DSP correction. No reference DSO or host
is opened, introspected or invoked by these helpers.

## Fixed cases and sample positions

All eight unique original/held-control masks are prebound by metadata reference
to V19's exact native plans and matching-repeat accepted H0 cache WAVs. The
original four arms come from automation-localization; the other four masks come
from automation-factorial, excluding its duplicate original arm. No new input
or parameter plan is invented. The same639674-frame stereo input,44100Hz,
block128, zero warmup, normalized initial vectors, all11event cuts and full
parameter setter order are retained.

Trace rows cover exactly `[353024,357434)`:4410 samples, the first100ms of the
live suffix after the353024-frame prefix. All complete original audio samples,
including prefix, later events and tail, remain in the fidelity comparison.
There is no alignment, clipping, gain fit, normalization or output correction.
Each arm/repeat/mode runs in its own fresh worker process. Two repeats A/B give
16trace-ON records and16tracing-OFF controls. All buffers and receipts stay local.

## One insertion-only owned trace

Canonical209 source and original native bridge are copied exactly from the
accepted strict CLT chain. The instrumented core retains every original audio,
control and gate expression. Added statements only copy existing computed
variables to caller-preallocated Float64 columns. It allocates no trace memory,
formats no text and performs no trace-related audio math in process(). Integer
row/column indexing and exact scalar promotions are the only added calculations.
The original FMA/multiply/cast statements are not recomputed to generate taps.

The original `render_schedule` bridge remains an exact byte prefix. The new
`render_schedule_trace` entry is the same schedule body with validated trace
arguments and pointer attachment after the original reset. It changes no setter,
callback, chunk, input, prepare or audio-copy sequence. OFF mode uses the original
entry on the same instrumented library; ON uses the additional entry. Mandatory
full-record parity decides whether the added stores disturbed execution.

`TRACE-COLUMNS.json` fixes all76 Float64 columns and their order:

- Six original frame/callback/chunk coordinates.
- Raw stage input and after-HP1/HP2/Color/Gain/compressor+makeup/limiter/final-output
  stereo samples. Raw means the actual sanitized stage input; the frozen input
  is finite. Final output copies the already-written Float32 sample exactly.
- The original p[] applied gain/makeup/Output/threshold/knee fields, existing
  smoother states and existing target variables. Assignment to a sleeping stage
  does not mean that stage consumed the value in audio processing.
- Existing detector linear calibration/level, envelope immediately before and
  after its original FMA, ratio and reduction. No detector math is reevaluated.
- Original raw activation and six own-stage begin() awake flags. A flag applies
  to its entire actual chunk, including any leading quiet samples; end()-derived
  sleep is not substituted for that chunk's status.
- Original HP phase values immediately before/after their existing optional
  per-sample increments and the original assigned HP1/HP2/Color coefficient
  members. Coefficients are copied after assignment once from channel0; they
  are not reconstructed or treated as reference coefficients.

The HP phase captures occur in the existing coefficient preparation loop, not
after that loop has advanced the whole chunk. Downstream taps copy original
buffer values before the existing buffer-copy operation. All timing fields use
absolute sample coordinates. This explicitly retains whole-chunk wake behavior.

## Fidelity gates precede interpretation

Workers use file-backed preallocated NPY buffers: full Float32 audio and a
`(4412,76)` Float64 trace with one guard row on each side. Every trace cell starts
at the fixed quiet-NaN payload0x7ff8a0b1c2d3e4f5. ON passes only its interior4410
rows to native code. Both guard rows must remain word-identical, every required
ON cell must become finite, and OFF must leave every trace sentinel untouched.
Shape/dtype, activity0/1 fields and HP phase integer bounds are checked.

Each stored timestamp must equal the exact source-derived callback<=64 chunk
schedule. Raw/final taps must exactly copy the input and written output words
when promoted to Double. A/B ON trace words must agree, and corresponding ON/OFF
full audio words must agree. These are instrumentation controls, not fits or
predictions of a private filter.

Most importantly, **every complete ON output must match its accepted cached H0
Float32 words before any trace is interpreted**. This includes all16ON records,
signed zeros, original prefix and every later sample. All16OFF controls must also
match their caches. Any failed word, sentinel, finite or control condition blocks
export/interpretation. Metadata receipts only are examined while collecting
these gates; no stage-level trace values or peak summaries are printed then.

Only after all gates pass and Root separately approves export does
`export_trace.py` emit all4410 rows/all76columns for all16ON traces using exact
hexadecimal Double notation. A fixed owned-stage overview describes peak/RMS in
predeclared first20ms `[353024,353906)` and first100ms windows. Those are owned
levels, not reference stage errors, a model fit or a matching improvement.

## Retention and authorization

Input/artifact/Python-runtime maps are reused by reference. Only metadata files,
owned source/toolchain files and known plan bindings were read in preparation.
No input/cache PCM was opened or rehashed. The artifact-lock JSON may name the
reference for historical provenance; the trace harness does not follow those
reference binary paths. Future worker stages hash only their actual owned data
and dependencies before sample load.

Root's source GO binds the final preparation receipt, passing independent source
review and current canonical HEAD. Future `common.py freeze` writes source
bindings only. Separate compile-only GO selects the frozen strict command; no
build implies library-load authorization. All commands must use the inherited
SDK Python runtime, without `-O` and with `-B`.

A separate Root render GO binds the source freeze and exact compiled receipt.
The parent launches exactly the fixed fresh workers, preserving each command,
log, PID, buffer and result. No actual/reference plugin host is called. Exact
failed or partially written buffers are retained before status/finite checks;
audio WAVs are added only for finite returned audio, while the original NPY is
always retained. File-backed trace memory also preserves partial trace writes
if a worker is killed, subject to OS/filesystem durability; a crash before the
bridge returns cannot expose its private temporary output vectors.

A native exception, nonzero status, timeout or missing worker receipt stops the
collection with all produced files and a failure receipt, without automatic
retry. Ordinary fidelity failures retain all results but block export. Nothing
is sanitized, overwritten, discarded or used to retune instrumentation or DSP.
Root alone owns freeze, build, run and any later analysis. Current source
preparation makes no fidelity pass, runtime audit or sonic improvement claim.
