#!/usr/bin/env python3
"""Gate/order preflight for attempted direct Color isolation; no coefficient fit."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

import numpy as np
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
HOST = ROOT/'build-mac/FatstackRender_artefacts/Release/FatstackRender'
REFERENCE = Path('/Library/Audio/Plug-Ins/VST3/SausageFattener.vst3')
RATE = 96000
THRESHOLD = float.fromhex('0x1.4f8bp-17')


def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p, d): p.write_text(json.dumps(d, indent=2, allow_nan=False)+'\n')


def prepare():
    if (OUT/'PREFLIGHT.json').exists(): raise FileExistsError('Preflight frozen')
    public = json.loads((OUT/'public-gain-search.json').read_text()); selected = {}
    for item in public['targets']:
        runs = []
        for hit in item['hits']:
            if not runs or hit['bits'] != runs[-1][-1]['bits']+1: runs.append([])
            runs[-1].append(hit)
        chosen = max(runs, key=len)
        selected[str(item['target'])] = {**chosen[(len(chosen)-1)//2], 'run_first': chosen[0]['bits'],
            'run_last': chosen[-1]['bits'], 'run_length': len(chosen), 'rule': 'Middle of first longest contiguous public-helper exact-output run; no reference audio selection.'}
    quarter, eighth = selected['0.25']['normalized'], selected['0.125']['normalized']
    cases = []
    for name, color, initial, final in [('C1_quarter',1.,quarter,quarter), ('C1_eighth',1.,eighth,eighth),
                                      ('C1_midpoint',1.,.5,.5), ('C1_late_quarter',1.,.5,quarter), ('C0_quarter',0.,quarter,quarter)]:
        cases.append({'name': name, 'parameters': {'0': 0., '1': color, '2': initial},
                      'events': [{'frame': 168000, 'parameters': {'2': final}}]})
    write(OUT/'plan-preflight.json', {'cases': cases})
    folder = OUT/'input-preflight'; folder.mkdir()
    frames = 432000+37; t = np.arange(frames)/RATE
    amplitude = np.where(t < .25, .03125, 9.8e-6)
    for name, frequency in [('HF6720', 6720.), ('LF40', 40.)]:
        x = np.zeros((frames,2),np.float32)
        x[:,1] = (amplitude*np.sin(2*np.pi*frequency*t+.37)).astype(np.float32)
        x[374400:412800,0] = np.ldexp(np.float32(1),-18)
        wavfile.write(folder/f'{name}.wav', RATE, x)
    write(OUT/'PREFLIGHT.json', {
        'scope': 'Stage-order/isolation gate before any direct Color coefficient attempt. Public reference audio only; no candidate/source changes or coefficient fit.',
        'rate': RATE, 'block': 128, 'warmup_cycles': 0, 'prime_end': 24000,
        'raw_guard_peak_requested': 9.8e-6, 'activity_boundary': THRESHOLD,
        'late_gain_event': 168000, 'check_window': [336000,432000],
        'dc_step': {'begin':374400,'end':412800,'amplitude':2.**-18,'settled_check':[379200,408000]},
        'selected_public_gain_bins': selected,
        'required_checks': [
            'C0/HF and C1/LF negative controls return raw input after timeout within2e-18.',
            'C1/quarter/HF remains colored/attenuated rather than returning raw, with final guard output below activity boundary.',
            'C1/midpoint/HF stays above activity boundary, providing the later-stage-active control.',
            'C1/quarter/HF equals exactly2*C1/eighth/HF on right samples in the late window.',
            'Late midpoint-to-quarter Gain converges to constant-quarter right output with identical audio bits.',
            'Late left DC response is within16 floatULP of input*quarter, rejecting HP DC removal and the known14ppm limiter normalization.'],
        'stop_rule': 'If any required check fails, do not proceed to claimed isolated coefficients. Preserve all observations and report failed isolation.'})
    dependencies = [Path(__file__), OUT/'public-gain-search.cpp', OUT/'public-gain-search.json', OUT/'PREFLIGHT.json', OUT/'plan-preflight.json',
                    ROOT/'plugins/Fatstack/src/Fatstack.cpp', ROOT/'plugins/Fatstack/src/FastApproxMath.h', HOST,
                    REFERENCE/'Contents/MacOS/SausageFattener', *folder.glob('*.wav')]
    write(OUT/'preflight-frozen-before.json', {'files': {str(p):sha(p) for p in dependencies}})
    print('Frozen preflight', selected)


def check():
    d=json.loads((OUT/'preflight-frozen-before.json').read_text())
    for name,h in d['files'].items(): assert sha(Path(name))==h,name
    return d


def render():
    check(); dest=OUT/'reference-preflight'
    if dest.exists(): raise FileExistsError(dest)
    with (OUT/'render-preflight.log').open('w') as log:
        subprocess.run([str(HOST),'--plugin',str(REFERENCE),'--input',str(OUT/'input-preflight'), '--output',str(dest),
            '--plan',str(OUT/'plan-preflight.json'),'--sample-rate',str(RATE),'--block-size','128'],check=True,stdout=log,stderr=subprocess.STDOUT)
    check()


def analyze():
    before=check(); arrays={}; rows=[]
    plan=json.loads((OUT/'plan-preflight.json').read_text())
    for case in plan['cases']:
        folder=OUT/'reference-preflight'/case['name'];meta=json.loads((folder/'manifest.json').read_text())
        def same_float_map(actual,expected):
            return set(actual)==set(expected) and all(np.float32(actual[k]).view(np.uint32)==np.float32(expected[k]).view(np.uint32) for k in expected)
        assert same_float_map(meta['normalized_parameters'],case['parameters'])
        assert len(meta['automation_events'])==len(case['events'])
        for actual,expected in zip(meta['automation_events'],case['events']):
            assert actual['frame']==expected['frame'] and same_float_map(actual['parameters'],expected['parameters'])
        assert meta['sample_rate']==RATE and meta['buffer_size']==128 and meta['warmup_cycles']==0
        for probe in ['HF6720','LF40']:
            sr,y=wavfile.read(folder/f'{probe}.wav');ir,x=wavfile.read(OUT/'input-preflight'/f'{probe}.wav')
            assert sr==ir==RATE and y.dtype==np.float32 and y.shape==x.shape and np.isfinite(y).all()
            arrays[case['name'],probe]=y
            for name,a,b in [('early_guard',48000,96000),('before_late_gain',144000,163200),('after_late_gain',192000,240000),('late',336000,432000)]:
                v=y[a:b].astype(float);u=x[a:b].astype(float)
                row={'case':case['name'],'probe':probe,'window':name,'begin':a,'end':b,
                    'right_peak':float(np.max(abs(v[:,1]))),'right_rms_ratio':float(np.linalg.norm(v[:,1])/np.linalg.norm(u[:,1])),
                    'raw_identity_max':float(np.max(abs(v-u)))}
                rows.append(row)
    def identity(case,probe):return next(r for r in rows if r['case']==case and r['probe']==probe and r['window']=='late')['raw_identity_max']<=2e-18
    a,b=336000,432000
    q=arrays['C1_quarter','HF6720'];e=arrays['C1_eighth','HF6720'];late=arrays['C1_late_quarter','HF6720'];mid=arrays['C1_midpoint','HF6720']
    expected=np.float32(2.**-20);dc=q[379200:408000,0].astype(float);ulp=float(np.spacing(expected))
    checks={
        'C0_HF_raw_identity':identity('C0_quarter','HF6720'),
        'C1_LF_raw_identity':identity('C1_quarter','LF40'),
        'C1_quarter_HF_not_raw':next(r for r in rows if r['case']=='C1_quarter' and r['probe']=='HF6720' and r['window']=='late')['raw_identity_max']>5e-7,
        'C1_quarter_HF_output_below_boundary':bool(np.max(abs(q[a:b,1]))<THRESHOLD),
        'C1_midpoint_HF_output_above_boundary':bool(np.max(abs(mid[a:b,1]))>THRESHOLD),
        'quarter_eighth_exact_power2':bool(np.array_equal(q[a:b,1].view(np.uint32),(2*e[a:b,1]).view(np.uint32))),
        'late_gain_converges_audio_bits':bool(np.array_equal(q[a:b,1].view(np.uint32),late[a:b,1].view(np.uint32))),
        'left_DC_quarter_within16ULP':bool(np.max(abs(dc-float(expected)))<=16*ulp)}
    summary={'scope':'Frozen gate/order preflight; no coefficient inference or direct-Color claim.', 'checks':checks,
        'all_required_pass':all(checks.values()),'rows':rows,
        'quarter_DC':{'expected':float(expected),'float_ulp':ulp,'minimum':float(np.min(dc)),'maximum':float(np.max(dc)),
                      'max_abs_error':float(np.max(abs(dc-float(expected)))),'max_error_ULP':float(np.max(abs(dc-float(expected)))/ulp)},
        'quarter_eighth_max_error':float(np.max(abs(q[a:b,1].astype(float)-2*e[a:b,1].astype(float)))),
        'late_gain_max_error':float(np.max(abs(q[a:b,1].astype(float)-late[a:b,1].astype(float))))}
    write(OUT/'preflight-results.json',summary);assert check()==before
    write(OUT/'preflight-frozen-after.json',{**before,'dependencies_unchanged':True,
        'results_sha256':sha(OUT/'preflight-results.json'),
        'outputs':{str(p.relative_to(OUT)):sha(p) for p in (OUT/'reference-preflight').rglob('*') if p.is_file()}})
    print(json.dumps(summary,indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('command',choices=['prepare','render','analyze']);a=p.parse_args();globals()[a.command]()
