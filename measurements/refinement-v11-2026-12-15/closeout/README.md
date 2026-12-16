# V11 closeout preparation and root-controlled transfer

The closeout scripts preserve exact source/evidence bytes and do no experiment
or Git mutation. At preparation time the authoritative live checkout is
`/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK`, reconciled base
`bd746486e69636740600146e968adc0b4ec8069c`. Staging is
`/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc`.
The staging repository's old Git HEAD/runtime are not used as a product source.
The57 protected runtime paths in `RUNTIME-BASELINE.json` equal the reconciled
base's bytes and executable modes. Root owns the final live documentation,
transfer execution, staging, check-in and push.

Run these tools with `python3 -B` from staging so no cache enters the evidence
inventory. Preparation created scripts and a read-only runtime receipt only.
It did not finalize selection, compress study JSON, copy a checkout, load DSP,
render audio, stage files or create a commit.

## Completion receipt before finalization

Root creates `closeout/ROOT-READY.json` only after both remaining studies finish
and the V11 root README exists. Its explicit schema is:

```json
{
  "base_commit": "bd746486e69636740600146e968adc0b4ec8069c",
  "all_studies_finished": true,
  "completed_studies": {
    "current209-positiveF": {
      "repo_relative_receipt": "measurements/refinement-v11-2026-12-15/current209-positiveF/FINAL-AUDIT.json",
      "sha256": "ROOT_SUPPLIES_COMPLETED_RECEIPT_SHA256"
    },
    "color-own-wake": {
      "repo_relative_receipt": "measurements/refinement-v11-2026-12-15/ACTUAL_STUDY_PATH/FINAL_RECEIPT.json",
      "sha256": "ROOT_SUPPLIES_COMPLETED_RECEIPT_SHA256"
    }
  },
  "v11_readme_sha256": "ROOT_SUPPLIES_OVERVIEW_SHA256",
  "live_documentation": {
    "README.md": "ROOT_SUPPLIES_LIVE_DOCUMENT_SHA256"
  }
}
```

The study aliases are fixed readiness requirements; actual final receipt paths
may differ. Additional completed-study receipts may be listed. Each receipt
must be inside V11 and match its hash. The optional live-documentation map pins
only root-reviewed target-checkout paths. It may contain unchanged documents,
which do not need staging. Runtime paths cannot be supplied as documentation.

Root invokes `select_archive.py finalize --ready /absolute/path/ROOT-READY.json
--ready-sha HASH` only after those conditions hold. `verify` subsequently
rechecks the finalized source/text set, hashes, archives, runtime and readiness.
These commands write staging closeout metadata/storage only.

## Selection and lossless storage

The selector walks the complete V11 lexical tree without following symlink
files or directories. It retains UTF-8 source, text, manifests, reports, failed
attempts, logs and extensionless licenses at every original path. All source
snapshots and copied framework headers/licenses remain separate, even when
identical. There is no framework deduplication, original deletion or rewrite.
Audio, compiled binaries, arrays, images, states and caches stay local; their
paths/sizes/exclusion reasons remain in the transfer manifest, and their
existing immutable hash receipts are retained. Content validation rejects NUL
or invalid UTF-8 in a purported text file. Unknown UTF-8 text is included.

Every original study JSON strictly larger than2MiB is represented in Git by a
deterministic gzip under `closeout/archives/`, retaining its complete original
relative path. Original files remain local. Gzip uses empty filename, mtime0,
level9 and OS header byte255. Each archive is decompressed and compared against
every original byte; uncompressed size/SHA256 are checked. A second encoding
through a hash sink proves identical compressed bytes under the recorded
Python/zlib environment. No JSON values, rows, whitespace or path references
are parsed and re-encoded for storage.

`ARCHIVE-MANIFEST.json` and `TRANSFER-MANIFEST.json` record absolute, repository-
relative and V11-relative path aliases, original size/hash, archive size/hash,
round-trip proof and original-retention status. Final control manifests must
remain below2MiB to avoid a self-referential archive design. The transfer
manifest, path list and finalization receipt exclude their own hashes from the
selected-files map and list themselves explicitly as metadata paths.

`restore_archives.py ROOT` optionally recreates exact original JSON paths under
a named writable repository root. Existing matching originals are retained;
mismatched files and symlink-parent traversal are rejected. This restoration
is a separate explicit filesystem operation, not part of preparation/copy.
The original absolute paths embedded inside frozen JSON remain unchanged.

## Transfer and staged verification

After reviewing the manifest and its SHA256, root executes `transfer.py
--manifest-sha HASH` with the required filesystem escalation. The transfer
refuses an existing destination V11 tree, rechecks all source/archive/runtime
bytes, then copies selected files and self-excluded metadata exactly. It
creates a destination `closeout/COPY-RECEIPT.json` after verification. It never
invokes `git add`, commit, push, deployment, or experiment tools.

Root stages the reviewed paths itself. `audit_index.py --manifest-sha HASH
--extra measurements/refinement-v11-2026-12-15/closeout/COPY-RECEIPT.json=HASH`
then reads the index, requires the exact expected staged path set and verifies
each actual staged Git blob's full bytes, SHA256 and mode against the reviewed
selection. Additional root-authored receipts require explicit repeated
`--extra path=HASH` arguments. The auditor also compares worktree bytes and
rechecks the57 runtime files. It changes neither index nor Git configuration.
The audit receipt itself is created in staging; root may copy/stage it
separately and rerun with its explicitly reviewed hash and a fresh output name.

Formatting exceptions are per-path, per-line and hash-bound in
`FORMAT-EXCEPTIONS.json`: CRLF endings, literal trailing space/tab, space-before-
tab indentation and terminal blank lines. Original study bytes are preserved.
Both ordinary and command-local CRLF-aware Git whitespace checks run against
staged blobs. Every reported exception must match the named preserved file and
line; live documentation and new closeout/root-overview files get no research
exception. No blanket exemption or global configuration change is used.

The finalized transfer remains an evidence checkpoint. No new runtime,
package, installation, restart or publication follows from these helpers.
