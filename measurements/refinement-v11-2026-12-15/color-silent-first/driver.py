#!/usr/bin/env python3
"""Frozen execution adapter. check never loads DSP; output stages require root GO."""
import argparse, ctypes, json, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode=True
import numpy as np
from scipy.io import wavfile
import prepare as p
OUT=p.OUT
ROLES=['h2-arm64','reference']
CASES=['quarter','eighth']
NAMES=['Output','Fatness','Color','Gain']

def same_mapping(a,b):
    assert set(a)==set(b)
    assert all(p.bits(a[k])==p.bits(b[k]) for k in a),(a,b)
def plans(role):return p.read(OUT/('plan-reference.json' if role=='reference' else 'plan-own.json'))['cases']
def records():return [{'case':case,'probe':probe,'key':case+'/'+probe} for case in CASES for probe in p.PROBES]
def output(role,row):return OUT/'renders'/role/row['key']
def load(path):
    r,x=wavfile.read(path)
    assert r==p.RATE and x.shape==(p.FRAMES,2) and x.dtype==np.float32 and np.isfinite(x).all(),str(path)
    return np.ascontiguousarray(x)
def check():
    f=p.read(OUT/'FROZEN-BEFORE.json');p.verify(f['files'])
    assert f['raw_source_sha256']==p.RAW_SHA and f['conditions_per_role']==10
    assert set(f['bindings'])=={'host','reference_bundle','h2_bundle','native_h2'}
    assert p.sha(p.CANONICAL/'plugins/Fatstack/src/Fatstack.cpp')==p.RAW_SHA
    assert p.read(OUT/'PROTOCOL.json')==p.protocol()
    assert p.read(OUT/'JOBS.json')['conditions_per_role']==10
    assert {x.name for x in (OUT/'input').iterdir()}==set(p.PROBES)
    mapping=p.read(OUT/'GAIN-MAPPING.json')['rows']
    for role in ['h2-arm64','reference']:
        cs=plans(role);assert [c['name'] for c in cs]==CASES
        for case,(_,scale,norm,word),mapped in zip(cs,p.SCALARS,mapping):
            assert p.bits(norm)==word and p.bits(p.gain_inverse(p.gain_plain(norm)))==word
            params={'0':0.,'1':1.,'2':norm} if role=='reference' else {'Output':.8,'Fatness':0.,'Color':1.,'Gain':norm}
            same_mapping(case['parameters'],params)
            assert len(case['events'])==1 and case['events'][0]['frame']==p.GAIN_EVENT
            same_mapping(case['events'][0]['parameters'],{'2' if role=='reference' else 'Gain':norm})
            assert mapped['requested_bits']==word and mapped['known_scalar']==scale
    for row in p.read(OUT/'INPUTS.json')['files']:
        x=load(row['file']);r,old=wavfile.read(row['source'])
        assert r==p.RATE and x[:p.PREFIX].view(np.uint32).max()==0
        assert x[p.PREFIX:].tobytes()==old[:p.SUFFIX].tobytes()
        assert p.rawsha(x)==row['raw_audio_sha256']
    return f
def go(stage):
    a=p.read(OUT/'ROOT-GO.json')
    assert a['frozen_before_sha256']==p.sha(OUT/'FROZEN-BEFORE.json') and stage in a['stages']
def metric(a,b):
    d=a.astype(np.float64)-b.astype(np.float64);v=np.abs(d)
    return {'max_abs_error_fs':float(np.max(v)),'rmse_fs':float(np.sqrt(np.mean(d*d))),
      'different_words':int(np.count_nonzero(a.view(np.uint32)!=b.view(np.uint32))),
      'channel_words':int(a.size),'byte_exact':a.tobytes()==b.tobytes(),
      'count_above_1e_minus6':int(np.count_nonzero(v>1e-6)),
      'maximum_frame_channel':list(map(int,np.unravel_index(np.argmax(v),v.shape)))}
def longest_true(a):
    z=np.flatnonzero(np.diff(np.r_[False,np.asarray(a,bool),False].astype(np.int8)))
    return int(np.max(z[1::2]-z[::2])) if len(z) else 0
def activity(audio,begin,end,scale=1.):
    assert begin%64==0
    threshold=float.fromhex('0x1.4f8bp-17');quiet=maximum=0;chunks=[]
    for start in range(begin,end,64):
        stop=min(start+64,end)
        peak=float(np.max(np.abs(audio[start:stop].astype(np.float64)*scale)))
        active=peak>threshold;quiet=0 if active else quiet+stop-start;maximum=max(maximum,quiet)
        chunks.append({'begin':start,'end':stop,'peak_fs':peak,'above_idle':active,'quiet_run_frames':quiet})
    return {'begin':begin,'end':end,'scale':scale,'chunk_frames':64,'chunks':chunks,
      'longest_quiet_frames':maximum,'last_quiet_frames':quiet}
