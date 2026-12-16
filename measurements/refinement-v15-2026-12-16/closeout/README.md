# Iteration 15 evidence storage

The authoritative checkout is
`/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK`, based on
`9d4eb9c531ce8bffb8792ae0085941b860bc9051`. Writable research staging is not an
accepted runtime source or a Git checkout. All 57 protected runtime files are
compared byte for byte and by mode before/after evidence transfer.

The helpers reuse the audited iteration 14 storage design. Sources, protocols,
licenses, original failures, reviews, raw score tables and documentation remain
selected. Audio, libraries, arrays and caches remain local. No acceptance test or
numerical result is changed by storage.

JSON/JSONL/CSV larger than 2 MiB get additive deterministic gzip storage with
empty filename, mtime zero, compression level nine and OS byte 255. Every
original path alias, byte count, digest and mode is retained; round-trip and
second-encoding checks validate the exact original bytes. `restore_archives.py`
restores these named text paths and rejects mismatches and symlink parents.

The completed latency frequency tables are already compressed by the frozen
analysis runner. Only their exact declared `latency-check/analysis-complete/`
paths are allowed as precompressed scientific CSV. Stream validation records
compressed bytes/digest, decompressed UTF-8/CSV bytes/digest, every row count,
header and original gzip timestamp/filename metadata. Exact original gzip bytes
are selected; the deterministic rules for new archives do not rewrite them.

The first externally timed-out analysis tree remains in place and is explicitly
incomplete. Its CSV streams can be truncated; they are not parsed or selected as
complete scientific tables. Exact source hashes and sizes remain in the timeout
receipt and exclusion inventory. Other partial text evidence is retained.
The recovery changes only its output directory/provenance guard; no DSP render,
formula, threshold or primary score is adjusted.

After all writers finish, root binds the final overview, study receipts and live
documentation in `ROOT-READY.json`. Root then finalizes and verifies the selected
manifest, executes the exact transfer, stages only named evidence/documentation,
audits actual staged blob bytes/modes, and commits/pushes without force. Git's
signing configuration stays unchanged; the task uses an unsigned command only.

These helpers do not load a model/plugin, deploy a package, restart the MPC,
publish a release or contact another chat.
