#!/usr/bin/env python3
"""Close the fixed sixteen-output study without new rendering or model changes."""
import json

import numpy as np
from scipy.io import wavfile

import silent_wake as study


def main():
    study.check()
    result = json.loads((study.OUT/'RESULTS.json').read_text())
    prediction = json.loads((study.OUT/'PREDICTIONS-BEFORE-ACTUAL.json').read_text())
    assert len(list((study.OUT/'renders').rglob('*.wav'))) == 16
    assert len(list((study.OUT/'renders').rglob('manifest.json'))) == 8
    provenance_files = 0
    for product in ['reference','fatstack']:
        for rate in study.RATES:
            provenance = json.loads((study.OUT/f'RENDER-{product}-{rate}.json').read_text())
            assert provenance['returncode'] == 0
            for filename,expected in provenance['files'].items():
                assert study.original.sha(study.OUT/filename) == expected
                provenance_files += 1
            for color in study.COLORS:
                path = study.OUT/'renders'/product/str(rate)/study.original.case_name(color)/'manifest.json'
                manifest = json.loads(path.read_text())
                assert manifest['sample_rate'] == rate and manifest['buffer_size'] == 128 and manifest['warmup_cycles'] == 0
                assert not manifest.get('automation_events')
                expected = next(case for case in study.plan(product)['cases'] if case['name'] == path.parent.name)
                assert manifest['normalized_parameters'] == expected['parameters']
    assert provenance_files == 24
    for rate in study.RATES:
        for level in ['full','half']:
            _,data = wavfile.read(study.OUT/'inputs'/str(rate)/(level+'.wav'))
            _,old = wavfile.read(study.DENSE/'inputs/dense'/str(rate)/(level+'.wav'))
            assert np.all(data[:8*rate].view(np.uint32) == 0)
            assert data[8*rate:].tobytes() == old.tobytes()
    exact_c0_samples = 0
    for row in result['history_intervention']:
        rate,color,level,product = [row[key] for key in ['rate','color','level','product']]
        late = study.load(product,rate,color,level)[8*rate:]
        cold = study.fixed.load(product,'dense',rate,color,level)
        score = study.fixed.metric(late,cold)
        assert score == row['complete_live_suffix_vs_immediate']
        if color == 0:
            assert score['exact_words']
            exact_c0_samples += late.size
    assert exact_c0_samples == 25344000
    for row in result['primary_raw']:
        score = study.fixed.metric(study.load('fatstack',row['rate'],row['color'],row['level']),
                                   study.load('reference',row['rate'],row['color'],row['level']))
        assert score == row['complete_raw']
    native_count = 0
    for row in prediction['rows']:
        for name,model in row['models'].items():
            path = study.OUT/model['file']
            assert study.original.sha(path) == model['sha256']
            data = np.fromfile(path,np.float32).reshape(30*row['rate'],2)
            assert np.isfinite(data).all()
            if name == 'H0':
                assert data.tobytes() == study.load('fatstack',row['rate'],row['color'],row['level']).tobytes()
            native_count += 1
    assert native_count == 24
    for filename,script in [('SUPPLEMENT.json','supplement.py'),('NATIVE-HELD-SCORES.json','native_held_scores.py')]:
        data = json.loads((study.OUT/filename).read_text())
        assert data['script_sha256'] == study.original.sha(study.OUT/script)
        assert data['reserved_outputs'] == 0
    study.check()
    study.dump(study.OUT/'AUDIT.json',{
        'scope':'Read-only closure of counts, hashes, exact bytes and stored complete raw metrics; no new actual/native output, candidate, coefficient quantization or relaxed guard.',
        'all88_frozen_dependencies_unchanged':True,'actual_outputs':16,'actual_case_manifests':8,
        'all24_actual_provenance_hashes_verified':True,'native_predictions_before_actual':24,
        'all8_H0_actual_baselines_byte_checked':True,'all16_history_intervention_metrics_recomputed':True,
        'all8_complete_raw_accuracy_metrics_recomputed':True,'all8_C0_live_suffixes_exact':True,
        'exact_C0_channel_samples':exact_c0_samples,'all_four_input_prefixes_positive_zero':True,
        'all_four_live_input_suffixes_unchanged':True,'no_events_zero_warmup_block128_verified':True,
        'reference_prefix_floor_and_complete_power2_failure_preserved':True,
        'new_candidate_or_model_source_change':False,'reserved_outputs':0,
        'independent_read_only_review':{'agent':'exact_dynamics','status':'PASS',
             'scope':'Independently rehashed88dependencies/24renderprovenancefiles, counted16WAVs/eightmanifests, verifiedparameters/events/warmup/block, allpositivezero8sprefixes/identical22ssuffixes, and all16historymax/RMScomparisons. C0live25344000channel samples uint32-equal.',
             'limitation':'Declared history-intervention interpretation retained; Color/control state during silence remains unobserved. No writes or renders.'}})
    excluded = {'MANIFEST.json','MANIFEST.sha256','SELECTED-TEXT-MANIFEST.json','SELECTED-TEXT-MANIFEST.sha256'}
    files = {str(path.relative_to(study.OUT)):{'sha256':study.original.sha(path),'bytes':path.stat().st_size}
             for path in sorted(study.OUT.rglob('*')) if path.is_file() and not path.is_symlink() and '__pycache__' not in path.parts and path.name not in excluded}
    study.dump(study.OUT/'MANIFEST.json',{'scope':'Complete immutable local evidence; manifests/digests, selective supplement and Python caches excluded. No reserved output or selected target law.',
               'files':files,'file_count':len(files),'total_bytes':sum(row['bytes'] for row in files.values())})
    manifest_hash = study.original.sha(study.OUT/'MANIFEST.json')
    (study.OUT/'MANIFEST.sha256').write_text(manifest_hash+'  MANIFEST.json\n')
    files = {}
    for path in sorted(study.OUT.rglob('*')):
        if not path.is_file() or path.is_symlink() or '__pycache__' in path.parts or path.name.startswith('SELECTED-TEXT-MANIFEST'):
            continue
        if path.suffix not in {'.py','.md','.json','.csv','.log','.sha256','.txt','.h','.cpp','.patch'}:
            continue
        path.read_text(encoding='utf-8')
        files[str(path.relative_to(study.OUT))] = {'sha256':study.original.sha(path),'bytes':path.stat().st_size}
    study.dump(study.OUT/'SELECTED-TEXT-MANIFEST.json',{'scope':'Selective text/source/report/log/JSON checkpoint; audio/native arrays stay local. Binary-inclusive hash manifest remains included.',
               'base_full_manifest_sha256':manifest_hash,'files':files,'file_count':len(files),'total_bytes':sum(row['bytes'] for row in files.values())})
    selected_hash = study.original.sha(study.OUT/'SELECTED-TEXT-MANIFEST.json')
    (study.OUT/'SELECTED-TEXT-MANIFEST.sha256').write_text(selected_hash+'  SELECTED-TEXT-MANIFEST.json\n')
    print(json.dumps({'actual_outputs':16,'reserved_outputs':0,'manifest_sha256':manifest_hash,
                      'selected_text_manifest_sha256':selected_hash,'selected_files':len(files)}))


if __name__=='__main__':
    main()
