#!/usr/bin/env python3
"""Independent read-only source/evidence checks; writes only this review result."""
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.io import wavfile

OUT=Path(__file__).resolve().parent
V6=OUT.parent
FRESH=V6/'unseen-full-plugin'
ROOT=V6.parents[1]


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def f(bits):return np.array(bits,np.uint32).view(np.float32)
def strip_comments(text):return ''.join(line for line in text.splitlines(True) if not line.lstrip().startswith('//'))


candidate=OUT/'Fatstack-v026.cpp';parent=V6/'hp-pair-own-wake/hp_pair_own_public_gain.cpp'
assert sha(candidate)=='c6f67baa4009195b02f52ef749c23173df394e5e8076b35b53e7954ca5ac9167'
assert strip_comments(candidate.read_text())==strip_comments(parent.read_text().replace('info.version = 205;','info.version = 206;'))
stability=json.loads((OUT/'STABILITY.json').read_text());lookup={(r['stage'],r['rate'],r.get('phase',0)):r for r in stability['rows']};checked=[]
for stage,db,da1,da2 in [(0,0x3cff7183,0xbdfe5e50,np.float32(.00052487850189208984375)),(1,0x3cff2c09,0xbdfe3b7e,np.float32(.000458776950836181640625))]:
    b,a1,a2=f(0x38529c89),f(0x3ffd47f6),f(0x3f7a9d15)
    for phase in range(33):
        checked.append((stage,44100,phase,float(a1),float(a2)))
        b=np.float32(b+f(db));a1=np.float32(a1+f(da1));a2=np.float32(a2+da2)
for stage,rate,a1,a2 in [(0,48000,0xbfff7ffc,0x3f7f006c),(1,48000,0xbfff4000,0x3f7e8101),(0,96000,0xbfffbffd,0x3f7f8016),(1,96000,0xbfff9ffc,0x3f7f4039)]:
    checked.append((stage,rate,0,float(f(a1)),float(f(a2))))
pole_max=0.;margin_min=10.
for stage,rate,phase,a1,a2 in checked:
    row=lookup[stage,rate,phase];assert row['a1']==a1 and row['a2']==a2
    assert row['dc_margin']==1+a1+a2 and row['nyquist_margin']==1-a1+a2
    margin=min(1+a1+a2,1-a1+a2,1-abs(a2));assert margin>0
    radius=float(max(abs(np.roots([1,a1,a2]))));assert radius<1
    if 'maximum_pole_radius' in row:assert abs(radius-row['maximum_pole_radius'])<1e-12
    pole_max=max(pole_max,radius);margin_min=min(margin_min,margin)
pin=json.loads((FRESH/'FROZEN-BEFORE.json').read_text())
for path,digest in pin['files'].items():assert sha(path)==digest,path
assert pin['candidate_source_sha256']==sha(candidate)
assert json.loads((OUT/'MODEL-LOCK.json').read_text())==json.loads((FRESH/'CANDIDATE-MODEL-LOCK.json').read_text())
native=json.loads((FRESH/'NATIVE-PROVENANCE.json').read_text());reference=json.loads((FRESH/'REFERENCE-PROVENANCE.json').read_text())
assert native['frozen_before_sha256']==reference['frozen_before_sha256']==sha(FRESH/'FROZEN-BEFORE.json')
for run in reference['runs']:
    for path,digest in run['outputs'].items():assert sha(FRESH/path)==digest,path
records={(r['model'],r['suite'],r['rate'],r['block'],r['case'],r['probe']):r for r in native['records']}
results=json.loads((FRESH/'RESULTS.json').read_text())
for row in results['rows']:
    target=FRESH/f'reference-{row["suite"]}-{row["rate"]}-b{row["block"]}'/row['case']/row['probe']
    sr,y=wavfile.read(target);assert sr==row['rate'] and y.dtype==np.float32 and y.ndim==2 and y.shape[1]==2 and np.isfinite(y).all()
    for role in ['baseline','candidate']:
        record=records[role,row['suite'],row['rate'],row['block'],row['case'],row['probe']]
        path=FRESH/record['file'];assert sha(path)==record['sha256']
        rr,z=wavfile.read(path);assert rr==sr and z.dtype==np.float32 and z.shape==y.shape and np.isfinite(z).all()
        assert hashlib.sha256(z.tobytes()).hexdigest()==record['audio_sha256']
        error=z.astype(float)-y.astype(float);maximum=float(np.max(abs(error)));rms=float(np.sqrt(np.mean(error*error)))
        assert maximum==row[role]['max_abs_error'] and rms==row[role]['rmse']
        assert (maximum<=1e-6)==row[role]['passes_1e_minus6']
        assert int(np.count_nonzero(abs(error)>1e-6))==row[role]['samples_over_tolerance']
