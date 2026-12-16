# V14 evidence storage

These helpers reuse the audited V13 storage design with base
`2499557d03ce14c8e3b196617da5912365a240ba` and prefix
`measurements/refinement-v14-2026-12-16`. The authoritative worktree is
`/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK`; staging is not a Git
checkout or accepted runtime source. Preparation does not inspect active outputs.

After every experiment/review writer stops, root creates `ROOT-READY.json` with
`base_commit`, `all_studies_finished: true`, `v14_readme_sha256`, and
`completed_studies` containing `color-evidence-review`, `color-eq-verification`
(the retained native-preflight failure), and `color-eq-lowlevel` (the separately
frozen successor's final disposition). Each completion entry has a V14
`repo_relative_receipt` and exact `sha256`; additional reviews are allowed.
`live_documentation` can bind the current root README and optional Color-behavior
documentation. It never authorizes runtime changes.

Root then runs `select_archive.py finalize --ready ABSOLUTE_READY_PATH
--ready-sha HASH`, followed by `select_archive.py verify`, using `python3 -B`.
Selection preserves all UTF-8 sources, licenses, reviews, failed attempts and
reports. Scientific SVG stays text. PNG previews, audio, libraries, arrays and
caches stay local. Known full manufacturer-page cache paths are excluded with
their exact path/size/hash; the URL/hash/limited-excerpt record remains selected.

JSON, JSONL **and CSV** above 2 MiB receive additive deterministic gzip archives:
empty filename, mtime zero, level nine, OS byte 255. Every byte, original path
alias, hash and mode is retained. Full round-trip comparison and a second encoding
verify each archive. No CSV or JSON is parsed/re-encoded for storage.
`restore_archives.py ROOT` restores exact original JSON/JSONL/CSV paths and rejects
mismatches and symlink parents.

After reviewing the manifest hash, root owns transfer, exact staging, staged-blob
audit, commit and push. Transfer refuses an existing V14 destination. All 57
runtime files are compared to the pinned Git tree before/after transfer; V13 is
unchanged. Original whitespace exceptions are exact path/line/hash records;
new closeout and live documentation must remain clean. These helpers perform no
plugin, model, deployment or new DSP test.
