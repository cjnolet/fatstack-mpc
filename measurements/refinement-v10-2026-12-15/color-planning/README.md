# Color follow-up and detector-boundary review

No new general Color calculation/update graph is supported strongly enough to
build from this review. The highest-value immediate bounded source experiment
is root's **isolated float detector-input boundary on raw209**, while preserving
the existing Color graph. The larger Color problem still needs one jointly
specified generator/runtime graph; repeating an endpoint, arithmetic grid, or
clock guess would spend existing evidence without establishing a cause.

This is planning and a read-only prior-work audit. No candidate source, build,
native prediction, new reference recording, Git state, frozen package, or device
was changed. Current objective is to predict each measured reference history;
old own-static equality gates remain historical diagnostics.

## What the Color evidence actually narrows

| Evidence | Consequence for the next mechanism |
| --- | --- |
| v8 high-Color silent-first: 15/16 complete actual raw208/reference recordings pass 1e-6 FS; C.5/full/96k peaks at 1.2591481e-6. | A new global target retune risks already close high-Color held behavior. Preserve complete prefixes and wake samples, rather than replacing the held endpoint. |
| Same study: cold positive-Color predictions are native-only, with worst raw maximum 0.0001726346 FS; cold/silent retained differences remain. | First-wake/control-history behavior is material, but these data do not uniquely choose a coefficient clock, intended target, or feedback-state precision. |
| v8 .11 silent-first: live C0 suffixes are exactly equal across timing intervention; .11 held differences reach .00034283 FS at48k and .00135678 at96k. | A common C0 wake or scalar correction cannot explain the Color-conditioned contrast. Joint startup/runtime behavior is needed. |
| v6 C1 float DFI/FMA endpoint reproduces98,304 fresh excited samples, but differs after delayed wake/one/four loops. | The supported vector constrains a general state-transition graph; it cannot become a target/endpoint table. |
| v8 low-Color residuals concentrate below200Hz and persist after startup. | A float detector boundary may improve active-compression precision; it cannot explain every quiet linear Color error. |

The exhausted ledger includes v3 normalization/amplitude/update grids; old float
target/current-delta32 and previous-target-delta32 ramps; zero-target shortcut
removal; float-state-only and float-target+float-state trials; three adjacent
bandwidth candidates; first-wake snap removal; first-active clock reset; and
per-host-call clock reset. Their independent raw regressions still count under
the current history objective. Historical own-static failures alone are not a
new rejection reason. The exact zero-gain target/audio-freeze combination was
not built, but its unchanged first-event prediction is already in tension with
existing continuous C0→.04 audio and it cannot fix positive-only paths.

`color-late-clocks` was not found in the active/staging tree; root confirmed no
known directory beyond that earlier suggested name. No further search is needed.

## Prior coverage of root's detector proposal

Raw209 computes the linked peak from the double Gain-result buffer, then
multiplies by `linear`. Its adopted compressor audio branch separately calls
`measuredAudioFloat(a[ch][n])` before applying float reduction/makeup. Root's
proposed experiment makes the detector see that same float input at identified
rates, while retaining double level/envelope arithmetic and every constant.
The rounding must precede `abs/max` and precede multiplication by `linear`.
Casting the normalized level instead is a different operation.

The v8 `stage-rounding/H1.patch` **already includes** float rounding of Gain's
output before its idle-end check, buffer copy, compressor idle-begin check, and
detector calculation. It also rounds Color and every other module handoff and
uses the older207 compressor audio graph. Its weak broad selection passed with
tiny mean improvements and unchanged105/831 full raw passes; it was not promoted.
It is evidence that this boundary was part of a larger trial, not an isolated
positive result for the prospective raw209 source.

The subsequently adopted `scalar-audio-graph/H1.patch` changes compressor and
limiter audio rounding only and explicitly leaves detector/envelope unchanged.
No exact isolated current209 detector-input-only trial was found in the audited
v8 sources. A narrow prospective candidate is therefore distinct, although the
broader buffer-rounding idea is not new. It should not also round Color output,
change idle gates, round the envelope, change detector normalization, or retune
attack/release in the same candidate.

Use the existing saturating `measuredAudioFloat` for finite out-of-range values,
under exactly the current `identifiedHpPair` gate. A plain overflowing cast is
not equivalent at extreme finite inputs. The fallback expression should remain
literal baseline source.

## Preservation and selection controls

- Require exact current-H0 native/golden reproduction with public Gain mapping
  recorded explicitly. Old normalized Gain plans are not automatically valid
  raw209 plans; use the confirmed public-bin/inverse mapping and preserve it.
- Require byte equality to H0 for zero input, all measured-rate C0/Gain0 controls
  including the44.1k startup transient, and all fallback-rate controls. HP
  outputs at measured rates are already floats; exact-unity Gain leaves them
  float-valued, so this candidate has no input rounding to change there.
- Keep quiet positive-Color/no-compression cases, including cold/silent-first
  full/half controls. Audio can remain exact while the hidden envelope changes;
  quiet→hot, hot→quiet→hot, stereo key swaps, and release tails are necessary
  complements. Do not infer state preservation from quiet output equality.
- Score active-compression C0/nonunity-Gain and positive-Color/Gain/Fatness cases
  separately at44.1/48/96k. Include event splits, idle/reentry, the existing
  large combined-event misses, and every strict case regression. Retain all
  original startup, silence, event, and tail samples in full raw RMS/max scores.
- Keep the444-history operand catalogue and943-reference broad catalogue as
  existing selection data, with groups separate. Add v8 low/high silent-first
  cases; do not present repeated waveforms/levels as independent trials.

For genuine unseen validation, root should freeze one final source/build and
one fresh input/event matrix **before** any native or actual output. Publish
native predictions, verify the actual current FATSTACK build against them,
then render the public reference. Use a new seed and nonreused Color/Gain values,
quiet→compression transitions, both stereo-key directions, and both cold and
delayed-first-audio histories. Keep a separate untouched validation matrix; do
not use reserved .067 unless root deliberately unseals that declared control.
No gain/alignment/latency fit, trimming, normalization, or output correction is
permitted in primary scores. A tiny aggregate win without improved meaningful
residuals is precision evidence, not a full sonic-match claim.

## Color-specific follow-up after this candidate

The useful question is still whether **one** global coefficient generator and
runtime program can explain canonical silent-first, immediate first-wake,
prior-active gaps, and closed loops together. Reuse
`coefficient-history-feasibility/TEST-PROPOSAL.md` and its444 exact-history
operands, augmented by high-Color silent-first. Name the complete arithmetic
and state-transition graph before execution: target operation order/functions,
control stagnation policy, coefficient storage, first-wake action,32-frame
application order, and which states advance while sleeping. Bound any sole
global constant jointly rather than rendering a grid. No present observation
selects one new graph from those choices; the honest stop point is that
identification limit, not another fitted endpoint.

## Usable read-only harness

`review.py audit` inventories hashes, verifies literal prior source containment,
and writes `AUDIT.json`; it neither loads plugin libraries nor invokes a host or
compiler. `review.py score BINDINGS.json RESULT.json` scores only supplied
immutable complete float32 WAV/raw arrays, with no render path. Bindings name
baseline/candidate/reference paths and hashes, rate, frame count, group, and
optional exact-preservation requirement. All rows and group/rate regressions
are retained. This is a metric utility, not a frozen candidate acceptance plan;
root must freeze bindings/source/build and define the gate before using it.

The reused full-plugin runners are `stage-rounding/run.py` and
`high-color-silent-first/driver.py`. Their H0 source hashes, old Gain plans, and
old policy assertions must not be silently reused as current209 authorization.
