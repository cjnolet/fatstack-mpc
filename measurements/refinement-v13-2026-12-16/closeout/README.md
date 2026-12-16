# V13 evidence storage and verification

These helpers adapt the audited V12 storage design. The authoritative worktree is
`/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK`, with base commit
`cf61059dfce5ff31fabb0bc3620d58a421af7293`. Staging is a source/evidence directory,
not a Git checkout or accepted runtime source. Preparation does not inspect
active trial outputs or run a DSP model.

Root must finish the trial and independent reviews, stop all evidence writers,
finish the V13 README, then create `closeout/ROOT-READY.json`. That receipt requires:

- `base_commit` equal to the pinned base and `all_studies_finished: true`.
- `completed_studies` containing `input-floor`, `forcing-review` and
  `input-floor-review-callback`. Each maps to a `repo_relative_receipt` inside
  the V13 tree and its exact `sha256`. Additional review receipts are allowed.
- `v13_readme_sha256` for the final V13 overview.
- `live_documentation` mapping root-owned text paths, normally `README.md`, to
  current worktree hashes. This never authorizes runtime changes.

Completed, rejected and failed outcomes are valid dispositions. Full raw
failures, original source, licenses, reviews and abandoned attempts stay selected.
No matching claim follows from a completion receipt.

Run helpers with `python3 -B`. After root supplies the readiness hash:

```
python3 -B select_archive.py finalize --ready /absolute/path/ROOT-READY.json --ready-sha HASH
python3 -B select_archive.py verify
```

Selection keeps every UTF-8 source/text path without following symlinks. Audio,
binaries, word arrays, images, states and caches stay local with exclusion paths
recorded in the transfer manifest. Original JSON/JSONL files above 2 MiB are
stored additively as deterministic gzip: empty filename, mtime zero, level nine,
OS header byte 255. Every original byte and path alias remains recoverable;
round-trip comparison and an independent second encoding verify each archive.
No record is filtered, deduplicated or semantically re-encoded.

Root reviews the final manifest hash before running `transfer.py --manifest-sha
HASH` with the required filesystem authorization. Transfer refuses an existing
V13 destination, verifies bytes/modes, and checks all 57 runtime files against
the pinned Git tree before and after copying. It never stages or commits.

Root stages exactly the reviewed path list, copy receipt and intended live
documentation. `audit_index.py --manifest-sha HASH --extra PATH=SHA256` verifies
the exact staged path set and actual blob bytes/modes. Extra receipts need
explicit hashes. Original whitespace defects receive exact path/line/hash
exceptions; new closeout files and live documentation must be clean.

`restore_archives.py ROOT` restores exact original JSON/JSONL paths under a named
root, rejecting mismatches and symlink parents. V12 files and accepted runtime
files are never modified by V13 evidence closeout. No package, installation,
restart, publication or new experiment follows from these helpers.