audio=[r for r in results['rows'] if r['role']=='audio'];silence=[r for r in results['rows'] if r['role']=='silence']
rate_summary=[]
for rate in [44100,48000,96000]:
    rr=[r for r in audio if r['rate']==rate]
    rate_summary.append({'rate':rate,'cases':len(rr),
        'baseline_mean_rmse':float(np.mean([r['baseline']['rmse'] for r in rr])),
        'candidate_mean_rmse':float(np.mean([r['candidate']['rmse'] for r in rr])),
        'baseline_worst':max(r['baseline']['max_abs_error'] for r in rr),
        'candidate_worst':max(r['candidate']['max_abs_error'] for r in rr)})
accepted=all(r['candidate_mean_rmse']<r['baseline_mean_rmse'] for r in rate_summary) and max(r['candidate']['max_abs_error'] for r in audio)<=max(r['baseline']['max_abs_error'] for r in audio)
assert accepted==results['acceptance_pass']
strict=[r for r in audio if r['rms_regressed'] or r['max_regressed']];assert len(strict)==len(results['strict_regressions'])
old=json.loads((V6/'hp-pair-own-wake/results.json').read_text());oldcandidate=[r for r in old['rows']['hp_pair_own_public_gain'] if not r['silence']];oldbaseline=[r for r in old['rows']['baseline'] if not r['silence']]
old_metrics={}
for cohort in ['all','matrix']:
    a=[r for r in oldbaseline if cohort=='all' or r['cohort']==cohort];b=[r for r in oldcandidate if cohort=='all' or r['cohort']==cohort]
    old_metrics[cohort]={'audio_cases':len(a),'baseline_mean_rmse':float(np.mean([r['raw']['rmse'] for r in a])),
        'candidate_mean_rmse':float(np.mean([r['raw']['rmse'] for r in b])),
        'candidate_passes_1e_6':sum(r['raw']['passes_1e_minus6'] for r in b)}
report={'scope':'Independent source/provenance/stability/full saved-waveform metric review; no candidate/root edits or new rendering.',
    'candidate_sha256':sha(candidate),'parent_only_version_comments':True,'current_staging_source_sha256':sha(ROOT/'plugins/Fatstack/src/Fatstack.cpp'),
    'stability_rows_recomputed':len(checked),'minimum_Jury_margin':margin_min,'maximum_pole_radius':pole_max,
    'stability_scope':'Actual static denominators and each33-step startup snapshot only; no general time-varying induced-gain theorem.',
    'fresh_frozen_dependencies_checked':len(pin['files']),'fresh_reference_wavs_checked':sum(len(r['outputs']) for r in reference['runs']),
    'fresh_native_wavs_hashes_and_full_metrics_checked':len(native['records']),'fresh_audio_cases':len(audio),'fresh_silence_controls':len(silence),
    'revised_pre_render_criterion_recomputed_pass':accepted,'fresh_per_rate':rate_summary,'fresh_strict_case_regressions':len(strict),
    'fresh_RMS_improved':sum(r['rms_improved'] for r in audio),'fresh_RMS_regressed':sum(r['rms_regressed'] for r in audio),
    'fresh_max_improved':sum(r['max_improved'] for r in audio),'fresh_max_regressed':sum(r['max_regressed'] for r in audio),
    'old_report_row_metrics_recomputed':old_metrics,'not_exact_whole_plugin':True,
    'review_source_sha256':sha(Path(__file__))}
(OUT/'INDEPENDENT-REVIEW.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
print('PASS: source lineage,70 stability rows,58 locked dependencies,243 reference+486 native WAVs/full metrics; fresh strict regressions',len(strict))
