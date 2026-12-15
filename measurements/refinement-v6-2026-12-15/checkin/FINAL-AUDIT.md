# V6 text evidence copy audit

The preliminary selection contains 742 source/text files totaling 28,917,293
bytes. `selected-text.json` gives exact staging-relative paths, sizes and
SHA-256 values; `selected-paths.txt` gives the same paths for review. Copy only
listed files and verify their hashes at copy time. The final `copy-manifest.json`
also includes the audit support files and omits any file changed since the
preliminary snapshot. Its own file is the conventional self-manifest exception.

The selection includes the frozen raw candidate and release source snapshots,
locks, retained failures, sanitizer evidence, isolated HP/Color research,
actual-VST `PROOF.json`/provenance, finalized spectrum reports and CSVs, public
licenses, and 21 new tool scripts. The actual-VST runner is
`tools/verify_actual_full_plugin_v6.py`. The original repository's ignore rules
reject none of the selected candidates; no force-add is needed.

No original worktree, index, configuration, wrapper or skin file was written by
the audit. Original Git metadata hashes stayed unchanged during the audit
snapshot. Root's later authorized copy/commit is a separate operation. No skin
file is selected; its pending 0.2.11 work remains outside this checkpoint.

## Excluded local artifacts

- All WAV/audio, NPY/NPZ, libraries, object files, archives and other binary
  intermediates are excluded. No audio plugin bundle or proprietary plugin
  binary is selected. Paths naming the installed reference plugin inside
  provenance are text metadata only.
- The generated native build, frozen host, both generated-render trees
  (including orchestration-attempt1), debug-symbol bundles and hidden caches
  are excluded. Retained attempt/failure descriptions, source snapshots and
  logs outside those trees remain selected.
- Three extensionless native executables outside excluded build trees were
  detected by magic bytes and excluded: `candidate/sanitizer/results/baseline`,
  `candidate/sanitizer/results/edge-and-own-wake`, and
  `color-isolation/public-gain-search` (all relative to the v6 evidence root).
- All 114 observed symlinks are excluded and were not followed. All use absolute
  local targets: three spectrum input-directory links and 111 generated matrix
  WAV input links. They are not portable check-in material.

`EXCLUDED.json` lists every excluded path/reason and each observed symlink.
Generated trees are pruned, so the report does not inventory their internal
files; none can enter the selected set.

## Credential and license checks

All selected UTF-8 text was scanned for private-key blocks, recognizable AWS,
GitHub and API tokens, URL credentials and long literal credential assignments.
There were no findings. The report does not print credential values.

Public fastapprox `COPYING` files and full BSD notices in copied headers are
selected. The canonical `Content/THIRD_PARTY_NOTICES.txt` already in the original
repository is byte-identical to staging, SHA-256
`cc96faa40cc54a694603c171edc3b19fa973acc4de3c2f012aec41227c037592`;
it does not require another copy for this evidence audit.

The audit is a file-selection and pattern review, not a certification of all
material inside excluded local build directories. New Color/closed-loop or
residual diagnostics created after the snapshot are intentionally outside this
copy set and can be audited for a later evidence commit.
