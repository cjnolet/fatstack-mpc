# Additive lossless V10 JSON archive supplement

This supplements `../checkpoint-text-archives` without changing its six gzip
files, source, verification or manifest. It stores every other currently
immutable V10 textual JSON file larger than2MiB. Paths inside this directory
preserve V10-relative original paths with `.gz` appended.

`MANIFEST.json` records each original repository-relative path, byte count and
SHA-256 plus its archive path, count and hash. Gzip uses an empty embedded
filename, timestamp0 and compression level9. Each archive is decompressed and
compared every byte against its unchanged original, and independently
recompressed to verify deterministic bytes. Identical JSON bytes preserve its
exact semantics; no records or precision are omitted. No audio, array, library,
binary or saved-state file is archived.

All original JSON and original provenance/manifests remain locally unchanged.
The first archive and this supplement together provide lossless Git storage for
oversized evidence, without requiring oversized original JSON blobs in Git.

Verify this supplement independently:

```sh
python3 measurements/refinement-v10-2026-12-15/checkpoint-text-archives-supplement/archive.py verify
```

Replay its original paths into a chosen repository checkout:

```sh
python3 measurements/refinement-v10-2026-12-15/checkpoint-text-archives-supplement/archive.py restore /path/to/checkout
```

Run the first archive's corresponding restore command to replay its six files.
Restoration creates missing files and accepts existing files only if their
length and hash already match; it stops on conflicts. `compare` additionally
checks every archive against local originals. The completed `build` operation
refuses to overwrite archives or its manifest.
