#!/usr/bin/env python3
"""Inventory existing public reference histories for a proposed joint-law test."""
import hashlib
import json
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
CACHE = {}


def sha(path):
    path = Path(path)
    if path not in CACHE:
        digest = hashlib.sha256()
        with path.open('rb') as source:
            for block in iter(lambda: source.read(1024*1024),b''):
                digest.update(block)
        CACHE[path] = digest.hexdigest()
    return CACHE[path]


def dump(path,value):
    assert not path.exists(),path
    path.write_text(json.dumps(value,indent=2,allow_nan=False)+'\n')


def main():
    rows = []
    sources = []

    def add(group,reference,input_path,plan_path):
        manifest_path = reference.parent/'manifest.json'
        manifest = json.loads(manifest_path.read_text())
        plan = json.loads(plan_path.read_text())
        case = next(case for case in plan['cases'] if case['name']==reference.parent.name)
        assert set(manifest['normalized_parameters']) == set(case['parameters'])
        assert all(np.float32(manifest['normalized_parameters'][key]).view(np.uint32)==np.float32(value).view(np.uint32) for key,value in case['parameters'].items())
        events = case.get('events',[])
        assert len(events)==len(manifest.get('automation_events',[]))
        for wanted,actual in zip(events,manifest.get('automation_events',[])):
            assert wanted['frame']==actual['frame'] and set(wanted['parameters'])==set(actual['parameters'])
            assert all(np.float32(actual['parameters'][key]).view(np.uint32)==np.float32(value).view(np.uint32) for key,value in wanted['parameters'].items())
        rows.append({'group':group,'reference':str(reference),'reference_sha256':sha(reference),
                     'input':str(input_path),'input_sha256':sha(input_path),'plan':str(plan_path),'plan_sha256':sha(plan_path),
                     'manifest':str(manifest_path),'manifest_sha256':sha(manifest_path),
                     'rate':manifest['sample_rate'],'block':manifest['buffer_size'],'warmup_cycles':manifest['warmup_cycles'],
                     'reference_parameters':case['parameters'],'reference_events':events,'case':case['name'],'probe':reference.name})

    base = ROOT/'measurements/refinement-v6-2026-12-15/color-history'
    for timeline in ['short','long']:
        for reference in sorted((base/f'reference-{timeline}').glob('*/*.wav')):
            add('v6_color_history252',reference,base/f'input-{timeline}'/reference.name,base/f'plan-{timeline}.json')
    sources += [base/'README.md',base/'definition.json',base/'results.json',base/'summary.json',base/'run.py']
    base = ROOT/'measurements/refinement-v6-2026-12-15/color-closed-loop'
    for timeline in ['immediate','delayed']:
        for reference in sorted((base/f'reference-{timeline}').glob('*/*.wav')):
            add('v6_closed_loop40',reference,base/f'input-{timeline}'/reference.name,base/f'plan-{timeline}.json')
    sources += [base/'README.md',base/'DECLARATION.json',base/'RESULTS.json',base/'run.py']
    base = ROOT/'measurements/refinement-v7-2026-12-15/settled-controls'
    for reference in sorted((base/'reference').glob('*/*.wav')):
        add('v7_settled_controls32',reference,base/'inputs'/reference.name,base/'plan-reference.json')
    sources += [base/'README.md',base/'DECLARATION.json',base/'RESULTS-reference.json',base/'run.py']
    base = ROOT/'measurements/refinement-v7-2026-12-15/first-color-wake'
    for rate in [48000,96000]:
        for reference in sorted((base/f'reference-{rate}').glob('*/*.wav')):
            add('v7_first_color_wake70',reference,base/f'input-{rate}'/reference.name,base/'plan-reference.json')
    sources += [base/'README.md',base/'DECLARATION.json',base/'run.py']
    base = OUT.parent/'dense-lf'
    for folder in sorted((base/'renders/reference').iterdir()):
        kind,rate = folder.name.rsplit('-',1)
        for reference in sorted(folder.glob('*/*.wav')):
            add('v8_dense_lf42',reference,base/'inputs'/kind/rate/reference.name,base/f'plan-{kind}-reference.json')
    sources += [base/'RESULTS-NARRATIVE.md',base/'DECLARATION.json',base/'RESULTS.json',base/'TRANSFER-ID.json',base/'LATTICE-DIAGNOSTIC.json']
    base = OUT.parent/'silent-first-wake'
    for folder in sorted((base/'renders/reference').iterdir()):
        for reference in sorted(folder.glob('*/*.wav')):
            add('v8_silent_first8',reference,base/'inputs'/folder.name/reference.name,base/'plan-reference.json')
    sources += [base/'README.md',base/'DECLARATION.json',base/'RESULTS.json',base/'SUPPLEMENT.json']
    expected = {'v6_color_history252':252,'v6_closed_loop40':40,'v7_settled_controls32':32,
                'v7_first_color_wake70':70,'v8_dense_lf42':42,'v8_silent_first8':8}
    counts = {group:sum(row['group']==group for row in rows) for group in expected}
    assert counts==expected and len(rows)==444
    assert all(row['warmup_cycles']==0 for row in rows)
    assert all(not any(np.float32(value).view(np.uint32)==np.float32(.067).view(np.uint32) for key,value in row['reference_parameters'].items() if key=='1') for row in rows)

    broad_path = OUT.parent/'stage-rounding/DATASETS.json'
    broad = []
    for row in json.loads(broad_path.read_text())['records']:
        if row['reference'] is None:
            continue
        broad.append({'id':row['id'],'group':row['cohort'],'rate':row['rate'],'block':row['block'],
                      'reference':row['reference'],'reference_sha256':sha(row['reference']),
                      'input':row['input'],'input_sha256':sha(row['input']),
                      'existing_owned_parameter_plan':row['case'],'existing_plan':row['plan'],
                      'existing_plan_sha256':sha(row['plan'])})
    assert len(broad)==943
    all_paths = [row['reference'] for row in rows+broad]
    assert len(set(all_paths))==1387
    sources += [broad_path,ROOT/'measurements/refinement-v6-2026-12-15/color-isolation/float-kernel/SUPPORTED-C1.json',
                ROOT/'measurements/refinement-v6-2026-12-15/color-isolation/PREFLIGHT.json',
                ROOT/'measurements/refinement-v6-2026-12-15/color-target-constraints/FINDINGS.md',
                OUT.parent/'silent-first-wake-proposal/METRIC-SUMMARY.json',Path(__file__)]
    dump(OUT/'REFERENCE-OPERANDS.json',{
        'scope':'Existing known-data inventory under the user preference to reproduce measured reference histories. No candidate/source/audio generation or scoring. Self-static contrasts become diagnostics, not accuracy acceptance criteria. No per-setting/history coefficient lookup.',
        'history_reference_recordings':444,'history_groups':counts,'history_rows':rows,
        'broad_existing_reference_recordings':943,'broad_rows':broad,
        'union_reference_file_paths':1387,'distinct_reference_WAV_hashes':len({row['reference_sha256'] for row in rows+broad}),
        'counts_are_conditions_not_independent_waveforms':True,'reserved_actual_outputs':0,
        'constraint_and_prior_source_hashes':{str(path):sha(path) for path in sorted(set(sources))}})
    print(json.dumps({'history_recordings':444,'broad_recordings':943,'union_paths':1387,
                      'distinct_WAV_hashes':len({row['reference_sha256'] for row in rows+broad}),
                      'history_groups':counts,'new_audio_or_candidate':False}))


if __name__=='__main__':
    main()
