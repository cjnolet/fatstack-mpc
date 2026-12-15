#!/usr/bin/env python3
"""Bounded endpoint-history discriminator; no target/BW fit or product edits."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

import numpy as np
from scipy.io import wavfile

ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).resolve().parent
PRIOR=OUT.parent/'color-isolation'
HOST_SOURCE=ROOT/'build-mac/FatstackRender_artefacts/Release/FatstackRender'
HOST=OUT/'frozen-host/FatstackRender'
REFERENCE=Path('/Library/Audio/Plug-Ins/VST3/SausageFattener.vst3')
RATE=96000
ONSET=480000
TAIL=16384
FRAMES=ONSET+TAIL+37
TIMES=[288000+24000*i for i in range(8)]
BOUNDARY=float.fromhex('0x1.4f8bp-17')


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,d):p.write_text(json.dumps(d,indent=2,allow_nan=False)+'\n')
def bits(v):return int(np.float32(v).view(np.uint32))
def same_map(a,b):return set(a)==set(b) and all(bits(a[k])==bits(b[k]) for k in a)


def make_plan(delay):
    bins=json.loads((PRIOR/'PREFLIGHT.json').read_text())['selected_public_gain_bins'];cases=[]
    for history in (['no_loop'] if delay else ['no_loop','one_loop','four_loops']):
        for scalar,gain in [('quarter',.25),('eighth',.125)]:
            events=[{'frame':72000,'parameters':{'0':0.}}]
            for index,frame in enumerate(TIMES):
                active=history=='four_loops' or (history=='one_loop' and index>=6)
                events.append({'frame':frame,'parameters':{'1':.04 if index%2==0 else 1.} if active else {'0':0.}})
            cases.append({'name':history+'_'+scalar,'parameters':{'0':0.,'1':1.,'2':bins[str(gain)]['normalized']},'events':events})
    return {'cases':cases}


def prepare():
    if (OUT/'DECLARATION.json').exists():raise FileExistsError('Already frozen')
    candidate=OUT.parent/'candidate/Fatstack-v026.cpp'
    assert sha(candidate)=='c6f67baa4009195b02f52ef749c23173df394e5e8076b35b53e7954ca5ac9167'
    n=np.arange(FRAMES);t=n/RATE;frequency=np.full(FRAMES,6720.)
    for start in TIMES[::2]:frequency[start:start+24000]=40.
    shared_sine=np.sin(2*np.pi*frequency*t+.37)
    inputs=[]
    for family,delay in [('immediate',False),('delayed',True)]:
        folder=OUT/f'input-{family}';folder.mkdir()
        amplitude=np.full(FRAMES,9.8e-6)
        if delay:amplitude[:72000]=0;amplitude[72000:96000]=.03125
        else:amplitude[:24000]=.03125
        right=(amplitude*shared_sine).astype(np.float32)
        for probe,A in [('zero',0.),('positive_full',2.**-17),('negative_full',-2.**-17),('positive_half',2.**-18),('negative_half',-2.**-18)]:
            x=np.zeros((FRAMES,2),np.float32);x[:,1]=right;x[ONSET,0]=A
            p=folder/(probe+'.wav');wavfile.write(p,RATE,x)
            inputs.append({'file':str(p.relative_to(OUT)),'sha256':sha(p),'family':family,'probe':probe,'left_amplitude':A,'frames':FRAMES})
        write(OUT/f'plan-{family}.json',make_plan(delay))
    HOST.parent.mkdir();shutil.copy2(HOST_SOURCE,HOST)
    write(OUT/'DECLARATION.json',{
        'scope':'Four-history public black-box Color discriminator; no coefficient target/BW fitting, conditional production lookup or product changes.',
        'rate':RATE,'host_block':128,'warmup_cycles':0,
        'histories':['immediate first wake/no loop','delayed first wake after0.75s never-active Color1 settling/no loop','immediate wake/one final closed loop','immediate wake/four closed loops'],
        'initial_and_final_controls':{'Fatness':0.,'Color':1.,'Gain':'Exact public quarter/eighth bins'},
        'immediate_prime':[0,24000],'delayed_prime':[72000,96000],
        'loop_events':[{'frame':frame,'mod32':frame%32,'full_loop_control':.04 if i%2==0 else 1.} for i,frame in enumerate(TIMES)],
        'one_loop':'Use only final down/up events; all earlier frames sendFatness0 noop. No-loop controls sendFatness0 at all same frames.',
        'shared_input_guard':'After primes, all histories share exactly the same raw9.8e-6 right sine,40Hz in each down slot and6720Hz otherwise, regardless of actual Color event. Slots last0.25s, shorter than idle timer.',
        'late_wake_split':'All histories have identical Fatness0 noop at72000 to align delayed first wake with a host-call boundary.',
        'probe_frame':ONSET,'probe_mod32':ONSET%32,'final_return_frame':TIMES[-1],
        'return_to_probe_seconds':(ONSET-TIMES[-1])/RATE,'endpoint_frames':TAIL,
        'gate_validation_window':[240000,ONSET+TAIL],
        'gate_criteria':[
            'Quarter/eighth right raw samples agree by exactpower2 throughout post-settling loop/probe interval.',
            'Quarter full stereo output peak stays below activity boundary throughout that interval; preserve every transition peak.',
            'Each high-frequency return provides inferred pregain Color output above boundary before one second can elapse; report longest quiet64 chunk run.',
            'Left pulse-minus-zero responses agree after known4/8 rescaling within2e-17 FS. Stop isolated-law interpretation if any gate/scalar criterion fails.'],
        'hypotheses':[
            'Delayed settled first wake can expose initialization/target versus accumulated endpoint; it is not assumed to reveal target bits until audio supports that interpretation.',
            'A self-correcting target-minus-current32-add ramp has bounded held error at a fixed same-binade target. Under equal settled control targets, endpoint span beyond32ULP across histories contradicts that restricted family.',
            'A previous-target difference applied to current32times without reset can retain cumulative drift and loop-count dependence. Absence of net drift does not rule it out because per-cycle errors can cancel.',
            'Parameter-event resets or residual control-state differences are alternative explanations; fixed event/frame/noop/elapsed-time controls and full right output remain available to test them.'],
        'analysis':'Complete raw recordings and fixed endpoint windows; matchedzero/even/odd and first-sample feedthrough diagnostics. No gain fit, alignment or trimming to claim reference equivalence. No new general model selected in this measurement run.',
        'inputs':inputs})
    dependencies=[Path(__file__),candidate,ROOT/'plugins/Fatstack/src/Fatstack.cpp',ROOT/'plugins/Fatstack/src/FastApproxMath.h',
        OUT/'DECLARATION.json',OUT/'plan-immediate.json',OUT/'plan-delayed.json',HOST,
        REFERENCE/'Contents/MacOS/SausageFattener',PRIOR/'PREFLIGHT.json',PRIOR/'float-kernel/SUPPORTED-C1.json',PRIOR/'float-kernel/kernel.cpp']
    write(OUT/'FROZEN-BEFORE.json',{'files':{str(p):sha(p) for p in dependencies},'inputs':{r['file']:r['sha256'] for r in inputs}})
    print('Frozen4 histories,10 inputs,8 cases,40 reference WAVs; no audio rendered.')


def check():
    d=json.loads((OUT/'FROZEN-BEFORE.json').read_text())
    for name,h in d['files'].items():assert sha(name)==h,name
    for name,h in d['inputs'].items():assert sha(OUT/name)==h,name
    return d


def render():
    check()
    for family in ['immediate','delayed']:
        dest=OUT/f'reference-{family}'
        if dest.exists():raise FileExistsError(dest)
        with (OUT/f'render-{family}.log').open('w') as log:
            subprocess.run([str(HOST),'--plugin',str(REFERENCE),'--input',str(OUT/f'input-{family}'),'--output',str(dest),
                '--plan',str(OUT/f'plan-{family}.json'),'--sample-rate',str(RATE),'--block-size','128'],check=True,stdout=log,stderr=subprocess.STDOUT)
    check();write(OUT/'RENDER-PROVENANCE.json',{'outputs':{str(p.relative_to(OUT)):sha(p) for p in OUT.glob('reference-*/*/*') if p.is_file()}})
    print('Rendered40 frozen public reference WAVs.')


def read(family,case,probe):
    folder=OUT/f'reference-{family}'/case;meta=json.loads((folder/'manifest.json').read_text());plan=make_plan(family=='delayed')
    expected=next(c for c in plan['cases'] if c['name']==case)
    assert same_map(meta['normalized_parameters'],expected['parameters']) and len(meta['automation_events'])==len(expected['events'])
    for a,b in zip(meta['automation_events'],expected['events']):assert a['frame']==b['frame'] and same_map(a['parameters'],b['parameters'])
    assert meta['sample_rate']==RATE and meta['buffer_size']==128 and meta['warmup_cycles']==0
    sr,x=wavfile.read(folder/(probe+'.wav'));assert sr==RATE and x.dtype==np.float32 and x.shape==(FRAMES,2) and np.isfinite(x).all()
    return x


def metrics(a,b):
    e=a.astype(float)-b.astype(float)
    return {'max_abs_difference':float(np.max(abs(e))),'rms_difference':float(np.sqrt(np.mean(e*e))),
            'audio_bits_equal':bool(np.array_equal(a.view(np.uint32),b.view(np.uint32)))}


def analyze():
    before=check();histories=[('immediate','no_loop'),('delayed','no_loop'),('immediate','one_loop'),('immediate','four_loops')]
    arrays={(family,history,scalar,probe):read(family,history+'_'+scalar,probe) for family,history in histories
            for scalar in ['quarter','eighth'] for probe in ['zero','positive_full','negative_full','positive_half','negative_half']}
    gates=[];feed=[];comparison=[];equations=[];a,b=240000,ONSET+TAIL
    for family,history in histories:
        q0=arrays[family,history,'quarter','zero'];e0=arrays[family,history,'eighth','zero']
        color_right=q0[a:b,1].astype(float)*4;longest=run=0
        for start in range(0,len(color_right),64):
            if np.max(abs(color_right[start:start+64]))>BOUNDARY:run=0
            else:run+=len(color_right[start:start+64]);longest=max(longest,run)
        gate={'family':family,'history':history,'right_power2_audio_bits':bool(np.array_equal(q0[a:b,1].view(np.uint32),(2*e0[a:b,1]).view(np.uint32))),
            'quarter_stereo_peak_post_settling':float(np.max(abs(q0[a:b]))),'longest_inferred_Color_quiet_frames':longest,
            'quiet_below_one_second':longest<RATE,'scalar_checks':[]}
        for probe,A in [('positive_full',2.**-17),('negative_full',-2.**-17),('positive_half',2.**-18),('negative_half',-2.**-18)]:
            q=arrays[family,history,'quarter',probe];e=arrays[family,history,'eighth',probe]
            s=slice(ONSET,ONSET+TAIL);difference=(q[s,0].astype(float)-q0[s,0])*4-(e[s,0].astype(float)-e0[s,0])*8
            gate['scalar_checks'].append({'probe':probe,'max_error':float(np.max(abs(difference))),'pass2e_minus17':bool(np.max(abs(difference))<=2e-17)})
            gate['quarter_stereo_peak_post_settling']=max(gate['quarter_stereo_peak_post_settling'],float(np.max(abs(q[a:b]))))
            for scalar,gain in [('quarter',.25),('eighth',.125)]:
                output=arrays[family,history,scalar,probe]
                b0=np.float32(float(output[ONSET,0])/gain/A)
                feed.append({'family':family,'history':history,'scalar':scalar,'probe':probe,'b0_direct':float(b0),'b0_bits':bits(b0)})
            baseline=arrays['immediate','no_loop','quarter',probe]
            comparison.append({'family':family,'history':history,'probe':probe,
                'complete_recording_vs_immediate_no_loop':metrics(q,baseline),
                'complete_left_endpoint_vs_immediate_no_loop':metrics(q[s,0],baseline[s,0])})
        gate['all_pass']=gate['right_power2_audio_bits'] and gate['quarter_stereo_peak_post_settling']<BOUNDARY and gate['quiet_below_one_second'] and all(r['pass2e_minus17'] for r in gate['scalar_checks'])
        gates.append(gate)
        for scale,A in [('full',2.**-17),('half',2.**-18)]:
            yp=arrays[family,history,'quarter','positive_'+scale][ONSET:ONSET+4,0].astype(float)*4
            yn=arrays[family,history,'quarter','negative_'+scale][ONSET:ONSET+4,0].astype(float)*4;y=(yp-yn)/2
            a1=np.float32(y[1]/(A-y[0]));a2=(float(np.float32(-a1*np.float32(y[2])))-y[3])/y[1]
            b2=(y[2]+float(np.float32(a2))*y[0]+float(a1)*y[1])/A
            equations.append({'family':family,'history':history,'scale':scale,'odd_first4':y.tolist(),
                'a1_n1_center':float(a1),'a1_center_bits':bits(a1),'a2_n3_center':float(np.float32(a2)),
                'a2_center_bits':bits(a2),'b2_n2_center':float(np.float32(b2)),'b2_center_bits':bits(b2),
                'scope':'Equation-grounded centers only; not selected exact coefficients or a new lookup.'})
    write(OUT/'RESULTS.json',{'scope':'Reference-history discriminator; raw complete recordings and fixed left endpoints retained. No parameter/gain fit or production model selected.',
        'all_gate_scalar_checks_pass':all(g['all_pass'] for g in gates),'gate_checks':gates,
        'direct_feedthrough':feed,'history_comparisons':comparison,'equation_centers':equations})
    assert check()==before
    write(OUT/'FROZEN-AFTER.json',{**before,'dependencies_unchanged':True,'results_sha256':sha(OUT/'RESULTS.json'),
        'render_provenance_sha256':sha(OUT/'RENDER-PROVENANCE.json')})
    print('Gate/scalar checks:',all(g['all_pass'] for g in gates))
    for family,history in histories:
        r=[r for r in feed if r['family']==family and r['history']==history]
        print(family,history,'b0 unique',sorted(set(x['b0_bits'] for x in r)),r[0]['b0_direct'])


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('command',choices=['prepare','render','analyze']);args=parser.parse_args();globals()[args.command]()
