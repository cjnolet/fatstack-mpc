#!/usr/bin/env python3
"""Independent black-box three-control comparison; never edits plugin sources.

Run prepare, render, analyze in that order using the SDK Python environment.
All inputs, controls, executables and criteria are hashed before any new audio.
Existing audio is never overwritten. Only normal public VST3 hosting is used.
"""
import argparse
import concurrent.futures
import csv
import hashlib
import itertools
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import time

import numpy as np
from scipy.io import wavfile
from scipy.signal import chirp, welch

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
REPO = Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc')
HOST_SOURCE = REPO / 'measurements/refinement-v6-2026-12-15/unseen-full-plugin/frozen-host/FatstackRender'
BUNDLES = {
    'fatstack': REPO / 'dist/0.2.9/Fatstack.vst3',
    'reference': Path('/Library/Audio/Plug-Ins/VST3/SausageFattener.vst3'),
}
RATES = [44100, 48000, 96000]
HISTORIES = ['immediate', 'delayed']
NAMES = ['Fatness', 'Color', 'Gain']
SEED = 202612150927
LEVELS = [0., .25, .5, .75, 1.]
BANDS = [(20, 80), (80, 200), (200, 1000), (1000, 5000), (5000, 12000), (12000, 20000)]


def sha(p):
    h = hashlib.sha256()
    with Path(p).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def inventory(folder):
    return {str(p.resolve()): sha(p) for p in sorted(Path(folder).rglob('*')) if p.is_file()}


def read(p):
    return json.loads(Path(p).read_text())


def new_json(p, data):
    encoded = json.dumps(data, indent=2, allow_nan=False) + '\n'
    with Path(p).open('x') as stream:
        stream.write(encoded)


def f32(x):
    return float(np.float32(x))


def bits(x):
    return int(np.float32(x).view(np.uint32))


def same_controls(actual, expected):
    return set(actual)==set(expected) and all(bits(actual[k])==bits(expected[k]) for k in expected)


def mapping(values, role):
    f, c, g = map(f32, values)
    return ({'Output': f32(.8), 'Fatness': f, 'Color': c, 'Gain': g}
            if role == 'fatstack' else {'0': f, '1': c, '2': g})


def logical_cases(rate, prefix):
    rng = np.random.default_rng(SEED)
    out = []
    for fi, ci, gi in itertools.product(range(5), repeat=3):
        out.append({'name': f'grid_F{fi}_C{ci}_G{gi}', 'family': 'grid',
                    'initial': [LEVELS[fi], LEVELS[ci], LEVELS[gi]], 'events': []})
    # Latin hypercube: each axis visits every one of 32 disjoint strata once.
    points = np.column_stack([(rng.permutation(32) + rng.random(32)) / 32 for _ in range(3)])
    for i, v in enumerate(points):
        out.append({'name': f'holdout_{i:02}', 'family': 'holdout',
                    'initial': list(map(f32, v)), 'events': []})
    def add(name, initial, frames, values):
        events = [{'frame': int(prefix + n), 'values': list(map(f32, v))} for n, v in zip(frames, values)]
        assert all(a['frame'] < b['frame'] for a, b in zip(events, events[1:]))
        out.append({'name': name, 'family': 'automation', 'initial': list(map(f32, initial)), 'events': events})
    initial = [.173, .419, .581]
    positions = [1, 31, 63, 64, 65, int(.37*rate), int(.91*rate), int(1.73*rate), int(2.83*rate), int(4.37*rate), int(5.21*rate)]
    values = [[0,1,0], [1,0,1], [.137,.619,.283], [.863,.071,.731], [.5,.5,.5],
              [.017,.913,.047], [.937,.227,.953], [1,1,1], [0,0,0], [.619,.347,.827], initial]
    add('automation_jumps', initial, positions, values)
    for reverse in [False, True]:
        times = np.arange(1, 551) / 100
        u = np.arange(1, 551) / 550
        if reverse: u = 1-u
        vals = [[x, 1-x, .5 + .49*math.sin(2*math.pi*x)] for x in u]
        add('automation_ramp_reverse' if reverse else 'automation_ramp_forward',
            [1,0,.5] if reverse else [0,1,.5], np.rint(times*rate).astype(int), vals)
    times = np.arange(1, 97) * (5.4/96)
    vals = rng.random((96,3))
    vals[-1] = initial
    add('automation_random_loop', initial, np.rint(times*rate).astype(int), vals)
    vals = [[.9,.419,.581], [.9,.9,.581], [.9,.9,.9], [.1,.9,.9], [.1,.1,.9], [.1,.1,.1], initial]
    add('automation_interaction_loop', initial, np.rint(np.arange(1,8)*.7*rate).astype(int), vals)
    vals = [[1,1,1], [0,0,0], initial, [0,1,0], [1,0,1], initial]
    add('automation_extremes_return', initial, np.rint(np.array([.15,.8,1.6,2.6,3.8,5.1])*rate).astype(int), vals)
    assert len(out) == 163
    return out


