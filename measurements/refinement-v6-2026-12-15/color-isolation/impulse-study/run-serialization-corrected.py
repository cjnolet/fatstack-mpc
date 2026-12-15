#!/usr/bin/env python3
"""New declared direct Color-response study, preserving failed DC-unity preflight."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

import numpy as np
from scipy.io import wavfile
from scipy.signal import lfilter

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[3]
PARENT = OUT.parent
HOST = ROOT/'build-mac/FatstackRender_artefacts/Release/FatstackRender'
REFERENCE = Path('/Library/Audio/Plug-Ins/VST3/SausageFattener.vst3')
RATE = 96000
STEP = 384000
ONSETS = {'C1': 240000, 'C004': 408000, 'C0': 408000}
TAIL = 16384
FRAMES = ONSETS['C004']+TAIL+37
BOUNDARY = float.fromhex('0x1.4f8bp-17')
FRESH_SEED = 2026121567


def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p, x): p.write_text(json.dumps(x, indent=2, allow_nan=False)+'\n')
def same_map(a, b):
    return set(a)==set(b) and all(np.float32(a[k]).view(np.uint32)==np.float32(b[k]).view(np.uint32) for k in a)


def make_plan():
    selected=json.loads((PARENT/'PREFLIGHT.json').read_text())['selected_public_gain_bins']
    return {'cases':[{'name':prefix+name,'parameters':{'0':0.,'1':1.,'2':selected[str(gain)]['normalized']},
        'events':[{'frame':168000,'parameters':{'2':selected[str(gain)]['normalized']}},
                  {'frame':STEP,'parameters':{'1':color}}]} for prefix,color in [('',.04),('C0_',0.)]
        for name,gain in [('quarter',.25),('eighth',.125)]]}


def case_for(endpoint, scalar): return ('C0_' if endpoint=='C0' else '')+scalar


def guard():
    t=np.arange(FRAMES)/RATE;freq=np.where(np.arange(FRAMES)<STEP,6720.,40.)
    amplitude=np.where(t<.25,.03125,9.8e-6)
    x=np.zeros((FRAMES,2),np.float32)
    x[:,1]=(amplitude*np.sin(2*np.pi*freq*t+.37)).astype(np.float32)
    return x


def prepare():
    if (OUT/'DECLARATION.json').exists():raise FileExistsError('Frozen declaration exists')
    preflight=json.loads((PARENT/'preflight-results.json').read_text())
    assert sum(preflight['checks'].values())==7 and not preflight['checks']['left_DC_quarter_within16ULP']
    folder=OUT/'input';folder.mkdir()
    probes={'zero':(0.,0),'positive_full':(2.**-17,1),'negative_full':(-2.**-17,-1),
            'positive_half':(2.**-18,1),'negative_half':(-2.**-18,-1)}
    for name,(amplitude,_) in probes.items():
        x=guard()
        for onset in set(ONSETS.values()):x[onset,0]=amplitude
        wavfile.write(folder/f'{name}.wav',RATE,x)
    write(OUT/'plan.json',make_plan())
    write(OUT/'DECLARATION.json',{
        'scope':'New direct Color-response identification at96k. No C0 proxy, output-gain fit, endpoint lookup or production changes. Failed DC-unity preflight preserved.',
        'rate':RATE,'block':128,'warmup_cycles':0,'onsets':ONSETS,'tail_frames':TAIL,'Color_step':STEP,
        'C004_response_ends_seconds_after_step':(ONSETS['C004']+TAIL-STEP)/RATE,
        'probes':{name:v[0] for name,v in probes.items()},
        'gate_criteria':[
            'Retain the seven successful frozen preflight gate/order/scalar checks. Do not require Color DC unity.',
            'Quarter and eighth right-output samples are exact power2 in both measurement windows.',
            'Quarter left/right output peaks stay below activity boundary in both measurement windows, leaving downstream quiet stages asleep.',
            'Direct left pulse-minus-zero responses, rescaled by known4/8, agree within2e-17 FS; preserve raw scaling errors and every failure.',
            'All plans/events/rates/shapes and public-bin/source hashes remain frozen. Stop new extraction if gate/scalar criteria fail.'],
        'unresolved_hypothesis':'Shared5.364ppm C1 DC response may be finite-precision filter behavior or remaining common scalar. It must not be removed by a fitted gain.',
        'coefficient_recovery':{'training':'Quarter positive_full-minus-zero only; known input2^-17, output gain exactly.25 from public bins and causal ratio evidence.',
            'method':'Unweighted AR2 least-squares on normalized impulse tail: C1 samples3:256, C004 samples3:4096; b0 first feedthrough; b1,b2 direct first-three-sample identities. No separate gain fit.',
            'frozen_models':['Measured FIR first8192samples','Direct double-coefficient AR2 if strictly stable','Nearestfloat coefficients with double recurrence if strictly stable','Identity negative control'],
            'no_model_selection':'Carry every declared stable model to fresh validation; no endpoint/control/rate production lookup.'},
        'fresh_validation':{'seed':FRESH_SEED,'generate_only_after_model_lock':True,
            'waveforms':['New multisine+noise','New signed sparsebinary impulses','New multilevelbinary steps'],
            'primary':'Complete16384-sample left endpoint windows at original positions/levels for both known scalar settings; no fitting, normalization or alignment.',
            'exactness':'Report raw max/RMS, input-normalized residual, floatULP and exact audio bits. Raw1e-6 passes at these quiet levels are insufficient for exactness. No original-coefficient-bit claim without scalar agreement and exact new-waveform reproduction.'}})
    dependencies=[Path(__file__),OUT/'DECLARATION.json',OUT/'plan.json',PARENT/'PREFLIGHT.json',PARENT/'preflight-results.json',
        PARENT/'existing-DC-diagnostic.json',PARENT/'public-gain-search.json',ROOT/'plugins/Fatstack/src/Fatstack.cpp',
        ROOT/'plugins/Fatstack/src/FastApproxMath.h',HOST,REFERENCE/'Contents/MacOS/SausageFattener',*folder.glob('*.wav')]
    write(OUT/'frozen-before.json',{'files':{str(p):sha(p) for p in dependencies}})
    print('Frozen new study:5 pulse/zero inputs,2 scalar cases, no DC-unity condition.')


def check():
    d=json.loads((OUT/'frozen-before.json').read_text())
    for name,h in d['files'].items():assert sha(Path(name))==h,name
    return d


def render_folder(input_folder, output_folder, log_path):
    if output_folder.exists():raise FileExistsError(output_folder)
    with log_path.open('w') as log:
        subprocess.run([str(HOST),'--plugin',str(REFERENCE),'--input',str(input_folder),'--output',str(output_folder),
            '--plan',str(OUT/'plan.json'),'--sample-rate',str(RATE),'--block-size','128'],check=True,stdout=log,stderr=subprocess.STDOUT)


def render():
    check();render_folder(OUT/'input',OUT/'reference',OUT/'render.log');check()
    write(OUT/'render-hashes.json',{str(p.relative_to(OUT)):sha(p) for p in (OUT/'reference').rglob('*') if p.is_file()})


def read(folder,case,name):
    meta=json.loads((folder/case/'manifest.json').read_text());expected=next(c for c in make_plan()['cases'] if c['name']==case)
    assert same_map(meta['normalized_parameters'],expected['parameters'])
    assert len(meta['automation_events'])==len(expected['events'])
    for a,b in zip(meta['automation_events'],expected['events']):assert a['frame']==b['frame'] and same_map(a['parameters'],b['parameters'])
    assert meta['sample_rate']==RATE and meta['buffer_size']==128 and meta['warmup_cycles']==0
    sr,x=wavfile.read(folder/case/name);assert sr==RATE and x.dtype==np.float32 and x.shape==(FRAMES,2) and np.isfinite(x).all()
    return x


def stability(c):
    margins=[1+c[3]+c[4],1-c[3]+c[4],1-abs(c[4])]
    return {'strictly_stable':bool(min(margins)>0),'jury_margins':list(map(float,margins)),
            'max_pole_radius':float(max(abs(np.roots([1,c[3],c[4]]))))}


def identify():
    check()
    if (OUT/'MODEL-LOCK.json').exists():raise FileExistsError('No refit after model lock')
    arrays={(c['name'],p.stem):read(OUT/'reference',c['name'],p.name) for c in make_plan()['cases'] for p in (OUT/'input').glob('*.wav')}
    gates=[];models={};diagnostics=[]
    for endpoint,onset in ONSETS.items():
        qcase,ecase=case_for(endpoint,'quarter'),case_for(endpoint,'eighth')
        window=slice(onset,onset+TAIL);q0=arrays[qcase,'zero'][window,0].astype(float);e0=arrays[ecase,'zero'][window,0].astype(float)
        qright=arrays[qcase,'zero'][window,1];eright=arrays[ecase,'zero'][window,1]
        row={'endpoint':endpoint,'right_power2_audio_bits':bool(np.array_equal(qright.view(np.uint32),(2*eright).view(np.uint32))),
             'quarter_peak_below_boundary':True,'scalar_response_checks':[]}
        for probe in ['positive_full','negative_full','positive_half','negative_half']:
            q=arrays[qcase,probe][window].astype(float);e=arrays[ecase,probe][window].astype(float)
            difference=4*(q[:,0]-q0)-8*(e[:,0]-e0)
            row['quarter_peak_below_boundary'] &= bool(np.max(abs(q))<BOUNDARY)
            row['scalar_response_checks'].append({'probe':probe,'max_abs_difference':float(np.max(abs(difference))),
                'rms_difference':float(np.sqrt(np.mean(difference*difference))),'passes_2e_minus17':bool(np.max(abs(difference))<=2e-17)})
        row['all_pass']=row['right_power2_audio_bits'] and row['quarter_peak_below_boundary'] and all(r['passes_2e_minus17'] for r in row['scalar_response_checks'])
        gates.append(row)
    write(OUT/'gate-results.json',{'criteria':'New predeclared gate/scalar checks; DC unity deliberately excluded.','rows':gates,'all_pass':all(r['all_pass'] for r in gates)})
    if not all(r['all_pass'] for r in gates):print('STOP: new gate/scalar evidence fails');return
    for endpoint,onset in ONSETS.items():
        qcase=case_for(endpoint,'quarter')
        window=slice(onset,onset+TAIL);zero=arrays[qcase,'zero'][window,0].astype(float)
        response=4*(arrays[qcase,'positive_full'][window,0].astype(float)-zero)/(2.**-17)
        limit=256 if endpoint=='C1' else 4096
        design=np.column_stack((-response[2:limit-1],-response[1:limit-2]));target=response[3:limit]
        a,_,rank,singular=np.linalg.lstsq(design,target,rcond=None);a1,a2=a
        b0=response[0];b1=response[1]+a1*b0;b2=response[2]+a1*response[1]+a2*b0
        c=np.array([b0,b1,b2,a1,a2]);cf=c.astype(np.float32).astype(float)
        candidates=[{'model':'measured_FIR8192','response':response[:8192].tolist(),'stable_by_finite_support':True},
                    {'model':'identity','coefficients':[1.,0.,0.,0.,0.],'stability':stability([1.,0.,0.,0.,0.])}]
        for name,coefficients in [('direct_AR2_double',c),('nearestfloat_AR2_double',cf)]:
            candidates.append({'model':name,'coefficients':coefficients.tolist(),'stability':stability(coefficients),
                               'eligible_for_validation':stability(coefficients)['strictly_stable'] and int(rank)==2})
        models[endpoint]=candidates
        diagnostics.append({'endpoint':endpoint,'training_tail_begin':3,'training_tail_end':limit,'rank':int(rank),
            'design_condition_number':float(singular[0]/singular[-1]) if singular[-1]>0 else None,'direct_coefficients':c.tolist(),
            'direct_DC_gain':float((b0+b1+b2)/(1+a1+a2)) if 1+a1+a2!=0 else None,'feedthrough_b0':float(b0),
            'first16_direct_response':response[:16].tolist(),'stability':stability(c)})
    write(OUT/'direct-identification.json',{'scope':'Direct known-input/known-power2 response; no C0 proxy or fitted external gain. Endpoint-specific estimates are measurements, not a production lookup or exact bits.',
        'diagnostics':diagnostics,'models':models})
    np.savez(OUT/'measured-responses.npz',**{endpoint:np.array(models[endpoint][0]['response']) for endpoint in ONSETS})
    write(OUT/'MODEL-LOCK.json',{'scope':'All declared models retained before fresh waveform generation; no gain fit or model changes after validation.',
        'identification_sha256':sha(OUT/'direct-identification.json'),'source_sha256':sha(Path(__file__)),
        'gate_results_sha256':sha(OUT/'gate-results.json'),'models':models,'fresh_seed':FRESH_SEED,
        'training_zero_files':{c['name']:sha(OUT/'reference'/c['name']/'zero.wav') for c in make_plan()['cases']}})
    print(json.dumps(diagnostics,indent=2))


def fresh_prepare():
    check();lock=json.loads((OUT/'MODEL-LOCK.json').read_text());assert sha(OUT/'direct-identification.json')==lock['identification_sha256']
    folder=OUT/'fresh-input';folder.mkdir();rng=np.random.default_rng(FRESH_SEED)
    for family in ['noise_multisine','binary_bursts','binary_steps','zero']:
        x=guard()
        for onset in dict.fromkeys(ONSETS.values()):
            n=8192;t=np.arange(n)/RATE;y=np.zeros(n)
            if family=='noise_multisine':
                y=rng.standard_normal(n)
                for f in [37.9,193.1,997.3,6711.7]:y+=.7*np.sin(2*np.pi*f*t+rng.uniform(0,2*np.pi))
                y*=2.**-18/np.max(abs(y))
            elif family=='binary_bursts':
                y[[31,997,2401,5003,7001]]=[2.**-17,-2.**-18,2.**-18,-2.**-17,2.**-19]
            elif family=='binary_steps':
                for a,b,v in [(17,1139,2.**-19),(1971,3017,-2.**-18),(4003,6301,2.**-20)]:y[a:b]=v
            x[onset:onset+n,0]=y.astype(np.float32)
        wavfile.write(folder/f'{family}.wav',RATE,x)
    write(OUT/'fresh-frozen-before.json',{'model_lock_sha256':sha(OUT/'MODEL-LOCK.json'),'source_sha256':sha(Path(__file__)),
        'files':{str(p.relative_to(OUT)):sha(p) for p in folder.glob('*.wav')}})
    print('Fresh waveforms generated only after model lock.')


def fresh_render():
    check();before=json.loads((OUT/'fresh-frozen-before.json').read_text());assert sha(OUT/'MODEL-LOCK.json')==before['model_lock_sha256']
    for name,h in before['files'].items():assert sha(OUT/name)==h
    render_folder(OUT/'fresh-input',OUT/'fresh-reference',OUT/'fresh-render.log')


def fresh_analyze():
    check();before=json.loads((OUT/'fresh-frozen-before.json').read_text());assert sha(OUT/'MODEL-LOCK.json')==before['model_lock_sha256']
    lock=json.loads((OUT/'MODEL-LOCK.json').read_text());rows=[];gates=[]
    for endpoint,onset in ONSETS.items():
        qcase,ecase=case_for(endpoint,'quarter'),case_for(endpoint,'eighth')
        window=slice(onset,onset+TAIL);q0=read(OUT/'fresh-reference',qcase,'zero.wav')[window];e0=read(OUT/'fresh-reference',ecase,'zero.wav')[window]
        for name in ['noise_multisine','binary_bursts','binary_steps']:
            _,x=wavfile.read(OUT/'fresh-input'/f'{name}.wav');left=x[window,0].astype(float)
            measured={case:read(OUT/'fresh-reference',case_for(endpoint,case),f'{name}.wav')[window] for case in ['quarter','eighth']}
            scalar_difference=4*(measured['quarter'][:,0].astype(float)-q0[:,0])-8*(measured['eighth'][:,0].astype(float)-e0[:,0])
            gate={'endpoint':endpoint,'probe':name,'quarter_peak_below_boundary':bool(np.max(abs(measured['quarter']))<BOUNDARY),
                'right_power2_audio_bits':bool(np.array_equal(measured['quarter'][:,1].view(np.uint32),(2*measured['eighth'][:,1]).view(np.uint32))),
                'left_scalar_max_error':float(np.max(abs(scalar_difference))),'left_scalar_passes_2e_minus17':bool(np.max(abs(scalar_difference))<=2e-17)}
            gates.append(gate)
            for model in lock['models'][endpoint]:
                if model.get('eligible_for_validation',True) is False:continue
                if 'response' in model:filtered=np.convolve(left,np.array(model['response']),mode='full')[:TAIL]
                else:
                    c=np.array(model['coefficients']);filtered=lfilter(c[:3],np.r_[1,c[3:]],left)
                for case,gain in [('quarter',.25),('eighth',.125)]:
                    training_zero=read(OUT/'reference',case_for(endpoint,case),'zero.wav')[window,0].astype(float)
                    predicted=(gain*filtered+training_zero).astype(np.float32);actual=measured[case][:,0];error=predicted.astype(float)-actual.astype(float)
                    def ordered(v):
                        u=v.view(np.uint32);return np.where((u&0x80000000)!=0,~u,u^0x80000000).astype(np.int64)
                    rows.append({'endpoint':endpoint,'probe':name,'scalar':case,'model':model['model'],
                        'raw_max_abs_error':float(np.max(abs(error))),'raw_rms_error':float(np.sqrt(np.mean(error*error))),
                        'input_normalized_max_error':float(np.max(abs(error))/(gain*np.max(abs(left)))),
                        'audio_bits_equal':bool(np.array_equal(predicted.view(np.uint32),actual.view(np.uint32))),
                        'equal_audio_samples':int(np.count_nonzero(predicted.view(np.uint32)==actual.view(np.uint32))),
                        'total_samples':TAIL,'max_float_ULP':int(np.max(abs(ordered(predicted)-ordered(actual)))),
                        'passes_raw_1e_minus6':bool(np.max(abs(error))<=1e-6),'passes_raw_1e_minus12':bool(np.max(abs(error))<=1e-12)})
    all_gates=all(g['quarter_peak_below_boundary'] and g['right_power2_audio_bits'] and g['left_scalar_passes_2e_minus17'] for g in gates)
    write(OUT/'fresh-results.json',{'scope':'Locked direct-response models on newly generated waveforms; complete left endpoint windows, fixed power2 gains and training zero response only. No alignment, gain fitting or refit.',
        'all_gate_scalar_checks_pass':all_gates,'gate_checks':gates,'rows':rows,
        'exactness':'Quiet raw1e-6 passes alone cannot establish coefficient/sample identity; retain audio-bit/ULP counts and scalar failures.'})
    assert sha(OUT/'MODEL-LOCK.json')==before['model_lock_sha256']
    write(OUT/'fresh-frozen-after.json',{**before,'model_unchanged':True,'results_sha256':sha(OUT/'fresh-results.json'),
        'reference_outputs':{str(p.relative_to(OUT)):sha(p) for p in (OUT/'fresh-reference').rglob('*') if p.is_file()}})
    print('Fresh gate checks:',all_gates,'model/scalar/waveform rows:',len(rows))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('command',choices=['prepare','render','identify','fresh_prepare','fresh_render','fresh_analyze'])
    args=parser.parse_args();globals()[args.command]()
