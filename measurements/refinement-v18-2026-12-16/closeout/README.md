# Iteration 18 evidence closeout — source preparation only

The canonical checkout is `/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK`
with base `5557e36c7b81f717ee36af64e4f67c6d03305629`. Research staging is not a Git
checkout or an accepted runtime source. These helpers are scoped exclusively to
`measurements/refinement-v18-2026-12-16/`; new iteration19 work is outside that
prefix and must not be inventoried. All 57 protected runtime bytes/modes must
match the base. No helper, inventory, archive, runtime audit, transfer or Git
operation was executed during this preparation. Only these helper sources and
review metadata were written and statically parsed.

This is fresh finalization. Its manifest is `ARCHIVE-MANIFEST.json`; no previous
partial archive, retry or size-adapter manifest is a prerequisite. Existing
outputs are not silently overwritten. All study sources, failed trials, raw
scores, regressions, review records, superseded drafts, source/dependency/SDK
metadata and licenses stay eligible independently of any scientific outcome.

## Storage policy

All original files remain local and unchanged. Source, executable text,
configuration, patches, licenses/notices and SVGs remain directly usable at their
original paths. Other valid UTF-8 text above 2 MiB, including ordinary CSV, may be
stored additively with deterministic gzip: empty filename, mtime 0, level 9,
OS byte 255. Manifest aliases retain absolute, repository-relative and
iteration-relative paths, original/archive byte counts, hashes and modes. Each
new encoding must compare every decompressed byte to the original and match a
second same-environment encoding. The restore helper rejects mismatches,
overwrite and symlink parents.

Exactly ZERO precompressed scientific CSV files are expected in iteration18.
An unexpected original `.csv.gz` stops selection explicitly; it is never silently
classified as a local binary. Ordinary CSV is source text, and generated large
CSV archives under `closeout/archives/` are handled by the separate verified text
storage policy. No scientific CSV producer/result schema or pass gate is needed.

Audio, libraries, arrays, PDF, PNG and other binary/cache artifacts remain local.
Every excluded local file encountered by the bounded prefix walk retains exact
byte count and SHA256; symlinks retain their literal targets and are not followed.
Skipped cache directories remain explicitly named rather than recursively read.
This preserves local artifact bindings without copying binary payloads into Git.

## Root readiness

Root alone writes final `ROOT-READY.json` after every writer, including the
iteration18 overview, has finished. The incomplete example is not authorization.
Root must bind the exact full base hash, composition source-freeze SHA256
`38855b2c426b1ce769fec312bae2f5213ae9ff05ed9ef53326b241208b2f61d1`,
`v18_readme_sha256`, and all eleven semantic receipt keys below. Each key has an
exact repository-relative path in `receipt_bindings` and the same path plus final
SHA256 in `completed_studies`. All receipts must stay within the iteration18
prefix. Additional completed receipts are allowed; no scientific pass is required.

- `composition-sourcefreeze`
- `compile`
- `broad-results`
- `broad-data-review`
- `phase-proposal`
- `phase-stage-A`
- `phase-review`
- `waveform-selection`
- `waveform-charts`
- `waveform-review`
- `broad-report`

Placeholder proposed paths must be replaced with actual final receipt paths.
The failed composition remains failed. The phase work is only its source proposal
and completed Stage A metadata pins: Root certifies all `phase_execution` fields
false (`input_preparation_run`, `executor_preparation_run`, `configure_run`,
`build_run`, `host_or_plugin_run`, `audio_rendered`). Its owned-host output directory
must remain absent. No phase preparation, host build or audio receipt is invented
or required. Archival never executes or repairs the unrun branch. Sealed fresh
inputs and other study prefixes are not inventoried.

Optional Root-reviewed `live_documentation` paths carry exact hashes, reject
runtime paths and must pass whitespace checks without research exceptions.
Runtime files are compared to the full protected base set, never to staging.

## Complete formatting and staged-audit diagnostics

The vetted full-format and staged-audit gzip-pointer adapters are installed from
the start. `FORMAT-EXCEPTIONS.json` is a bounded typed pointer to the complete,
exact `archives/FORMAT-EXCEPTIONS.full.json.gz`. Both pointer and full archive
are selected. `common.read` validates compressed size/hash, canonical gzip header,
full CRC stream, original size/hash, UTF-8/JSON and original exact serialization
before returning every named diagnostic. No line or SVG is omitted or rewritten
to shrink the report. Compact controls remain bounded at 2 MiB before output opens.

The first staged audit likewise preserves complete default and CRLF-aware Git
whitespace diagnostics in a deterministic gzip report, with a bounded named
pointer and exact counts/hashes. All original audit checks remain. Root must
copy/hash-check and explicitly stage both pieces, then verify their index bytes.
The report is self-excluded from its own first audit; later audits use separate
names rather than overwriting it. No Git setting is changed.

Root owns later `runtime_audit.py`, `select_archive.py finalize/verify`, copy,
restore, staging, `audit_index.py`, commit and push. Transfer refuses an existing
target evidence tree and never stages or commits. None of these helpers loads DSP,
builds software, reruns science or controls a device. This source handoff authorizes
none of those operations and makes no current artifact-integrity/runtime claim.
