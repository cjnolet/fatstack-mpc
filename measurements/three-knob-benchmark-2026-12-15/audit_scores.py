#!/usr/bin/env python3
"""Read-only independent recalculation of retained WAV scores and hashes.

Does not import the benchmark runner, load plugins, or change frozen evidence.
The audit receipt is a separate, exclusively created output.
"""
import hashlib
import json
from pathlib import Path
import time

import numpy as np
from scipy.io import wavfile

BASE = Path(__file__).resolve().parent
result = json.loads((BASE/'RESULTS.json').read_text())
hashes = json.loads((BASE/'OUTPUT-HASHES.json').read_text())
def digest(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as stream:
        while block:=stream.read(1024*1024):h.update(block)
    return h.hexdigest()

actual_count=0
main_counts={name:{'recordings':0,'peak_passes':0,'numeric_gate_passes':0,'bitwise_exact':0,'worst_peak_FS':0.}
             for name in ['grid','holdout','automation']}
worst=[]
start=time.monotonic()
for r in result['records']:
    paths={role:BASE/'renders'/role/r['key']/r['case']/'probe.wav' for role in ['fatstack','reference']}
    data={}
    for role,p in paths.items():
        assert digest(p)==hashes[str(p)]
        rate,x=wavfile.read(p)
        assert rate==r['rate'] and x.dtype==np.float32 and x.shape[1]==2 and np.isfinite(x).all()
        data[role]=x
        actual_count+=1
    assert data['fatstack'].shape==data['reference'].shape
    difference=data['fatstack'].astype(np.float64).reshape(-1)-data['reference'].astype(np.float64).reshape(-1)
    # Chunked dot products deliberately use a different reduction path from
    # the runner's whole-array np.mean(difference*difference).
    energy=sum(float(np.dot(chunk,chunk)) for chunk in np.array_split(difference,17))
    rms=float(np.sqrt(energy/difference.size))
    reference=data['reference'].astype(np.float64).reshape(-1)
    reference_energy=sum(float(np.dot(chunk,chunk)) for chunk in np.array_split(reference,17))
    ref_rms=float(np.sqrt(reference_energy/reference.size))
    peak=max(abs(float(difference.min())),abs(float(difference.max())))
    exact=np.array_equal(data['fatstack'].view(np.uint32),data['reference'].view(np.uint32))
    equal=int(np.sum(data['fatstack'].view(np.uint32)==data['reference'].view(np.uint32)))
    idx=int(np.argmax(abs(difference)))
    stored=r['metrics']
    assert peak==stored['peak_FS']
    assert np.isclose(rms,stored['rms_FS'],rtol=2e-12,atol=1e-28),(r['key'],r['case'],rms,stored['rms_FS'])
    assert np.isclose(ref_rms,stored['reference_rms_FS'],rtol=2e-12,atol=1e-28)
    assert exact==stored['bitwise_exact'] and equal==stored['equal_words']
    assert [idx//2,idx%2]==stored['peak_at_frame_channel']
    peak_pass=peak<=1e-6
    combined=peak_pass and (rms==0 or (ref_rms>0 and rms/ref_rms<=1e-5))
    assert peak_pass==stored['peak_pass'] and combined==stored['numeric_gate_pass']
    if r['kind']=='main':
        s=main_counts[r['family']]
        s['recordings']+=1;s['peak_passes']+=peak_pass;s['numeric_gate_passes']+=combined;s['bitwise_exact']+=exact
        s['worst_peak_FS']=max(s['worst_peak_FS'],peak)
        worst.append({'job':r['key'],'case':r['case'],'peak_FS':peak,'frame':idx//2,'channel':idx%2,
                      'seconds_from_live_onset':(idx//2-r['prefix'])/r['rate'],
                      'fatstack_value':float(data['fatstack'].reshape(-1)[idx]),
                      'reference_value':float(data['reference'].reshape(-1)[idx]),
                      'rms_FS':rms,'relative_rms_db':stored['relative_rms_db']})
for group,values in main_counts.items():
    for key,value in values.items():assert result['summary']['families'][group][key]==value,(group,key)
assert actual_count==len(hashes)==2100
assert sum(s['recordings'] for s in main_counts.values())==978
assert sum(s['peak_passes'] for s in main_counts.values())==84
assert sum(s['numeric_gate_passes'] for s in main_counts.values())==79
# Recompute every repeat-versus-original control using raw retained words.
for r in result['repeatability']:
    base=f"r{r['rate']}-{r['history']}"
    _,a=wavfile.read(BASE/'renders'/r['role']/f'repeat-{base}'/r['case']/'probe.wav')
    _,b=wavfile.read(BASE/'renders'/r['role']/f'main-{base}'/r['case']/'probe.wav')
    assert np.array_equal(a.view(np.uint32),b.view(np.uint32)) and r['metrics']['bitwise_exact']
receipt={'status':'PASS','audit_script_sha256':digest(__file__),'results_sha256':digest(BASE/'RESULTS.json'),
         'all_actual_WAV_hashes_rechecked':actual_count,'all_paired_primary_and_control_metrics_recomputed':len(result['records']),
         'repeatability_raw_word_checks':len(result['repeatability']),'primary_families':main_counts,
         'ten_largest_primary_peaks':sorted(worst,key=lambda x:x['peak_FS'],reverse=True)[:10],
         'seconds':time.monotonic()-start,'audit_scope':'Independent scoring/hash/control audit; no plugin rerender, source changes or acceptance changes.'}
with (BASE/'SCORE-AUDIT.json').open('x') as stream:json.dump(receipt,stream,indent=2,allow_nan=False)
print(json.dumps(receipt,indent=2))