def signal(rate):
    """Six live seconds, quiet to hot, followed by half a second of zeros."""
    rng = np.random.default_rng(SEED + rate)
    t = np.arange(6*rate) / rate
    x = np.zeros((len(t),2), np.float64)
    # Continuous low-level multi-tone witness underneath changing stereo keys.
    x[:,0] = .0004*np.sin(2*np.pi*173*t) + .0003*np.sin(2*np.pi*997*t)
    x[:,1] = .0004*np.sin(2*np.pi*239*t+.2) + .0003*np.sin(2*np.pi*1297*t)
    # Quiet full-band logarithmic sweep, including the low bass.
    n = int(1.5*rate)
    sweep = chirp(t[:n], f0=20, f1=20000, t1=1.5, method='logarithmic')
    x[:n,0] += .001*sweep
    x[:n,1] += .001*chirp(t[:n], f0=20000, f1=20, t1=1.5, method='logarithmic', phi=71)
    # Independent broadband noise at four input levels.
    for i, amp in enumerate([.0005, .005, .05, .3]):
        a = int((1.5+i*.25)*rate); b = int((1.5+(i+1)*.25)*rate)
        x[a:b] += amp*rng.uniform(-1,1,(b-a,2))
    # Right then left key, with opposite quiet witness; abrupt attack/release.
    a,b = int(2.5*rate), int(3.25*rate)
    x[a:b,1] += .65*np.sin(2*np.pi*83*t[a:b])
    a,b = int(3.4*rate), int(4.15*rate)
    x[a:b,0] += .65*np.sin(2*np.pi*137*t[a:b])
    # Full-band hot material and sparse positive/negative transients.
    a,b = int(4.3*rate), int(5.45*rate)
    x[a:b] += .45*rng.uniform(-1,1,(b-a,2))
    for stamp in [2.51,2.93,3.41,3.97,4.41,5.17]:
        j = round(stamp*rate)
        x[j] = [.95,-.95]
        x[j+1] = [-.7,.7]
    # Last 0.55 live seconds retains quiet witnesses for release measurement.
    result = np.vstack([x.astype(np.float32),np.zeros((rate//2,2),np.float32)])
    assert np.max(np.abs(result)) <= .95 and np.isfinite(result).all()
    return result


def prepare():
    assert not (ROOT/'FROZEN-BEFORE.json').exists()
    (ROOT/'tools').mkdir(exist_ok=True)
    host = ROOT/'tools/FatstackRender'
    assert not host.exists()
    shutil.copy2(HOST_SOURCE, host)
    for role,bundle in BUNDLES.items():
        result=subprocess.run(['/usr/bin/arch','-arm64',str(host),'--plugin',str(bundle),'--list'],capture_output=True,text=True,check=True)
        new_json(ROOT/f'{role}-description.json',json.loads(result.stdout))
    jobs=[]
    for rate in RATES:
        live=signal(rate)
        for history in HISTORIES:
            prefix=0 if history=='immediate' else ((8*rate+255)//256)*256
            inputs=ROOT/f'inputs/r{rate}/{history}'
            inputs.mkdir(parents=True)
            wavfile.write(inputs/'probe.wav',rate,np.vstack([np.zeros((prefix,2),np.float32),live]))
            cases=logical_cases(rate,prefix)
            for kind,block in [('main',128),('odd-block',63),('repeat',128)]:
                selected=cases if kind=='main' else [c for c in cases if c['family']=='automation'] if kind=='odd-block' else [c for c in cases if c['name'] in ['grid_F0_C0_G2','grid_F0_C1_G2','grid_F2_C2_G2','grid_F4_C4_G4','automation_jumps','automation_random_loop']]
                for role in BUNDLES:
                    filename=ROOT/f'plans/{kind}-r{rate}-{history}-{role}.json'
                    filename.parent.mkdir(exist_ok=True)
                    actual=[{'name':c['name'],'parameters':mapping(c['initial'],role),
                             'events':[{'frame':e['frame'],'parameters':mapping(e['values'],role)} for e in c['events']]} for c in selected]
                    new_json(filename,{'cases':actual})
                jobs.append({'key':f'{kind}-r{rate}-{history}','kind':kind,'rate':rate,'history':history,
                             'prefix':prefix,'frames':prefix+len(live),'block':block,'inputs':str(inputs),
                             'cases':selected})
    new_json(ROOT/'JOBS.json',jobs)
    protocol={
        'purpose':'Measure current public Mac VST3 over all three controls jointly; no DSP fitting or edits.',
        'candidate_version':'raw/Desktop 0.2.9, exact previously validated H2 binary',
        'reference_version':'SausageFattener 1.4.1.0',
        'grid':{'Fatness_percent':[0,25,50,75,100],'Color_percent':[0,25,50,75,100],'Gain_dB':[-36,-18,0,18,36],'cartesian_points':125},
        'holdout':{'count':32,'method':'seeded Latin hypercube in normalized float32 coordinates','seed':SEED,'never_used_for_DSP_fitting':True},
        'automation':['simultaneous jumps including frames 1/31/63/64/65','100 Hz forward/reverse staircase sweeps','random closed loop','one-at-a-time interaction loop','extremes and return'],
        'rates':RATES,'histories':{'immediate':'fresh instance, audio starts frame zero','delayed':'fresh instance, rounded eight-second zero prefix before identical live input'},
        'host_blocks':[128,63],'odd_block_scope':'six automation paths only',
        'live_seconds':6,'tail_seconds':.5,'warmup_cycles':0,
        'primary_scoring':'Complete raw stereo recording, including startup, zero prefix and tail; no alignment, gain fit, normalization or latency compensation.',
        'peak_pass_FS':1e-6,'practical_numeric_gate':{'peak_error_FS_at_most':1e-6,'relative_RMS_error_dB_at_most':-100},
        'metrics':['peak error','RMS error','RMS error relative to reference','bitwise word matches','phase metrics','20 Hz-20 kHz six-band residual ratios'],
        'repeatability':'Six selected static/automation conditions repeated independently per rate/history for each plugin; no failing result overwritten.',
        'extra_Fatstack_controls':'Raw desktop plugin Output normalized float32 0.8 (nominal 0 dB); Bypass Off, Init program. Enhanced MPC wrapper/oversampling excluded.',
        'matched_controls':'Identical float32 normalized Fatness/Color/Gain requests to both public VST3 interfaces; initial readbacks recorded and quantization differences retained.',
        'scope_limits':['Finite grid cannot prove every possible configuration/input/history.','Synthetic spectral/dynamic audio is not a real-music listening or ABX test.','Band errors are residual energy ratios, not direct frequency-response estimates.','No current-DSP versus older-DSP before/after claim in this first baseline.'],
        'paired_comparisons':sum(len(j['cases']) for j in jobs),'actual_renders':2*sum(len(j['cases']) for j in jobs),
    }
    new_json(ROOT/'PROTOCOL.json',protocol)
    files=inventory(ROOT/'inputs')|inventory(ROOT/'plans')|inventory(ROOT/'tools')
    for p in [ROOT/'benchmark.py',ROOT/'PROTOCOL.json',ROOT/'JOBS.json',ROOT/'fatstack-description.json',ROOT/'reference-description.json']:
        files[str(p)]=sha(p)
    bundles={role:inventory(path) for role,path in BUNDLES.items()}
    new_json(ROOT/'FROZEN-BEFORE.json',{'created_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),
        'files':files,'bundles':bundles,'host':str(host),'bundle_paths':{k:str(v) for k,v in BUNDLES.items()},
        'before_any_new_render':not (ROOT/'renders').exists()})
    print(json.dumps(protocol,indent=2),flush=True)


def verify_frozen():
    lock=read(ROOT/'FROZEN-BEFORE.json')
    for p,h in lock['files'].items():assert sha(p)==h,('changed frozen file',p)
    for role,files in lock['bundles'].items():assert inventory(BUNDLES[role])==files,('changed plugin bundle',role)
    return lock


def render():
    lock=verify_frozen()
    assert not (ROOT/'RENDER-STARTED.json').exists(), 'Never overwrite or silently repeat a render.'
    new_json(ROOT/'RENDER-STARTED.json',{'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'freeze_sha256':sha(ROOT/'FROZEN-BEFORE.json')})
    work=[(j,role) for j in read(ROOT/'JOBS.json') for role in BUNDLES]
    (ROOT/'logs').mkdir(exist_ok=True)
    def one(item):
        j,role=item
        output=ROOT/'renders'/role/j['key']
        assert not output.exists()
        command=['/usr/bin/arch','-arm64',lock['host'],'--plugin',str(BUNDLES[role]),
                 '--input',j['inputs'],'--output',str(output),'--plan',str(ROOT/f"plans/{j['key']}-{role}.json"),
                 '--sample-rate',str(j['rate']),'--block-size',str(j['block'])]
        log=ROOT/f"logs/{role}-{j['key']}.log"
        start=time.monotonic()
        with log.open('x') as stream:
            result=subprocess.run(command,stdout=stream,stderr=subprocess.STDOUT)
        receipt={'job':j['key'],'role':role,'command':command,'returncode':result.returncode,'seconds':time.monotonic()-start,'log':str(log),'log_sha256':sha(log)}
        new_json(ROOT/f"logs/{role}-{j['key']}-receipt.json",receipt)
        print(f"{role} {j['key']}: return={result.returncode}, cases={len(j['cases'])}, {receipt['seconds']:.1f}s",flush=True)
        return receipt
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
        receipts=list(executor.map(one,work))
    verify_frozen()
    new_json(ROOT/'RENDER-COMPLETE.json',{'freeze_sha256':sha(ROOT/'FROZEN-BEFORE.json'),'jobs':receipts,'all_jobs_successful':all(r['returncode']==0 for r in receipts)})
    assert all(r['returncode']==0 for r in receipts)


def metric(a,b):
    assert a.shape==b.shape and len(a)>0
    d=a.astype(np.float64)-b.astype(np.float64)
    peak=float(np.max(np.abs(d))); rms=float(np.sqrt(np.mean(d*d)))
    ref=float(np.sqrt(np.mean(b.astype(np.float64)**2)))
    ratio=None if ref==0 else 0. if rms==0 else rms/ref
    equal=int(np.count_nonzero(a.view(np.uint32)==b.view(np.uint32)))
    return {'peak_FS':peak,'rms_FS':rms,'reference_rms_FS':ref,'relative_rms_db':None if ratio in [None,0] else 20*math.log10(ratio),
            'relative_rms_percent':None if ratio is None else 100*ratio,'bitwise_exact':equal==a.size,'numerically_exact':peak==0,
            'equal_words':equal,'words':int(a.size),'peak_pass':peak<=1e-6,
            'numeric_gate_pass':peak<=1e-6 and (rms==0 or (ratio is not None and ratio<=1e-5)),
            'peak_at_frame_channel':list(map(int,np.unravel_index(int(np.argmax(np.abs(d))),a.shape)))}


def bands(a,b,rate):
    freq,p_ref=welch(b.astype(np.float64),rate,nperseg=4096,noverlap=0,axis=0,detrend=False)
    _,p_err=welch(a.astype(np.float64)-b.astype(np.float64),rate,nperseg=4096,noverlap=0,axis=0,detrend=False)
    out=[]
    for low,high in BANDS:
        idx=(freq>=low)&(freq<high)
        er=float(np.sum(p_err[idx])); ref=float(np.sum(p_ref[idx]))
        out.append({'low_Hz':low,'high_Hz':high,'relative_error_db':None if er==0 or ref==0 else 10*math.log10(er/ref),'zero_error':er==0,'reference_power':ref})
    return out


def load(role,j,name):
    p=ROOT/'renders'/role/j['key']/name/'probe.wav'
    rate,a=wavfile.read(p)
    assert rate==j['rate'] and a.shape==(j['frames'],2) and a.dtype==np.float32 and np.isfinite(a).all(),str(p)
    return p,a


def verify_manifest(role,j,c):
    p=ROOT/'renders'/role/j['key']/c['name']/'manifest.json'
    d=read(p)
    expected=mapping(c['initial'],role)
    assert Path(d['plugin']).resolve()==BUNDLES[role].resolve()
    assert d['plugin_version']==('0.2.9' if role=='fatstack' else '1.4.1.0')
    assert d['sample_rate']==j['rate'] and d['buffer_size']==j['block']
    assert d['warmup_cycles']==0 and d['latency_compensation'] is False
    assert same_controls(d['normalized_parameters'],expected)
    assert len(d['automation_events'])==len(c['events'])
    for actual,event in zip(d['automation_events'],c['events']):
        assert actual['frame']==event['frame'] and same_controls(actual['parameters'],mapping(event['values'],role))
    assert len(d['files'])==1 and d['files'][0]['frames']==j['frames'] and d['files'][0]['latency_samples']==0
    deltas={}
    for key,v in expected.items():
        actual=[p for p in d['actual_parameters'] if p['id']==key or p['name']==key]
        assert len(actual)==1
        delta=abs(actual[0]['normalized']-v)
        assert delta<1e-5,(role,j['key'],c['name'],key,delta)
        deltas[key]=delta
    if role=='fatstack':assert all(p['normalized']==0 for p in d['actual_parameters'] if p['name'] in ['Bypass','Program'])
    return {'path':str(p),'sha256':sha(p),'readback_deltas':deltas}


def summarize(rows):
    vals=[r['metrics'] for r in rows]
    relatives=[m['relative_rms_db'] for m in vals if m['relative_rms_db'] is not None]
    return {'recordings':len(vals),'peak_passes':sum(m['peak_pass'] for m in vals),'numeric_gate_passes':sum(m['numeric_gate_pass'] for m in vals),
            'bitwise_exact':sum(m['bitwise_exact'] for m in vals),'numerically_exact':sum(m['numerically_exact'] for m in vals),
            'mean_recording_rms_FS':float(np.mean([m['rms_FS'] for m in vals])),
            'worst_peak_FS':max(m['peak_FS'] for m in vals),
            'median_relative_rms_db_nonzero':float(np.median(relatives)) if relatives else None,
            'worst_relative_rms_db':max(relatives) if relatives else None}


def analyze():
    verify_frozen()
    assert read(ROOT/'RENDER-COMPLETE.json')['all_jobs_successful']
    assert not (ROOT/'RESULTS.json').exists()
    jobs=read(ROOT/'JOBS.json')
    rows=[]; repeat=[]; manifests=[]; output_hashes={}
    for j in jobs:
        for c in j['cases']:
            audio={}
            for role in BUNDLES:
                p,a=load(role,j,c['name']); audio[role]=a; output_hashes[str(p)]=sha(p)
                manifests.append(verify_manifest(role,j,c))
            a,b=audio['fatstack'],audio['reference']
            row={k:j[k] for k in ['key','kind','rate','history','block','prefix']}
            row.update(case=c['name'],family=c['family'],initial=c['initial'],events=len(c['events']),metrics=metric(a,b))
            if j['kind']=='repeat':
                for role in BUNDLES:
                    first=dict(j,key=j['key'].replace('repeat-','main-',1))
                    _,original=load(role,first,c['name'])
                    repeat.append({'rate':j['rate'],'history':j['history'],'case':c['name'],'role':role,'metrics':metric(audio[role],original)})
            else:
                p=j['prefix']; r=j['rate']
                windows=[('live',p,p+6*r),('startup_first_100ms',p,p+round(.1*r)),
                         ('quiet_sweep',p,p+round(1.5*r)),('level_steps',p+round(1.5*r),p+round(2.5*r)),
                         ('right_key',p+round(2.5*r),p+round(3.25*r)),('left_key',p+round(3.4*r),p+round(4.15*r)),
                         ('hot_fullband',p+round(4.3*r),p+round(5.45*r)),('release_and_tail',p+round(5.45*r),len(a))]
                row['phases']={name:metric(a[start:end],b[start:end]) for name,start,end in windows}
                row['bands']=bands(a[p:p+6*r],b[p:p+6*r],r)
            rows.append(row)
        print('Analyzed',j['key'],len(j['cases']),'paired recordings',flush=True)
    primary=[r for r in rows if r['kind']=='main']
    summary={'main':summarize(primary),
             'families':{family:summarize([r for r in primary if r['family']==family]) for family in ['grid','holdout','automation']},
             'histories':{h:summarize([r for r in primary if r['history']==h]) for h in HISTORIES},
             'rates':{str(rate):summarize([r for r in primary if r['rate']==rate]) for rate in RATES},
             'gain_slices':{str(v):summarize([r for r in primary if r['family']=='grid' and r['initial'][2]==v]) for v in LEVELS},
             'odd_block':summarize([r for r in rows if r['kind']=='odd-block']),
             'repeatability':{role:{'comparisons':len([r for r in repeat if r['role']==role]),
                                     'summary':summarize([r for r in repeat if r['role']==role])} for role in BUNDLES},
             'largest_initial_readback_delta':max(v for m in manifests for v in m['readback_deltas'].values()),
             'all_renders_finite_shape_rate_and_manifests_verified':True}
    new_json(ROOT/'RESULTS.json',{'freeze_sha256':sha(ROOT/'FROZEN-BEFORE.json'),'summary':summary,'records':rows,'repeatability':repeat,'manifests':manifests})
    new_json(ROOT/'OUTPUT-HASHES.json',output_hashes)
    with (ROOT/'results.csv').open('x',newline='') as stream:
        fields=['kind','rate','history','block','family','case','fatness_percent','color_percent','gain_dB','peak_FS','rms_FS','relative_rms_db','peak_pass','numeric_gate_pass','bitwise_exact']
        writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader()
        for r in rows:
            f,c,g=r['initial'];m=r['metrics']
            writer.writerow({k:r[k] for k in ['kind','rate','history','block','family','case']}|{'fatness_percent':f*100,'color_percent':c*100,'gain_dB':72*g-36}|{k:m[k] for k in fields if k in m})
    make_report(summary,rows)
    verify_frozen()
    print(json.dumps(summary,indent=2),flush=True)


def make_report(summary,rows):
    s=summary['main'];protocol=read(ROOT/'PROTOCOL.json')
    lines=['# FATSTACK three-knob sonic benchmark','',
           'Actual Mac VST3 comparison: FATSTACK 0.2.9 versus SausageFattener 1.4.1.0. This is a new baseline, not a before/after DSP improvement claim.','',
           f"{s['recordings']} primary paired recordings; {protocol['paired_comparisons']} including block-size and repeat controls; {protocol['actual_renders']} total actual renders.",'',
           '125 grid points (five levels per knob), 32 independent off-grid Latin-hypercube points, six automation paths, three sample rates, two startup histories. All commands and criteria were frozen before output.','',
           '| Test family | Recordings | Peak error ≤ 1e-6 FS | Peak + relative RMS gate | Bitwise exact | Worst peak FS |',
           '|---|---:|---:|---:|---:|---:|']
    for family,m in summary['families'].items():
        lines.append(f"| {family} | {m['recordings']} | {m['peak_passes']} | {m['numeric_gate_passes']} | {m['bitwise_exact']} | {m['worst_peak_FS']:.9g} |")
    lines+=['',f"Overall primary peak-limit passes: **{s['peak_passes']}/{s['recordings']} ({100*s['peak_passes']/s['recordings']:.2f}%)**. This is test coverage passing a numeric tolerance, not percent sonic similarity.",'',
            f"Worst primary peak difference: **{s['worst_peak_FS']:.9g} FS**. Median nonzero relative RMS residual: **{s['median_relative_rms_db_nonzero']:.2f} dB**.",'',
            '## Repeatability controls','']
    for role,x in summary['repeatability'].items():
        m=x['summary'];lines.append(f"- {role}: {m['bitwise_exact']}/{m['recordings']} independent repeat recordings bitwise identical; worst repeat difference {m['worst_peak_FS']:.9g} FS.")
    lines+=['','## Scoring and scope','',
            'Every complete stereo recording retains startup, silence prefix, automation and tails. No time alignment, output gain fit, normalization or latency compensation. The optional tighter combined numeric gate requires peak ≤ 1e-6 FS and RMS residual at least 100 dB below reference. Neither tolerance is an established audibility threshold. Literal sample identity requires zero error.','',
            'Band residuals cover 20–80, 80–200, 200–1,000, 1,000–5,000, 5,000–12,000 and 12,000–20,000 Hz. These are error-energy ratios, not filter response estimates. The probe combines quiet sweeps, stereo witnesses, level-stepped noise, left/right keys, hot broadband transients and release.','',
            'Finite sampled controls and synthetic signals cannot establish equivalence for every possible configuration, input or history. This does not replace real-music ABX listening. Raw desktop is tested; enhanced MPC default 4× oversampling is outside this benchmark.','',
            f"Largest initial parameter readback difference from requested normalized float: {summary['largest_initial_readback_delta']:.9g}. All within the host's 1e-5 acceptance limit; per-parameter differences retained.",'',
            'Use report.html for interactive Gain slices, results.csv for a flat scorecard, RESULTS.json for all raw/phase/band scores, PROTOCOL.json for predeclared criteria, and FROZEN-BEFORE.json/OUTPUT-HASHES.json for provenance. All raw WAV outputs and manifests remain local.','']
    with (ROOT/'REPORT.md').open('x') as stream:stream.write('\n'.join(lines))
    # Embedded data makes the report usable offline without a local web server.
    packed=json.dumps({'summary':summary,'records':[{k:v for k,v in r.items() if k not in ['phases','bands']} for r in rows]},allow_nan=False)
    html='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>FATSTACK · three-knob benchmark</title>
<style>body{font:16px system-ui;margin:auto;max-width:1150px;padding:30px;background:#11131c;color:#edf0fa}h1{font-size:30px}p{line-height:1.6;color:#c9cede}select,button{font:inherit;background:#252a3e;color:white;border:1px solid #566080;border-radius:6px;padding:8px;margin:6px}table{border-collapse:collapse;width:100%;margin:20px 0}td,th{padding:13px;border:1px solid #444a60;text-align:center}td small{display:block;font-size:12px}.cards{display:flex;gap:16px;flex-wrap:wrap}.card{padding:20px;background:#202538;border-radius:10px;flex:1;min-width:180px}.big{font-size:29px;display:block}a{color:#a7baff}.legend{font-size:14px}.note{border-left:3px solid #bd9bff;padding-left:16px}</style>
<h1>FATSTACK · three-knob sonic benchmark</h1><p>Actual FATSTACK 0.2.9 versus SausageFattener 1.4.1.0. All three controls varied jointly. Frozen new baseline; no DSP changes.</p><div class="cards" id="cards"></div>
<p class="note">A passing-test percentage is not a sonic-similarity percentage. Finite testing cannot prove every possible setting or signal. No alignment, gain fitting, normalization or startup trimming was used.</p>
<h2>Fatness × Color at each Gain setting</h2><label>Gain <select id="gain"></select></label><label>Sample rate <select id="rate"></select></label><label>Startup <select id="history"><option value="immediate">Immediate audio</option><option value="delayed">Eight-second silent prefix</option></select></label>
<p class="legend">Cells show RMS residual relative to reference: more negative dB is closer. Green means the combined numeric gate passes; amber/red means it fails. Click a cell for raw metrics.</p><div id="matrix"></div><pre id="detail" style="white-space:pre-wrap;background:#202538;padding:20px"></pre>
<h2>Test families</h2><div id="families"></div><h2>Independent repeatability</h2><div id="repeat"></div>
<p>125 Cartesian grid points, 32 off-grid Latin-hypercube points, six automation paths; 44.1/48/96 kHz and two startup histories. Automation also checked with 63-sample blocks. Primary inputs include 20 Hz–20 kHz sweeps, level steps, stereo key swaps, hot broadband material and transients.</p><p>Detailed phase and six-band scores are in <a href="RESULTS.json">RESULTS.json</a>. Download <a href="results.csv">CSV</a>, <a href="PROTOCOL.json">frozen protocol</a>, or read <a href="REPORT.md">the report</a>. Enhanced MPC wrapper and listening/ABX tests are outside this run.</p>
<script>const D=__DATA__;const S=D.summary.main;const $=x=>document.getElementById(x);$('cards').innerHTML=[['Primary comparisons',S.recordings],['Peak-limit passes',`${S.peak_passes}/${S.recordings}`],['Combined numeric passes',`${S.numeric_gate_passes}/${S.recordings}`],['Worst peak difference',S.worst_peak_FS.toPrecision(5)+' FS']].map(([a,b])=>`<div class="card">${a}<b class="big">${b}</b></div>`).join('');
for(const [i,v] of [-36,-18,0,18,36].entries())$('gain').add(new Option(v+' dB',i));$('gain').value=2;for(const v of [44100,48000,96000])$('rate').add(new Option(v+' Hz',v));$('rate').value=48000;
let cells=[];function draw(){let out='<table><tr><th>Fatness ↓ / Color →</th>'+[0,25,50,75,100].map(x=>`<th>${x}%</th>`).join('')+'</tr>';cells=[];for(let f=0;f<5;f++){out+=`<tr><th>${f*25}%</th>`;for(let c=0;c<5;c++){const r=D.records.find(r=>r.kind==='main'&&r.rate==$('rate').value&&r.history==$('history').value&&r.case===`grid_F${f}_C${c}_G${$('gain').value}`);cells.push(r);const m=r.metrics;const db=m.numerically_exact?'zero':m.relative_rms_db===null?'undefined':m.relative_rms_db.toFixed(1)+' dB';const color=m.numeric_gate_pass?'#194b3c':m.relative_rms_db<-80?'#604d25':'#712e3c';out+=`<td onclick="show(${cells.length-1})" style="background:${color};cursor:pointer">${db}<small>peak ${m.peak_FS.toExponential(2)} FS</small></td>`;}out+='</tr>';}out+='</table>';$('matrix').innerHTML=out;}$('gain').onchange=$('rate').onchange=$('history').onchange=draw;function show(i){$('detail').textContent=JSON.stringify(cells[i],null,2)}draw();
function table(items){return '<table><tr><th>Group</th><th>Recordings</th><th>Peak passes</th><th>Combined passes</th><th>Bitwise exact</th><th>Worst peak FS</th></tr>'+items.map(([k,v])=>`<tr><td>${k}</td><td>${v.recordings}</td><td>${v.peak_passes}</td><td>${v.numeric_gate_passes}</td><td>${v.bitwise_exact}</td><td>${v.worst_peak_FS.toPrecision(5)}</td></tr>`).join('')+'</table>'}$('families').innerHTML=table(Object.entries(D.summary.families));$('repeat').innerHTML=table(Object.entries(D.summary.repeatability).map(([k,v])=>[k,v.summary]));</script></html>'''.replace('__DATA__',packed)
    with (ROOT/'report.html').open('x') as stream:stream.write(html)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=['prepare','render','analyze','verify'])
    args=parser.parse_args()
    {'prepare':prepare,'render':render,'analyze':analyze,'verify':verify_frozen}[args.stage]()