def trailing_strict_quiet(audio,begin,end):
    quiet=0;threshold=float.fromhex('0x1.4f8bp-17')
    for stop in range(end,begin,-64):
        start=max(begin,stop-64)
        if not np.max(np.abs(audio[start:stop].astype(np.float64)))<threshold:break
        quiet+=stop-start
    return quiet
def gates(role):
    arrays={(r['case'],r['probe']):load(output(role,r)) for r in records()}
    sl=slice(p.PROBE,p.PROBE+p.TAIL);threshold=float.fromhex('0x1.4f8bp-17')
    scalar=[];symmetry=[];quarter_peaks=[];right_invariant=[]
    for case,scale,_,_ in p.SCALARS:
        zero=arrays[case,'zero.wav'];right_invariant.append({'case':case,
          'all5_complete_right_words_equal_zero':all(arrays[case,name][:,1].tobytes()==zero[:,1].tobytes() for name in p.PROBES)})
        if case=='quarter':
            quarter_peaks=[{'probe':name,'peak_fs':float(np.max(np.abs(arrays[case,name][sl])))} for name in p.PROBES]
        diff={name:(arrays[case,name][sl,0].astype(np.float64)-zero[sl,0].astype(np.float64))/scale for name in p.PROBES}
        for label,a in [('full_sign',diff['positive_full.wav']+diff['negative_full.wav']),
                        ('half_sign',diff['positive_half.wav']+diff['negative_half.wav']),
                        ('positive_full_half',diff['positive_full.wav']-2*diff['positive_half.wav']),
                        ('negative_full_half',diff['negative_full.wav']-2*diff['negative_half.wav'])]:
            symmetry.append({'case':case,'contrast':label,'max_error_fs':float(np.max(abs(a))),
              'passes_2e_minus17':bool(np.max(abs(a))<=2e-17)})
    for probe in p.PROBES[1:]:
        q=arrays['quarter',probe][sl,0].astype(np.float64)-arrays['quarter','zero.wav'][sl,0].astype(np.float64)
        e=arrays['eighth',probe][sl,0].astype(np.float64)-arrays['eighth','zero.wav'][sl,0].astype(np.float64)
        d=4*q-8*e
        scalar.append({'probe':probe,'max_error_fs':float(np.max(abs(d))),
          'rmse_fs':float(np.sqrt(np.mean(d*d))),'passes_2e_minus17':bool(np.max(abs(d))<=2e-17)})
    q=arrays['quarter','zero.wav'];e=arrays['eighth','zero.wav']
    right_power2=q[sl,1].tobytes()==(e[sl,1]*np.float32(2)).tobytes()
    start=p.PREFIX+24000;end=p.PROBE+p.TAIL
    endquiet=trailing_strict_quiet(q,start,p.PROBE)
    # Separate scalar-inferred Color coordinates; no fitted scale or common trace.
    traces={case:activity(arrays[case,'zero.wav'][:,1],start,end,1/scale)
            for case,scale,_,_ in p.SCALARS}
    passes={'right_quarter_twice_eighth_probe_bits':right_power2,
      'right_probe_files_complete_invariant':all(x['all5_complete_right_words_equal_zero'] for x in right_invariant),
      'quarter_probe_peak_below_idle':all(x['peak_fs']<threshold for x in quarter_peaks),
      'known_scalar_differentials':all(x['passes_2e_minus17'] for x in scalar),
      'sign_and_half_differentials':all(x['passes_2e_minus17'] for x in symmetry),
      'conditional_preGain_guard_longest_quiet_under_one_second':all(t['longest_quiet_frames']<p.RATE for t in traces.values()),
      'observed_quarter_stereo_continuous_quiet_before_probe_at_least_one_second':endquiet>=p.RATE}
    return {'role':role,'passes':passes,'all_pass':all(passes.values()),'right_invariance':right_invariant,
      'quarter_probe_peaks':quarter_peaks,'scalar_differentials':scalar,'sign_half_differentials':symmetry,
      'quarter_preprobe_continuous_quiet_frames':endquiet,'conditional_preGain_right_64frame_traces':traces,
      'interpretation':'Conditional public threshold/timeout topology; not direct observation of proprietary state. No automatic intended-target claim.'}
def failure(stage,error):
    target=OUT/(stage+'-FAILURE.json')
    if not target.exists():p.dump(target,{'stage':stage,'exception':repr(error),
      'existing_outputs_preserved':p.inventory(OUT/'renders')})
