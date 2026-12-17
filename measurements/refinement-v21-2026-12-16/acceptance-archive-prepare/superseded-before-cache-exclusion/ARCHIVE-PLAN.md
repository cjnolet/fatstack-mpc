# V21 source-only portable metadata archive preparation

The collector is the exact corrected V20 collector58438c8e with only its V20
variable renamed V21. No collector import/main execution, collection, retained
artifact hashing, audio read, compression/copy operation or Git/canonical change
is performed by this preparation. Root owns the final report, documentation
pins, index audit, selection and any later collection GO.

`ROOTS.json` explicitly names every currently known V21 top-level study root,
including the proposals/reviews, both independent audits, original Color packet,
its UNUSED v2 source sibling, short-regression attempts, H3 executor, performance
proposal/execution, latency adapter and this preparation. Active performance and
latency roots remain pending. Root must select roots and list selected pending
roots in `pending_now_completed` only after confirming their writers are stable.
No future root is admitted automatically.

Later collection requires an exact collector SHA, catalog SHA, selection SHA,
new destination outside V21, `all_selected_writers_stable:true`,
`portable_metadata_only_copy_authorized:true`, and
`retained_local_artifact_hashing_authorized:true`. No such GO, selection,
destination or archive is supplied here.

The unchanged collector copies UTF-8 source/documentation/JSON/log/configuration
metadata. Files at least262144 bytes, all patch/diff/log files, and textual files
containing trailing spaces/tabs, a literal carriage return, or a blank EOF line
are deterministic gzip with mtime0. It records original container bytes/hash,
logical UTF-8 bytes/hash, physical archive name and archived bytes/hash, verifies
the exact roundtrip and never strips or normalizes CRLF or any original bytes.
Already compressed metadata retains its original compressed container and is
validated as UTF-8. The fixed V20 literal-CR behavior is preserved exactly.

Audio/arrays, including f32le payloads, plugin libraries and bundle executables,
binary image/font assets, build objects/dependencies, CSV/TSV and other nonportable payloads
are excluded from copying by the same existing classifier. During a separately
approved future collection they remain local and receive complete byte hashes
in the retained inventory. There is no PCM/array/plugin decoding. Symlinks are
recorded without traversal. Per-file size/time/mode stability is checked during
collection. Existing artifacts are never deleted or overwritten.

Preparation checks only ASTs, literal source equality and synthetic filename
classification. No file payload under an experiment is read or hashed by those
classification checks. The authoritative collector runtime and actual complete
inventory remain unexecuted until Root reviews and authorizes them.
