#!/usr/bin/env python3
"""Predeclared C0 silent-first repeatability against already frozen operands."""
import json
from pathlib import Path
import driver

OUT = Path(__file__).resolve().parent
lock = driver.read(OUT/'REPEATABILITY-FROZEN-BEFORE.json')
assert driver.sha(OUT/'FROZEN-BEFORE.json') == lock['original_freeze_sha256']
driver.verify_files(lock['files'])
frozen = driver.check()
driver.verify_role('reference')
rows = []
for record in driver.records('reference'):
    if record['suite'] != 'silent' or record['color'] != 0:
        continue
    prior = OUT.parent/'silent-first-wake/renders/reference'/str(record['rate'])/'C0p0'/record['probe']
    assert str(prior) in frozen['files']
    current = driver.load(driver.path('reference', record), record['rate'], 'silent')
    previous = driver.load(prior, record['rate'], 'silent')
    rows.append({'rate': record['rate'], 'level': record['level'],
                 'prior': str(prior), 'prior_sha256': driver.sha(prior),
                 'complete_raw': driver.metric(current, previous),
                 'complete_live_suffix': driver.metric(current[8*record['rate']:], previous[8*record['rate']:])})
assert len(rows) == 4
driver.check()
driver.dump_new(OUT/'C0-REPEATABILITY.json', {'scope': 'Same declared silent-first input/history repeatability; no forced equality or model correction.', 'rows': rows})
print(json.dumps({'comparisons': len(rows), 'all_complete_bitwise_equal': all(row['complete_raw']['audio_bytes_equal'] for row in rows)}))
