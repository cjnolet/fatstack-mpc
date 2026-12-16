#!/usr/bin/env python3
"""Explicit optional restore of exact original JSON/JSONL/CSV bytes under a named root."""
import argparse
import gzip
import json
from pathlib import Path
import common as c


def main(root):
    root = Path(root).resolve()
    manifest = c.read(c.OUT / 'ARCHIVE-MANIFEST.json')
    restored, retained = [], []
    for row in manifest['archives']:
        source = c.SOURCE / c.safe_relative(row['archive_repo_relative_path'])
        # A transferred copy resolves its own archives using the same repo-relative path.
        if not source.is_file():
            source = c.TARGET / row['archive_repo_relative_path']
        assert c.digest(source) == (row['archive_bytes'], row['archive_sha256'])
        destination = root / c.safe_relative(row['original_repo_relative_path'])
        for parent in destination.parents:
            if parent.is_relative_to(root):
                assert not parent.is_symlink(), parent
        if destination.exists():
            assert c.digest(destination) == (row['original_bytes'], row['original_sha256'])
            retained.append(str(destination)); continue
        destination.parent.mkdir(parents=True, exist_ok=True)
        with gzip.open(source, 'rb') as original, destination.open('xb') as output:
            for block in iter(lambda: original.read(c.CHUNK), b''):
                output.write(block)
        assert c.digest(destination) == (row['original_bytes'], row['original_sha256'])
        restored.append(str(destination))
    print(json.dumps({'restored': restored, 'matching_existing_originals_retained': retained,
                      'no_original_overwritten': True}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('root')
    main(parser.parse_args().root)
