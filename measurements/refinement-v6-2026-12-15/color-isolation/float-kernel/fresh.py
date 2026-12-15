#!/usr/bin/env python3
"""Freeze all exact search ties, then validate on new sustained waveforms."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

sys.dont_write_bytecode=True
import numpy as np
from scipy.io import wavfile
from scipy.signal import chirp

OUT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('local_kernel_recovery',OUT/'run.py');core=importlib.util.module_from_spec(spec);spec.loader.exec_module(core)
PREV=core.PREV
ROOT=core.ROOT
HOST=ROOT/'build-mac/FatstackRender_artefacts/Release/FatstackRender'
REFERENCE=Path('/Library/Audio/Plug-Ins/VST3/SausageFattener.vst3')
RATE=96000
FRAMES=424421
SEED=2026121573


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.write_text(json.dumps(d,indent=2,allow_nan=False)+'\n')
def same_map(a,b):return set(a)==set(b) and all(np.float32(a[k]).view(np.uint32)==np.float32(b[k]).view(np.uint32) for k in a)


def lock_models():
    core.check()
    if (OUT/'VALIDATION-MODEL-LOCK.json').exists():raise FileExistsError('Already frozen')
    initial=json.loads((OUT/'MODEL-LOCK.json').read_text());results=json.loads((OUT/'search-results.json').read_text());sets=json.loads((OUT/'NEIGHBORHOOD.json').read_text())
    models={}
    for endpoint,report in results['endpoints'].items():
        best=report['selected']
        tied=[sets[endpoint][s['id']] for s in report['scores'] if s['max_error']==best['odd_max_error'] and s['rms_error']==best['odd_rms_error']]
        assert len(tied)==best['max_and_rms_ties']
        models[endpoint]=[{**c,'model':'candidate_'+str(c['id'])} for c in tied]
        models[endpoint].append({'model':'identity','coefficients':[1.,0.,0.,0.,0.],'bits':[1065353216,0,0,0,0]})
    write(OUT/'VALIDATION-MODEL-LOCK.json',{'scope':'All max-and-RMS tied declared float candidates plus fixed identity control; frozen before new audio. Initial lexicographic winner lock retained unchanged.',
        'initial_model_lock_sha256':sha(OUT/'MODEL-LOCK.json'),'source_sha256':sha(Path(__file__)),'kernel_sha256':sha(OUT/'kernel.cpp'),
        'library_sha256':sha(OUT/'kernel.dylib'),'models':models,'seed':SEED,
        'prediction_modes':['Zero state/literal input/no injected forcing','Fixed training-zero additive diagnostic, not an exact forcing law'],
        'fresh_waveforms':'Full16384-sample sustained nonzero seeded noise+multisine,chirp+DC,binarymultilevel signals; no endpoint trimming or gain fit. Matchedzero traces retained in full.',
        'exactness_scope':'Even complete excited-wave equality establishes this conditional kernel/coefficients only. Zero-history forcing and untested controls/rates remain separate.'})
    print('Frozen tied candidates:',{k:[c['model'] for c in v if c['model']!='identity'] for k,v in models.items()})


def prepare():
    core.check();lock=json.loads((OUT/'VALIDATION-MODEL-LOCK.json').read_text());assert sha(Path(__file__))==lock['source_sha256']
    folder=OUT/'fresh-input';folder.mkdir();rng=np.random.default_rng(SEED);n=core.N;t=np.arange(n)/RATE
    for family in ['continuous_noise','chirp_dc','binary_levels','zero']:
        # Reuse only the known guard/control history, never previous left audio.
        _,base=wavfile.read(PREV/'input'/'zero.wav');x=base.copy()
        for onset in [240000,408000]:
            y=np.zeros(n)
            if family=='continuous_noise':
                y=rng.standard_normal(n)
                for frequency in [29.3,143.7,1201.9,6731.3]:y+=.63*np.sin(2*np.pi*frequency*t+rng.uniform(0,2*np.pi))
                y*=2.**-18/np.max(abs(y))
                y[y==0]=2.**-30
            elif family=='chirp_dc':
                y=chirp(t,23.1,t[-1],.471*RATE,method='logarithmic',phi=float(rng.uniform(0,360)))+.173
                y*=2.**-18/np.max(abs(y));y[y==0]=2.**-30
            elif family=='binary_levels':
                levels=np.array([2.**-18,-2.**-19,2.**-20,-2.**-18,2.**-19]);boundaries=[0,1009,2711,5003,9199,n]
                for a,b,v in zip(boundaries[:-1],boundaries[1:],levels):y[a:b]=v
            x[onset:onset+n,0]=y.astype(np.float32)
        wavfile.write(folder/f'{family}.wav',RATE,x)
    write(OUT/'fresh-frozen-before.json',{'validation_model_lock_sha256':sha(OUT/'VALIDATION-MODEL-LOCK.json'),
        'source_sha256':sha(Path(__file__)),'plan_sha256':sha(PREV/'plan.json'),'host_sha256':sha(HOST),
        'reference_binary_sha256':sha(REFERENCE/'Contents/MacOS/SausageFattener'),
        'inputs':{p.name:sha(p) for p in folder.glob('*.wav')}})
    print('New seed1573 waveforms generated after model/tie freeze.')


def check():
    core.check();d=json.loads((OUT/'fresh-frozen-before.json').read_text())
    assert sha(OUT/'VALIDATION-MODEL-LOCK.json')==d['validation_model_lock_sha256']
    assert sha(Path(__file__))==d['source_sha256'] and sha(PREV/'plan.json')==d['plan_sha256']
    assert sha(HOST)==d['host_sha256'] and sha(REFERENCE/'Contents/MacOS/SausageFattener')==d['reference_binary_sha256']
    for name,h in d['inputs'].items():assert sha(OUT/'fresh-input'/name)==h,name
    return d


def render():
    check();dest=OUT/'fresh-reference'
    if dest.exists():raise FileExistsError(dest)
    with (OUT/'fresh-render.log').open('w') as log:
        subprocess.run([str(HOST),'--plugin',str(REFERENCE),'--input',str(OUT/'fresh-input'),'--output',str(dest),
            '--plan',str(PREV/'plan.json'),'--sample-rate','96000','--block-size','128'],check=True,stdout=log,stderr=subprocess.STDOUT)
    check()


def read(case,name,onset):
    folder=OUT/'fresh-reference'/case;meta=json.loads((folder/'manifest.json').read_text());plan=json.loads((PREV/'plan.json').read_text())
    expected=next(c for c in plan['cases'] if c['name']==case)
    assert same_map(meta['normalized_parameters'],expected['parameters']) and len(meta['automation_events'])==len(expected['events'])
    for a,b in zip(meta['automation_events'],expected['events']):assert a['frame']==b['frame'] and same_map(a['parameters'],b['parameters'])
    assert meta['sample_rate']==RATE and meta['buffer_size']==128 and meta['warmup_cycles']==0
    sr,x=wavfile.read(folder/(name+'.wav'));assert sr==RATE and x.dtype==np.float32 and x.shape==(FRAMES,2) and np.isfinite(x).all()
    return x[onset:onset+core.N]


def analyze():
    before=check();lock=json.loads((OUT/'VALIDATION-MODEL-LOCK.json').read_text());lib=core.library();rows=[];gates=[]
    for endpoint,(onset,prefix) in core.ENDPOINTS.items():
        qzero=read(prefix+'quarter','zero',onset);ezero=read(prefix+'eighth','zero',onset)
        for family in ['continuous_noise','chirp_dc','binary_levels','zero']:
            _,x=wavfile.read(OUT/'fresh-input'/(family+'.wav'));left=x[onset:onset+core.N,0]
            actual={case:read(prefix+case,family,onset) for case in ['quarter','eighth']}
            scalar=(actual['quarter'][:,0].astype(float)-qzero[:,0])*4-(actual['eighth'][:,0].astype(float)-ezero[:,0])*8
            gates.append({'endpoint':endpoint,'probe':family,'right_exact_power2':bool(np.array_equal(actual['quarter'][:,1].view(np.uint32),(2*actual['eighth'][:,1]).view(np.uint32))),
                'quarter_output_below_boundary':bool(np.max(abs(actual['quarter']))<float.fromhex('0x1.4f8bp-17')),
                'left_scalar_max_error':float(np.max(abs(scalar))),'left_scalar_pass_2e_minus17':bool(np.max(abs(scalar))<=2e-17)})
            for model in lock['models'][endpoint]:
                signal=core.render_signal(lib,left,model['coefficients'])
                for case,gain in [('quarter',.25),('eighth',.125)]:
                    training_zero=core.read(endpoint,case,'zero').astype(float)
                    for mode,bias in [('zero_state_no_forcing',0.),('fixed_training_zero_additive_diagnostic',training_zero)]:
                        predicted=(gain*signal.astype(float)+bias).astype(np.float32);target=actual[case][:,0];e=predicted.astype(float)-target.astype(float)
                        rows.append({'endpoint':endpoint,'probe':family,'model':model['model'],'scalar':case,'mode':mode,
                            'max_error':float(np.max(abs(e))),'rms_error':float(np.sqrt(np.mean(e*e))),
                            'input_normalized_max_error':float(np.max(abs(e))/(gain*float(np.max(abs(left))))) if np.any(left) else None,
                            'audio_bits_equal':bool(np.array_equal(predicted.view(np.uint32),target.view(np.uint32))),
                            'equal_audio_samples':int(np.count_nonzero(predicted.view(np.uint32)==target.view(np.uint32))),'samples':core.N})
    all_gates=all(g['right_exact_power2'] and g['quarter_output_below_boundary'] and g['left_scalar_pass_2e_minus17'] for g in gates)
    write(OUT/'fresh-results.json',{'scope':'NEW seed1573 sustained waveforms; every frozen tied hypothesis and identity retained, full raw endpoint windows and matchedzero controls. No refit or arbitrary gain/bias adjustment.',
        'all_gate_scalar_checks_pass':all_gates,'gate_checks':gates,'rows':rows})
    assert check()==before
    write(OUT/'fresh-frozen-after.json',{**before,'models_unchanged':True,'results_sha256':sha(OUT/'fresh-results.json'),
        'reference_outputs':{str(p.relative_to(OUT)):sha(p) for p in (OUT/'fresh-reference').rglob('*') if p.is_file()}})
    print('Fresh gate/scalar checks:',all_gates,'rawrows:',len(rows))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('command',choices=['lock_models','prepare','render','analyze']);a=p.parse_args();globals()[a.command]()
