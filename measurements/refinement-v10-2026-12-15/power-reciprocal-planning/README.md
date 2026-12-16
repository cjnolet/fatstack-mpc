# Reusable Gain-center Color/history operand pool

This is a metadata/source audit, not a reciprocal-power candidate. Root reports
the new startup reciprocal-law bounds rejected that hypothesis; no source,
build, prediction, new reference, or fitted correction is produced here.

`ROWS.json` inventories522 complete existing stereo conditions under current H2
normalized plans. Every initial Gain request and every Gain event is exactly
float32 `.5`, corresponding to0dB for both the old and current Gain ranges:

| Cohort | Rows |
| --- | ---: |
| v6 Color histories |252|
| v6 broad fresh zero-Gain controls |54|
| v7 first Color wake |70|
| v7 settled Color controls |32|
| v7 broad reference zero-Gain controls |12|
| v8 dense LF |42|
| v8 low-Color silent first |8|
| v8 high-Color silent first / immediate |16 /12|
| v8 actual unseen scalar / unity studies, center-Gain only |12 /12|

These are conditions, not522 independent waveforms. Exact rates, block sizes,
frame counts, input/reference hashes, original plans/manifests, complete
normalized events and expanded float32 event words are retained. All startup,
silence, no-op events, gaps and tails remain part of each eventual raw score.
The current goal predicts each reference history; own-static differences are
diagnostics, not automatic accuracy rejection.

`EXCLUDED.json` retains excluded noncenter-Gain timelines and their reasons.
The40 quarter/eighth-Gain isolated closed-loop recordings are ineligible for
this pool, as are noncenter broad and actual-unseen timelines. Legacy616 is
outside the requested v6/v7/v8 scope. The existing nine temporal-null rows are
already held separately by root and are not duplicated here.

`SOURCE-FREEZE.json` pins active raw209/H2 source, helper, Gain inverse and
desktop-mirroring native bridge. Raw209 source equals unity-aware raw208 after
reverting only version and Gain range. At the exact center, both ranges decode
to0 and the old/current inverses return `.5`. This source argument does not
replace a current-H0 audio byte check. All current-H2 golden fields are null:
unity-aware raw208 outputs are **conditional** candidates that may be certified
only after current-H0 complete byte equality; pre-unity scalar208 outputs are
diagnostic provenance. Old207 outputs are never treated as current goldens.

`PRIOR-AUDIT.json` records the bounded prior-source search. No exact reciprocal
compressor `fastpow(float(T/E),+.9)` implementation was found in tools,
plugins/desktop, and retained v4–v9 research sources. Existing compressor models
use negative-exponent E/T. Earlier Color reciprocal-normalization choices are
unrelated. Literal searches cannot prove absence of every equivalent expression.

`prepare_metadata.py` reads existing text, WAV headers and hashes only. It has
no compiler, host, plugin-library-loading, audio synthesis, or rendering path.
Its completed results are locked by `FROZEN-METADATA.json`; do not rerun into
this non-overwriting directory. Future studies should select rows by immutable
IDs, preserve their exact normalized timelines, independently freeze the source
candidate/gate before predictions, and record every raw per-case regression.