def verify_native():
    check();r=p.read(OUT/'NATIVE-PREDICTIONS-FROZEN.json')
    assert r['original_freeze_sha256']==p.sha(OUT/'FROZEN-BEFORE.json') and r['actual_outputs_absent_at_publication']
    assert len(r['records'])==10 and {x['key'] for x in r['records']}=={x['key'] for x in records()}
    p.verify(r['files'])
    for row in records():
        item=next(x for x in r['records'] if x['key']==row['key'])
        assert p.rawsha(load(output('native-h2',row)))==item['raw_audio_sha256']
    assert gates('native-h2')==r['gates']
    assert r['gates']['all_pass'],'Native isolation guards failed; preserve and stop before actual.'
    return r
def native():
    f=check();go('native');assert not (OUT/'renders').exists()
    try:
        lib=ctypes.CDLL(f['bindings']['native_h2']);api=lib.render_schedule
        floats=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS')
        ints=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
        api.argtypes=[ctypes.c_int,floats,floats,floats,ctypes.c_int,ints,floats,ctypes.c_int,ctypes.c_double]
        api.restype=ctypes.c_int;written=[]
        for row in records():
            call=next(x for x in p.read(OUT/'NATIVE-CALLS.json')['calls'] if x['case']==row['case'])
            x=load(OUT/'input'/row['probe']);y=np.full(x.shape,np.nan,np.float32)
            initial=np.ascontiguousarray(call['initial_float32'],np.float32)
            frames=np.ascontiguousarray(call['event_frames_int32'],np.int32)
            values=np.ascontiguousarray(call['event_values_float32_rowmajor'],np.float32)
            status=api(p.FRAMES,x,y,initial,1,frames,values,p.BLOCK,float(p.RATE))
            assert status==0 and np.isfinite(y).all(),(row,status)
            dst=output('native-h2',row);dst.parent.mkdir(parents=True,exist_ok=True);assert not dst.exists()
            wavfile.write(dst,p.RATE,y);assert load(dst).tobytes()==y.tobytes()
            written.append({'key':row['key'],'file':str(dst),'sha256':p.sha(dst),
              'raw_audio_sha256':p.rawsha(y),'status':status})
            print('native-h2',row['key'],flush=True)
        check();assert not any((OUT/'renders'/r).exists() for r in ROLES)
        p.dump(OUT/'NATIVE-PREDICTIONS-FROZEN.json',{'original_freeze_sha256':p.sha(OUT/'FROZEN-BEFORE.json'),
          'actual_outputs_absent_at_publication':True,'records':written,'files':p.inventory(OUT/'renders/native-h2'),
          'gates':gates('native-h2'),'fresh_instance_per_call':True,'no_new_build_or_source_change':True})
        verify_native()
    except Exception as e:failure('NATIVE',e);raise
def verify_manifest(role,f):
    rows=[]
    for case in plans(role):
        folder=OUT/'renders'/role/case['name'];path=folder/'manifest.json';m=p.read(path)
        plugin=f['bindings']['reference_bundle' if role=='reference' else 'h2_bundle']
        assert Path(m['plugin']).resolve()==Path(plugin).resolve()
        assert m['plugin_name']==('SausageFattener' if role=='reference' else 'Fatstack')
        assert m['plugin_version']==('1.4.1.0' if role=='reference' else '0.2.9')
        assert m['host']=='JUCE 8.0.12' and m['sample_rate']==p.RATE and m['buffer_size']==p.BLOCK
        assert m['warmup_cycles']==0 and m['latency_compensation'] is False
        same_mapping(m['normalized_parameters'],case['parameters'])
        assert len(m['automation_events'])==1 and m['automation_events'][0]['frame']==p.GAIN_EVENT
        same_mapping(m['automation_events'][0]['parameters'],case['events'][0]['parameters'])
        public=m['actual_parameters'];assert len({v['index'] for v in public})==len(public)
        assert [str(v['id']) for v in public]==f['public_parameter_ids'][role]
        for name,value in case['parameters'].items():
            hit=[v for v in public if v['id']==name or v['name']==name]
            assert len(hit)==1 and p.bits(hit[0]['normalized'])==p.bits(value),(role,case['name'],name)
        if role=='h2-arm64':assert all(p.bits(v['normalized'])==0 for v in public if v['name'] in ['Bypass','Program'])
        assert len(m['files'])==5 and {v['file'] for v in m['files']}==set(p.PROBES)
        assert {q.name for q in folder.glob('*.wav')}==set(p.PROBES) and not list(folder.glob('*.tmp*'))
        for item in m['files']:
            assert item['frames']==p.FRAMES and item['latency_samples']==0
            assert Path(item['input']).resolve()==(OUT/'input'/item['file']).resolve()
            x=load(folder/item['file']);assert p.bits(item['peak'])==p.bits(np.max(np.abs(x)))
            assert np.isclose(item['rms'],np.sqrt(np.mean(x.astype(np.float64)**2)),rtol=1e-10,atol=1e-18)
        rows.append({'case':case['name'],'manifest':str(path),'sha256':p.sha(path),
          'identity_public_words_events_shapes_peaks_rate_no_warmup_latency_verified':True})
    return rows
