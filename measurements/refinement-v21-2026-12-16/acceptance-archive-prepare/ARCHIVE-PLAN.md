# V21 source-only portable metadata archive preparation

The collector is the corrected V20 collector58438c8e with its V20 variable
renamed V21 and the exact directory component `cache` added to BUILD_PARTS.
Generated/compiler-cache headers, text and objects remain local under the same
existing build classification rules. No other collector logic changed.
No collector import/main execution, collection, retained
artifact hashing, audio read, compression/copy operation or Git/canonical change
is performed by this preparation. Root owns the final report, documentation
pins, index audit, selection and any later collection GO.

`ROOTS.json` explicitly names every currently known V21 top-level study root,
including the proposals/reviews, both independent audits, original Color packet,
its UNUSED v2 source sibling, short-regression attempts, H3 executor, performance
proposal/execution, latency adapter and this preparation. The historical catalog
is byte-preserved. CATALOG-CLOSURE.json records Root's later confirmation that
the previously pending performance/latency roots are complete and stable; final
selection must still name them in `pending_now_completed` under that catalog.
No future root is admitted automatically. Root confirms this archive writer is
also closed before its final collection GO.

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

The pre-cache collector, catalog and preparation are retained byte for byte in
superseded-before-cache-exclusion/. This update checks only literal/AST equality
apart from the one cache literal and the three requested synthetic cache header,
text and object paths. Earlier audio, timing and DSP tests are not rerun. No
experiment payload is read or hashed by these checks. The authoritative
collector runtime and actual complete inventory remain unexecuted until Root
reviews and authorizes them.
