# Iteration17 evidence storage preparation

These source-only adaptations reuse the completed iteration16 helpers and the
previously tested full-audit receipt storage adapter. The authoritative checkout
is `/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK`, with base commit
`5186f37aeee009e80b7b70077dd3f98fd4d6f950`. Research staging is not a Git checkout
or an accepted runtime source. Operations are scoped to the iteration17 evidence
prefix. All57 protected runtime files must keep exact base bytes and modes.

Preparation executed no helper, source inventory, data validation, archival,
transfer, runtime audit, Git action, experiment or test. Only source files in
this new closeout directory were written and statically parsed. Root must review
the adaptation before authorizing finalization. This directory contains no
`ROOT-READY.json`; the example is an incomplete source template.

All source, protocols, licenses, proposals, unexecuted branches, drafts, failures,
reviews, raw scores and diagnostics remain eligible. Audio, libraries, arrays,
images and caches stay local. No selection depends on a scientific pass, model
agreement or optional negative-control outcome.

## Exact text storage

Selected UTF-8 text larger than2MiB uses additive deterministic gzip storage:
empty filename, mtime0, level9, OS byte255. This includes large logs and TSV or
Markdown reports as well as JSON/JSONL/CSV. Executable text, source/configuration
and patch files, and licenses/notices remain directly usable at their original
paths even if unusually large. Every original remains local, unchanged.
Absolute, repository-relative and iteration-relative aliases, byte counts,
digests and modes remain in the manifest. Every newly encoded archive is checked
against every original byte and a second same-environment encoding.

`restore_archives.py` restores exact original text under a chosen root, rejecting
mismatches and symlink parents. Manifest text aliases use the explicit
`original_large_text_storage_aliases` key. Small controls remain bounded at2MiB;
an unexpectedly large control stops before its output is opened.

Exactly eighteen existing cell tables are preserved as original gzip files:

```
color-transient-feedthrough/preflight/{native-h0,h0-arm64,reference}/b{064,127,128}-{repeat-a,repeat-b}-zero-right-cells.csv.gz
```

Their gzip bytes, timestamps, original filenames and metadata are retained, with
no deterministic re-encoding claim. The streaming validator checks CRC, complete
UTF-8/no NUL, the frozen eight-column header, contiguous frame order24000 through
276899, lowercase eight-digit public words, the fixed required-domain flag,
model-name/cell-tuple syntax, and binary result flags. Empty model sets, empty
cell dictionaries and every failed result flag are valid archival contents.
It does not require compatible cells, surviving models, numerical bounds or a
scientific pass. Exact decompressed SHA/bytes and all252900 data rows are kept.

Each table is bound to the role's preflight `RESULTS.json` by its activity job,
original gzip SHA, full producer chunk coverage and required-pair count36901.
Those producer details are bound again to `NATIVE-h0.json`,
`RENDER-h0-arm64.json` or `RENDER-reference.json` by details SHA, table SHA and
the frozen source hash
`a22a3456126f4b0ab81eb4bc9fe912b2e70e55967116fcee367a75ddefe99865`.
Only the native receipt has a top-level `role` field. Actual/reference role
identity is checked through the exact source-defined receipt path, all twelve
hashed host manifests and their frozen plugin identity, and the preflight
producer's explicit role. The validator does not require an absent schema key.
This is storage/provenance validation, not a new science gate or output analysis.
Full streaming checks can take minutes and should use nonblocking tool waits.

## Root completion bindings

Only after every writer is finished, Root writes and hashes `ROOT-READY.json`:

- `base_commit`: the full base hash above.
- `all_studies_finished` and `all_writers_finished`: true.
- `source_freeze_sha256`: the exact frozen study hash above.
- `v17_readme_sha256`: SHA256 of the final Root-owned iteration17 overview.
- `receipt_bindings`: exact repository-relative paths for the six semantic keys
  below; the proposed names are not completion claims or enforced filenames.
- `completed_studies`: each required key with the same bound
  `repo_relative_receipt` and its exact final `sha256`. Additional finished
  receipts are welcome, including the separate native and actual audits.
- Optional `live_documentation`: Root-reviewed documentation paths mapped to
  exact SHA256; runtime paths are rejected.

All bound receipts must be within `measurements/refinement-v17-2026-12-16/`.

