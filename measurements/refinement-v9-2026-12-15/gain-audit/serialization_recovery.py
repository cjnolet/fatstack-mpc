#!/usr/bin/env python3
"""Approved JSON-scalar-only recovery; original frozen analysis remains unchanged."""
from collections import Counter
import hashlib
import json
from pathlib import Path

import numpy as np
import analysis
import driver

OUT = Path(__file__).resolve().parent


def main():
    lock_path = OUT / 'SERIALIZATION-RECOVERY-FROZEN.json'
    lock = driver.read(lock_path)
    driver.verify_files(lock['files'])
    driver.check()
    assert driver.sha(OUT / 'FROZEN-BEFORE.json') == lock['original_freeze_sha256']
    attempted = OUT / 'RESULTS.json'
    preserved = OUT / 'RESULTS-ATTEMPT1-EMPTY.json'
    assert attempted.exists() and attempted.stat().st_size == 0
    assert driver.sha(attempted) == lock['empty_attempt_sha256']
    assert not preserved.exists() and not (OUT / 'SERIALIZATION-RECOVERY-RECEIPT.json').exists()
    # Preserve the empty first attempt. No output is overwritten or audio rerendered.
    attempted.rename(preserved)
    conversions = Counter()

    def scalar(value):
        if isinstance(value, np.generic):
            conversions[type(value).__module__ + '.' + type(value).__name__] += 1
            return value.item()
        raise TypeError(f'Unsupported non-NumPy-scalar type {type(value).__name__}')

    def dump_scalars(filename, value):
        # Encode before exclusive creation, retaining allow_nan=False and all
        # original values, formulas, guard thresholds and key ordering.
        encoded = json.dumps(value, indent=2, allow_nan=False, default=scalar) + '\n'
        with Path(filename).open('x') as stream:
            stream.write(encoded)

    analysis.dump_new = dump_scalars
    analysis.main()
    driver.verify_files(lock['files'])
    driver.check()
    driver.dump_new(OUT / 'SERIALIZATION-RECOVERY-RECEIPT.json', {
        'status': 'ORIGINAL_FROZEN_ANALYSIS_COMPLETED_WITH_NUMPY_SCALAR_JSON_ADAPTER_ONLY',
        'recovery_lock_sha256': driver.sha(lock_path),
        'original_freeze_sha256': lock['original_freeze_sha256'],
        'original_analysis_sha256': driver.sha(OUT / 'analysis.py'),
        'original_driver_sha256': driver.sha(OUT / 'driver.py'),
        'preserved_first_attempt': str(preserved),
        'preserved_first_attempt_sha256': driver.sha(preserved),
        'numpy_scalar_serialization_conversions': dict(conversions),
        'results_sha256': driver.sha(OUT / 'RESULTS.json'),
        'raw_scores_sha256': driver.sha(OUT / 'RAW-SCORES.csv'),
        'allow_nan': False, 'no_audio_rerender_source_plan_metric_guard_or_threshold_change': True})


if __name__ == '__main__':
    main()
