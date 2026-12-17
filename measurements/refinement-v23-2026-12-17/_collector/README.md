# Final V23 archive collector contract

Source-only preparation. The collector has not run. V23 may continue gaining files; Root will finish its README, stop all writers and authorize one collection. The eventual destination is `/private/tmp/fatstack-v23-archive-20261217-final`; it must not already exist. The collector never writes canonical source, Git, plugins or the device.

The complete final V23 inventory is collected without a success filter. All source, drafts, superseded preparations, errors, reports, freezes, GOs and stage receipts are preserved. Ordinary UTF-8 text is copied exactly. Text larger than 1 MiB, patch/diff/log files and whitespace-sensitive text receive deterministic gzip aliases. Existing gzip text keeps its exact compressed bytes. Every alias records source, logical and archived sizes/hashes; decompression must recover the original bytes exactly. Modes are retained. Source directories and the complete initial inventory are recorded.

Audio, arrays, libraries, object/build artifacts, product archives, media and other nontext files remain local. The collector records each full file SHA-256, size, mode and resolved path without decoding audio/arrays or copying those payloads into the archive. File suffixes plus binary magic and UTF-8/NUL checks exclude payloads. Symlinks remain local; file targets receive full hashes; directory symlinks are never followed. These retained payloads must not be added to Git. Python source is AST-parsed without importing it; any syntax failure and all collected material are retained, and collection fails rather than dropping that source.

The collector checks every source signature during copying, rehashes every source file afterward and verifies the final inventory and root signature. All copied files have exact byte/mode checks and every gzip alias has an exact roundtrip check. Failure leaves its partial destination and a failure receipt; there is no automatic retry or overwrite. No numerical data analysis, model arithmetic, build, library load or reference capture is performed.

Root reviews `collect.py`, `SELECTION.json` and this contract, then creates a GO JSON. No additional reviewer or source-freeze file is required. The GO must contain `authorized: true`, `collector_sha256`, `selection_sha256`, `contract_sha256`, the exact `destination`, `final_Root_README_sha256`, and these five true attestations:

- `all_V23_studies_and_audits_complete`
- `all_V23_writers_stopped`
- `final_Root_README_written`
- `portable_copy_authorized`
- `retained_local_full_byte_hashing_authorized`

After authorization, run the declared virtualenv Python with `-B`, this collector path and `--go <Root GO path>`. The collector archives its own source, selection, contract, source-preparation metadata and GO beneath `_collector/`. `ARCHIVE-MANIFEST.json`, `RETAINED-LOCAL.json`, `PYTHON-AST-CHECKS.json` and `COLLECTION-RECEIPT.json` form the final collection evidence. Root owns the later canonical copy, index audit, commit and push.
