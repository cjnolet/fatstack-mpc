The UI21 tested evidence is intact. All 119 checkpoint entries, 122 source-freeze
pins, 20 promotion source/asset entries and 39 ZIP members verify. The manifest
SHA remains `61ff6add611e33985ea41032922a5d60d48e5ceb893999b05364e19920d02b02`.

PROMOTION-PATHS.json has seven keys:
`exact_changed_mpc_source_asset_files` (20 paths),
`root_helper_must_already_match` (one path),
`root_canonical_raw_must_match` (one path), `merge_docs` (two instructions),
`preserve_root_H2_desktop`, `no_copy` (four exclusions), and
`local_only_not_promoted_or_installed`. This describes 22 unique live paths
including the two root prerequisites.

CHECKPOINT-MANIFEST.json has five keys: `source_text_and_changed_assets`
(119 paths: 24 project and 95 research/evidence),
`local_artifacts_are_hashes_only`, `source_freeze_unchanged`,
`generic_host_failure_retained`, and
`earlier_rawSDK_nearzero_failure_remains_in_separate_closed_study`.

The committed task baseline is `1c395691d314054e343bd14843034448789d2838`.
Against that commit, the 20 MPC promotion paths comprise 16 modifications and
four additions. The latter are CANDIDATE-UI21.md, FloatGainMapping.h,
mix-popup-preview.png and oversampling-popup-preview.png. The two popup previews
have non-null base_UI20_sha256 fields because they existed in the UI20 staging
project; they were absent from the committed task baseline. Those fields are
staging provenance, not a complete Git patch ancestry assertion.

Root applied the planned source promotion while this read-only audit ran.
The final working-tree snapshot matches all 20 tested MPC paths, both root
raw209/helper prerequisites, and the independently frozen H2 desktop adapter
and CMake source. No source/tested-byte discrepancy remains in those paths.
The tree is intentionally uncommitted at this observation; AUDIT.json records
the exact observed status. This agent changed no checkout, candidate or artifact.

The contained candidate is not a complete repository. It omits 408 of the
481 historically tracked MPC files; those existing files must be retained when
copying the explicit promotion paths. Its inherited INTEGRATION.md also lacks
the final UI20 evidence-link paragraph present in Git and retains old UI20
wording. It is a docs-merge input, not a live replacement. README, BUILD,
CORE-SHARING, UI-LAYOUT, USER_GUIDE and current_local_integration metadata need
the recommended current-version wording; historical device fields remain intact.

RECOMMENDED-INTEGRATION.md supplies copyable text and a small update checklist.
RECOMMENDED-current_local_integration.json is a suggested replacement for only
that nested object. Preserve the previous object in history before updating.
