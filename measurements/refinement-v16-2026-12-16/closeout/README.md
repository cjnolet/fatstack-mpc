# Iteration16 evidence storage

These source-only adaptations reuse the audited iteration15 helpers and its
tested full-audit receipt storage adapter. The authoritative checkout is
`/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK`, with base commit
`b2138cb7b82fa6d339c9c4dabdfe927cffc7c76b`. Research staging is not a Git checkout
or an accepted runtime source. Every operation stays within this iteration's
evidence prefix; all57 protected runtime files must retain exact base bytes and
modes before/after Root's later transfer.

Source files, protocols, licenses, old rejected studies, unexecuted proposals,
drafts, reviews, all raw scores and diagnostics remain selected. Audio,
libraries, arrays, images and caches remain local. Nothing filters, refits,
normalizes or semantically rewrites scientific records.

JSON/JSONL/CSV over2MiB use additive deterministic gzip archives: empty filename,
mtime0, level9, OS byte255. The original remains local. Its absolute path,
repository-relative path, iteration-relative alias, byte count, digest and mode
are retained. Exact roundtrip and second-encoding checks precede acceptance.
`restore_archives.py` restores those exact named text bytes under a chosen root,
rejecting mismatches and symlink parents.

Exactly twelve completed precompressed cell tables are allowed separately:

```
color-time-history/analysis/{native-h2,h2-arm64,reference}-{repeat-a,repeat-b}-{closure,translation}.csv.gz
```

Their original gzip bytes, timestamps and filenames stay unchanged. Stream
validation checks gzip CRC, complete UTF-8/no NUL, exact15-field header, sequential
frame/channel pairs, hexadecimal word fields, integer tick fields and binary
flag fields. Decompressed SHA/bytes/header/row counts are retained and tied to
the completed producer's exact gzip SHA and sample count. All result flags and
all failed/resolved rows are preserved; validation does not select a scientific
outcome. Other preexisting compressed/binary artifacts stay local.

## Root readiness

Root writes `ROOT-READY.json` only after all writers finish. It must contain:

- `base_commit`: the full base hash above.
- `all_studies_finished`: true.
- `v16_readme_sha256`: SHA256 of the iteration's Root-owned `README.md`.
- `completed_studies`: the following exact keys, each with
  `repo_relative_receipt` and `sha256`.
- Optional `live_documentation`: exact Root-reviewed repository-relative
  documentation paths mapped to SHA256; runtime paths are rejected.

All receipt paths below are preceded by `measurements/refinement-v16-2026-12-16/`:

| Key | Required receipt |
| --- | --- |
| color-time-history | color-time-history/FINAL-RECEIPT.json |
| timehistory-review | color-time-history-review/DATA-AUDIT-RECEIPT.json |
| mechanism-review | color-mechanism-review/FINAL-RECEIPT-CORRECTED.json |
| raw6 | color-raw-six/RESULTS-RECEIPT.json |
| currentcorrector-safety | current-corrector-safety/FINAL-RECEIPT.json |
| currentcorrector-broad | current-corrector-broad-checks/REPORT-RECEIPT.json |
| fresh-validation | fresh-validation/INPUTS-PLANS-LOCK.json |

The sealed unused fresh-input lock must retain SHA256
`4d6302bc42caa9a78fb76c0ad5e12ca1bec055db28ac193c7e9ae407cd71b9d1`, and its render
directory must remain absent. Readiness cannot bind a receipt outside the exact
iteration prefix. Root may include additional finished receipts.

Root owns executing `runtime_audit.py`, `select_archive.py finalize/verify`,
`transfer.py`, staging, `audit_index.py`, commit and push. This source handoff
does not execute any of those actions. Large read-only verification steps need
adequate nonblocking tool timeouts.

## Staged audit receipts

The first staged audit already uses the iteration15-tested storage design.
`audit_index.py` preserves its full exact JSON receipt as deterministic gzip
under `closeout/archives/`, then writes a compact named pointer with exact byte
counts/digests and summaries. Both default and CRLF-aware Git diagnostics remain
in the full archive; neither is discarded or reinterpreted. Compact size is
checked before opening any output, avoiding the old2MiB failure. Scientific and
Git audit checks are unchanged, and Git configuration is not modified.

Root must copy/hash-check and explicitly stage both the named compact receipt
and its full archive, then reverify the added staged bytes as in the prior
workflow. They are self-excluded from their own first staged audit; the pointer
states this. An explicitly named later audit output can be used without
overwriting the first receipt.

No helper loads a DSP/plugin, builds or deploys a package, restarts a device,
publishes a release, contacts another chat or changes a runtime file.
