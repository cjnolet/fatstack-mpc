# Lossless V10 textual evidence archives

These deterministic gzip files retain the complete JSON evidence exceeding
2MiB in `startup-planning` and `power-operation-order`. Archive subdirectories
preserve paths relative to V10, with `.gz` appended. `MANIFEST.json` maps each
archive to its original repository-relative path, byte count and SHA-256.

Gzip uses an empty embedded filename, timestamp0 and compression level9. Every
archive was decompressed and compared byte for byte with its unchanged local
original; decompressed lengths and hashes also match. Byte identity preserves
the exact JSON text and therefore its semantics. No rows, fields or numerical
precision are omitted. Only textual JSON is archived; no audio, arrays,
libraries, binaries or saved plugin states are included.

The original JSON files and their original manifests remain locally unchanged.
The compressed copies allow Git to retain the complete evidence without
checking in oversized uncompressed results. This archive manifest supplements
the original provenance and does not rewrite it.

Verify the committed archives without requiring the local originals:

```sh
python3 measurements/refinement-v10-2026-12-15/checkpoint-text-archives/archive.py verify
```

Restore all original paths into a chosen repository checkout:

```sh
python3 measurements/refinement-v10-2026-12-15/checkpoint-text-archives/archive.py restore /path/to/checkout
```

Restoration creates missing files. An existing file is retained only if its
length and hash already match; a conflicting file stops the replay. The
`compare` command also verifies every archive against the current local
originals. `build` is the completed preparation operation and refuses to
overwrite this manifest or any archive.
