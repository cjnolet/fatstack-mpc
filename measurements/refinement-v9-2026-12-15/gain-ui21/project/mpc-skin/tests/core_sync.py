#!/usr/bin/env python3
"""Reject stale generated DSP, helper/notice drift, and canonical source changes."""
import importlib.util
from pathlib import Path
import shutil
import tempfile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('sync_core', ROOT / 'sync_core.py')
sync = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync)


def must_reject(destination, source):
    try:
        sync.synchronize(check=True, destination=destination, source_root=source)
    except ValueError:
        return
    raise AssertionError('Accepted stale canonical/generated source')


sync.synchronize(check=True)
with tempfile.TemporaryDirectory(prefix='fatstack-core-sync-') as temporary:
    temporary = Path(temporary)
    canonical = temporary / 'canonical'
    source = ROOT.parent / 'plugins/Fatstack'
    shutil.copytree(source / 'src', canonical / 'plugins/Fatstack/src')
    shutil.copytree(source / 'Content', canonical / 'plugins/Fatstack/Content')
    generated = temporary / 'skin'
    sync.synchronize(destination=generated, source_root=canonical)
    sync.synchronize(check=True, destination=generated, source_root=canonical)
    for relative in sync.expected_outputs(canonical):
        path = generated / relative
        original = path.read_bytes()
        path.write_bytes(original + b'\n')
        must_reject(generated, canonical)
        path.write_bytes(original)
    path = canonical / 'plugins/Fatstack/src/Fatstack.cpp'
    path.write_bytes(path.read_bytes() + b'\n// New canonical source revision.\n')
    must_reject(generated, canonical)
print('PASS canonical source, generated core/helper/license/manifest drift rejection')