def parity():
    rows=[{'key':r['key'],'metric':metric(load(output('h2-arm64',r)),load(output('native-h2',r)))} for r in records()]
    return {'rows':rows,'all10_byte_exact':all(r['metric']['byte_exact'] for r in rows),
      'channel_words':sum(r['metric']['channel_words'] for r in rows)}
def verify_role(role):
    f=check();verify_native();r=p.read(OUT/('RENDER-'+role+'.json'))
    assert r['original_freeze_sha256']==p.sha(OUT/'FROZEN-BEFORE.json')
    assert r['native_lock_sha256']==p.sha(OUT/'NATIVE-PREDICTIONS-FROZEN.json') and r['role']==role
    assert r['outputs']==10 and r['command_returncode']==0;p.verify(r['files'])
    assert len(list((OUT/'renders'/role).rglob('*.wav')))==10
    assert verify_manifest(role,f)==r['metadata_checks'] and gates(role)==r['gates']
    if role=='h2-arm64':
        assert parity()==r['native_parity'] and r['native_parity']['all10_byte_exact']
        assert r['gates']['all_pass'],'Actual H2 isolation guards failed; stop before reference.'
    assert r['previous_role_receipts_sha256']=={q:p.sha(OUT/('RENDER-'+q+'.json')) for q in ROLES[:ROLES.index(role)]}
    return r
def render(role):
    f=check();go(role);verify_native()
    for previous in ROLES[:ROLES.index(role)]:verify_role(previous)
    dst=OUT/'renders'/role;assert not dst.exists()
    if role=='h2-arm64':assert not (OUT/'renders/reference').exists()
    plugin=f['bindings']['reference_bundle' if role=='reference' else 'h2_bundle']
    cmd=['/usr/bin/arch','-arm64',f['bindings']['host'],'--plugin',plugin,'--input',str(OUT/'input'),
      '--output',str(dst),'--plan',str(OUT/('plan-reference.json' if role=='reference' else 'plan-own.json')),
      '--sample-rate',str(p.RATE),'--block-size',str(p.BLOCK)]
    log=OUT/(role+'.log')
    try:
        dst.parent.mkdir(parents=True,exist_ok=True)
        with log.open('x') as stream:r=subprocess.run(cmd,stdout=stream,stderr=subprocess.STDOUT)
        p.dump(OUT/('RENDER-'+role+'-ATTEMPT.json'),{'command':cmd,'returncode':r.returncode,
          'log':str(log),'log_sha256':p.sha(log),'original_freeze_sha256':p.sha(OUT/'FROZEN-BEFORE.json')})
        assert r.returncode==0
        metadata=verify_manifest(role,f);assert len(list(dst.rglob('*.wav')))==10
        exact=parity() if role=='h2-arm64' else None
        if exact is not None:assert exact['all10_byte_exact'],'Actual H2/native mismatch; stop before reference.'
        check();verify_native()
        receipt={'role':role,'outputs':10,'original_freeze_sha256':p.sha(OUT/'FROZEN-BEFORE.json'),
          'native_lock_sha256':p.sha(OUT/'NATIVE-PREDICTIONS-FROZEN.json'),'command':cmd,
          'command_returncode':r.returncode,'metadata_checks':metadata,'files':p.inventory(dst)|{str(log):p.sha(log)},
          'gates':gates(role),'previous_role_receipts_sha256':{q:p.sha(OUT/('RENDER-'+q+'.json')) for q in ROLES[:ROLES.index(role)]}}
        if exact is not None:receipt['native_parity']=exact
        p.dump(OUT/('RENDER-'+role+'.json'),receipt);verify_role(role)
    except Exception as e:failure('RENDER-'+role,e);raise

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['check','native','render','verify'])
    parser.add_argument('--role',choices=ROLES);args=parser.parse_args()
    if args.stage=='check':assert args.role is None;check();print('Frozen hashes/plans/inputs verified; no DSP/plugin load.')
    elif args.stage=='native':assert args.role is None;native()
    elif args.stage=='verify':assert args.role is not None;verify_role(args.role);print('Role hashes/meta/parity/gates verified.')
    else:assert args.role is not None;render(args.role)
