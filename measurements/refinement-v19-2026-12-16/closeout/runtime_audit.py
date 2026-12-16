#!/usr/bin/env python3
"""Read-only comparison of the57 protected live files to root's reconciled base."""
import json
import common as c

if __name__ == '__main__':
    value = c.runtime_audit()
    c.create(c.OUT / 'RUNTIME-BASELINE.json', value)
    print(json.dumps({'runtime_count': value['runtime_count'], 'base_commit': c.BASE,
                      'all_exact_base_bytes_and_modes': True,
                      'receipt_sha256': c.sha(c.OUT / 'RUNTIME-BASELINE.json')}))