| Required semantic key | Proposed iteration-relative receipt |
| --- | --- |
| native-h0 | color-transient-feedthrough/NATIVE-h0.json |
| actual-h0 | color-transient-feedthrough/RENDER-h0-arm64.json |
| reference | color-transient-feedthrough/RENDER-reference.json |
| analysis | color-transient-feedthrough/analysis/ANALYSIS-COMPLETE.json |
| independent-audit | color-transient-feedthrough-review/DATA-AUDIT-RESULTS.json |
| interpretation | color-transient-interpretation-review/FINAL-RECEIPT.json |

Root may bind the final audit to `DATA-AUDIT-REFERENCE.json` or another exact
completed receipt and add `DATA-AUDIT-NATIVE.json` / `DATA-AUDIT-ACTUAL.json`
separately. Reference causal failure must remain failure in its scientific
receipt but does not block evidence preservation once Root authorizes final
descriptive analysis and all writers finish. No readiness or selection code
requires an optional H1 receipt, optional authorization key, or optional run.
An unrun archived H1 branch and any pre-existing optional-key mismatch remain
documented limitations; archival neither executes nor repairs them. Existing
sealed fresh holdouts remain untouched and are not inventoried here.

Root owns running `runtime_audit.py`, `select_archive.py finalize/verify`,
`transfer.py`, staging, `audit_index.py`, commit and push. Copy refuses an
existing target evidence tree; transfer never stages or commits Git. The
helpers do not load DSP/plugins, build packages, or perform device operations.

## Complete staged-audit diagnostics

The first staged audit already uses the tested full-audit storage design.
`audit_index.py` saves its complete exact JSON report as deterministic gzip
under `closeout/archives/`, then writes a bounded named pointer with exact
byte counts, digests and summaries. Both default and CRLF-aware whitespace
diagnostics stay in that full archive. The compact size is checked before
opening either output; no diagnostic is dropped and no Git setting is changed.

Root must copy/hash-check and explicitly stage both the compact receipt and
its full archive, then reverify their staged bytes. They are self-excluded from
their own first index audit. A separately named later audit preserves the first
receipt. The source adaptation does not finalize or execute any audit.

## Formatting-report storage-size adapter

Root's first finalization stopped before opening `FORMAT-EXCEPTIONS.json`:
its exact JSON serialization was 2,575,886 bytes, above the unchanged 2 MiB
control guard. The named SVG whitespace diagnostics caused the larger report.
No SVG, source, failure or diagnostic line is omitted or rewritten to reduce it.
Root preserves the original tool failure separately. The eleven known current
helper/source/readiness files were copied byte-for-byte into
`before-size-adapter/` before this source-only correction.

`create_formatting_report` now stores the complete exact report as deterministic
gzip at `archives/FORMAT-EXCEPTIONS.full.json.gz` and puts a bounded typed pointer
at `FORMAT-EXCEPTIONS.json`. Both pointer size and gzip roundtrip/header are
checked before opening an output. Existing identical pointer/archive bytes may
be verified and reused; differing existing bytes stop without overwrite.

`common.read(FORMAT-EXCEPTIONS.json)` transparently verifies compressed size/SHA,
canonical gzip header, full-stream CRC, uncompressed size/SHA, UTF-8/JSON and
exact original JSON serialization before returning every original named file
and line number. The staged auditor therefore keeps the same checks unchanged;
no caller receives a truncated diagnostic list. `select_archive.verify` explicitly
loads this full report. The pointer and its full archive are both selected.
Use `common.read` or inspect/decompress the hash-bound full archive when reading
this one typed report; plain `json.load` on the pointer does not expand it.

The failed attempt's `ARCHIVE-MANIFEST.json` stays exact at its original path.
Root's amended readiness must pin its repository-relative path, byte count and
SHA under `preserved_partial_archive_manifest`. The retry verifies its existing
archive entries before proceeding, and the original manifest itself is selected.
The final storage manifest uses the distinct
`ARCHIVE-MANIFEST-size-adapter.json` name; transfer verification and restore use
that name. Existing large-text gzip files remain unchanged and are reused only
after the existing full-byte roundtrip and second-encoding checks.

The threshold, scientific/formatting checks, raw data, all named diagnostic
lines and original SVGs are unchanged. This source correction performs no
inventory, compression, finalization, archive read/rewrite, transfer, Git,
runtime, experiment or device action. Root must review the source adapter and
issue amended readiness before executing it.
