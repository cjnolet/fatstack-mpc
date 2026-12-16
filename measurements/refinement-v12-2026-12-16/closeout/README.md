# V12 evidence storage and verification

The authoritative worktree is `/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK`,
base `5aad707bcce05f116f78dc4a8e0ceaee29ea62e1`. Staging is
`/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc` and is never a Git
or runtime source. These helpers adapt the audited V11 closeout design. They do
no experiment, plugin loading, Git mutation or device action.

The preparation receipt covers the storage helpers and their synthetic checks.
Selection, compression and transfer use a separate completion receipt after
the kernel milestone and all reports are complete. Root owns final readiness, any live README change,
copying, staging, index audit, commit and push. Do not change the matching policy:
existing V12 freezes pin its bytes.

Run with `python3 -B` so imports create no bytecode cache.

## Required completion receipt

Root creates `closeout/ROOT-READY.json` after all source and reports have stopped
changing. It must contain this schema; every receipt path is repository-relative,
inside the V12 tree and hash-bound. Completed, rejected, capped and empty outcomes
are valid final dispositions; they do not become successful matching claims.

```json
{
  "base_commit": "5aad707bcce05f116f78dc4a8e0ceaee29ea62e1",
  "all_studies_finished": true,
  "completed_studies": {
    "callback-color-phase": {"repo_relative_receipt": "measurements/refinement-v12-2026-12-16/STUDY/RECEIPT", "sha256": "ROOT_SUPPLIES_HASH"},
    "startup-host-clock": {"repo_relative_receipt": "measurements/refinement-v12-2026-12-16/STUDY/RECEIPT", "sha256": "ROOT_SUPPLIES_HASH"},
    "color-state-law": {"repo_relative_receipt": "measurements/refinement-v12-2026-12-16/STUDY/RECEIPT", "sha256": "ROOT_SUPPLIES_HASH"},
    "color-shared-unitgain": {"repo_relative_receipt": "measurements/refinement-v12-2026-12-16/STUDY/RECEIPT", "sha256": "ROOT_SUPPLIES_HASH"},
    "color25-instrument": {"repo_relative_receipt": "measurements/refinement-v12-2026-12-16/STUDY/RECEIPT", "sha256": "ROOT_SUPPLIES_HASH"},
    "color25-ftz-math": {"repo_relative_receipt": "measurements/refinement-v12-2026-12-16/STUDY/RECEIPT", "sha256": "ROOT_SUPPLIES_HASH"},
    "color25-direct-ftz": {"repo_relative_receipt": "measurements/refinement-v12-2026-12-16/STUDY/RECEIPT", "sha256": "ROOT_SUPPLIES_HASH"},
    "color25-kernel": {"repo_relative_receipt": "measurements/refinement-v12-2026-12-16/STUDY/RECEIPT", "sha256": "ROOT_SUPPLIES_HASH"}
  },
  "v12_readme_sha256": "ROOT_SUPPLIES_FINAL_OVERVIEW_HASH",
  "live_documentation": {"README.md": "ROOT_SUPPLIES_FINAL_LIVE_README_HASH"}
}
```

Additional audit or correction receipts may be listed. The optional live-document
map accepts text paths outside the protected runtime. It cannot authorize runtime
changes. Root can list the unchanged live README without staging it.

## Exact selection and deterministic compression

`common.py` walks the entire final V12 tree without following symlinks. It keeps
UTF-8 source, copied headers and licenses, reports, failed attempts, JSON/JSONL,
logs and unknown UTF-8 text at every original path. It rejects NUL/invalid UTF-8
in declared text. No source/framework deduplication or original deletion occurs.
Audio, binaries, word arrays (`.u32`/`.u64` included), images, states and caches stay
local. The transfer manifest records their lexical paths, sizes and exclusions;
existing immutable hash receipts stay selected. Old and corrected failed attempts
must both remain present.

Every original JSON **or JSONL** strictly larger than 2 MiB is stored additively
under `closeout/archives/<original-V12-relative-path>.gz`. All original bytes remain
local. Compression streams 1 MiB blocks with empty gzip filename, mtime 0, level 9
and OS header byte 255. No JSON is parsed/re-encoded. Each archive is decompressed
and compared against every original byte, and a second encoding to a hash sink
must produce identical bytes under the recorded Python/zlib environment.

The archive and transfer manifests retain original absolute, repository-relative
and V12-relative aliases, both sizes and SHA256 hashes, round-trip proofs and
original-retention status. Existing absolute paths inside frozen evidence are
never rewritten. A restored clone can recreate the exact original JSON/JSONL
paths with `restore_archives.py ROOT`; mismatches and symlink parents are rejected.

The provisional completed inventory outside the active kernel was 302 text files,
3,274,990,808 bytes, including 14 JSON files above 2 MiB. This is a preparation
observation, not a final manifest; the kernel and final reports are added only
after completion. Do not put those large originals directly in Git. Final control
manifests must remain below 2 MiB to avoid self-referential compression.

## Root-controlled finalization, transfer and index audit

1. Finish all reports and the V12 README, then write and hash `ROOT-READY.json`.
2. Run `select_archive.py finalize --ready /absolute/path/ROOT-READY.json --ready-sha HASH`.
   This creates archives and final manifests only in staging. Run `verify` afterward.
3. Review the finalized manifest SHA. Run `transfer.py --manifest-sha HASH` with the
   required filesystem authorization. It refuses an existing destination V12 tree,
   verifies all bytes/modes and runtime, then copies only selected text/archives and
   self-excluded control metadata. It creates `closeout/COPY-RECEIPT.json` in the
   target. It never stages or commits.
4. Root stages exactly the reviewed transfer paths and any changed live README.
   Run `audit_index.py --manifest-sha HASH --extra measurements/refinement-v12-2026-12-16/closeout/COPY-RECEIPT.json=HASH`.
   The read-only auditor checks the exact staged path set, each actual Git blob's
   bytes/mode/SHA256, worktree bytes and all 57 protected runtime paths. Additional
   root-authored receipts require explicit `--extra path=HASH` arguments. The audit
   receipt can be copied/staged afterward and reverified with its explicit hash.

Whitespace preservation is exact-path, line and hash bound. Ordinary and
command-local CRLF-aware checks may retain named defects only in original research
bytes. New closeout files, the V12 overview and live documentation must be clean.
No global Git setting or blanket whitespace exception changes. Source freezes and
old metadata failures retain their original bytes and corrected interpretations.

The 57 runtime paths are derived from the pinned Git tree and compared byte for
byte plus executable mode. Staging's stale raw source is never copied. A checkpoint
adds evidence only; no package, install, restart or publication follows.
