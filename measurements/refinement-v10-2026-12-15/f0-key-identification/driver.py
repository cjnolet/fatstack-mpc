#!/usr/bin/env python3
"""Frozen F0/C0 identification stages. check/preflight never load a DSP library."""
import argparse,ctypes,hashlib,json,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.dont_write_bytecode=True
import numpy as np
from scipy.io import wavfile
OUT=Path(__file__).resolve().parent
NAMES=['Output','Fatness','Color','Gain']
ROLES=['h2-arm64','reference']
PROBES=['strong.wav','low.wav']
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def scalar(x):
    if isinstance(x,np.generic):return x.item()
    raise TypeError(type(x).__name__)
def dump(p,x):
    text=json.dumps(x,indent=2,allow_nan=False,default=scalar)+'\n'
    with Path(p).open('x') as f:f.write(text)
def inventory(p):return {str(q):sha(q) for q in sorted(Path(p).rglob('*')) if q.is_file()}
def verify(files):
    for p,h in files.items():assert sha(p)==h,p
def bits(x):return int(np.float32(x).view(np.uint32))
def same_mapping(a,b):
    assert set(a)==set(b)
    assert all(bits(a[k])==bits(b[k]) for k in a),(a,b)
def jobs():
    x=read(OUT/'JOBS.json')
    assert x['conditions_per_role']==12 and x['native_outputs']==12 and x['actual_outputs']==24
    js=x['jobs'];assert len(js)==6
    assert {(j['rate'],j['gain_name']) for j in js}=={(r,g) for r in [44100,48000,96000] for g in ['G0','G36']}
    for j in js:
        r=j['rate'];assert j['block']==128
        assert j['prefix_frames']==((8*r+255)//256)*256
        assert j['prefix_frames']%256==0
        assert j['live_frames']==2*r and j['tail_frames']==round(.25*r)
        assert j['frames']==j['prefix_frames']+j['live_frames']+j['tail_frames']
        assert j['probes']==PROBES
        assert {q.name for q in Path(j['input']).iterdir()}==set(PROBES)
        assert read(j['own_plan'])=={'cases':[j['own_case']]}
        assert read(j['reference_plan'])=={'cases':[j['reference_case']]}
        assert not j['own_case'].get('events') and not j['reference_case'].get('events')
        g=.5 if j['gain_name']=='G0' else 1.
        same_mapping(j['own_case']['parameters'],{'Output':.8,'Fatness':0.,'Color':0.,'Gain':g})
        same_mapping(j['reference_case']['parameters'],{'0':0.,'1':0.,'2':g})
    return js
def records():
    return [dict(j,probe=probe,key=j['name']+'/F0_C0/'+probe) for j in jobs() for probe in PROBES]
def path(role,row):return OUT/'renders'/role/row['key']
def load(p,j):
    r,x=wavfile.read(p);assert r==j['rate'] and x.shape==(j['frames'],2) and x.dtype==np.float32 and np.isfinite(x).all(),str(p)
    return np.ascontiguousarray(x)
def check():
    f=read(OUT/'FROZEN-BEFORE.json');verify(f['files'])
    assert f['raw_source_sha256']=='094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b'
    assert f['native_outputs']==12 and f['actual_outputs']==24
    jobs();return f
def go(stage):
    a=read(OUT/'ROOT-GO.json')
    assert a['frozen_before_sha256']==sha(OUT/'FROZEN-BEFORE.json')
    assert stage in a['stages'],stage
def metric(a,b):
    d=a.astype(np.float64)-b.astype(np.float64);v=np.abs(d)
    return {'max_abs_error_fs':float(np.max(v)),'rmse_fs':float(np.sqrt(np.mean(d*d))),
      'different_words':int(np.count_nonzero(a.view(np.uint32)!=b.view(np.uint32))),
      'channel_words':int(a.size),'byte_exact':a.tobytes()==b.tobytes(),
      'passes_1e_minus6':bool(np.max(v)<=1e-6),
      'maximum_frame_channel':list(map(int,np.unravel_index(np.argmax(v),v.shape)))}
def pair_guards(role):
    """Fixed observation guards, not proprietary-state observations."""
    protocol=read(OUT/'PROTOCOL.json');g=protocol['guards'];rows=[]
    for j in jobs():
        strong=load(path(role,dict(j,key=j['name']+'/F0_C0/strong.wav')),j)
        low=load(path(role,dict(j,key=j['name']+'/F0_C0/low.wav')),j)
        lo,hi=j['denominator_window']
        scaling=[]
        for a,b in j['scaling_guard_windows']:
            scaled=np.asarray(low[a:b,1]*np.float32(32),np.float32)
            scaling.append({'frames':[a,b],
              'right_strong_exact32x_low':strong[a:b,1].tobytes()==scaled.tobytes(),
              'left_strong_exact_low':strong[a:b,0].tobytes()==low[a:b,0].tobytes()})
        low_peak=float(np.max(np.abs(low)));left_peak=float(np.max(np.abs(strong[:,0])))
        minimum=float(np.min(np.abs(low[lo:hi,0])))
        item={'job':j['name'],'low_complete_stereo_peak_fs':low_peak,
              'strong_complete_left_peak_fs':left_peak,'low_left_denominator_min_fs':minimum,
              'denominator_frames':[lo,hi],'scaling_guards':scaling}
        item['passes']={'low_complete_below_point4':low_peak<g['low_complete_stereo_peak_below_fs'],
            'strong_left_below_point8':left_peak<g['strong_complete_left_peak_below_fs'],
            'denominator_above_1e_minus6':minimum>g['low_left_denominator_above_fs'],
            'settled_power2_right_relation':all(x['right_strong_exact32x_low'] for x in scaling),
            'settled_uncompressed_left_relation':all(x['left_strong_exact_low'] for x in scaling)}
        item['all_pass']=all(item['passes'].values());rows.append(item)
    return {'role':role,'rows':rows,'all_pass':all(r['all_pass'] for r in rows),
      'interpretation':protocol['guard_interpretation']}
def failure(stage,error):
    q=OUT/(stage+'-FAILURE.json')
    if not q.exists():dump(q,{'stage':stage,'exception':repr(error),'existing_outputs_preserved':inventory(OUT/'renders')})
def verify_native():
    check();x=read(OUT/'NATIVE-PREDICTIONS-FROZEN.json')
    assert x['original_freeze_sha256']==sha(OUT/'FROZEN-BEFORE.json')
    assert x['actual_outputs_absent_at_publication'] is True
    verify(x['files']);assert len(x['records'])==12
    assert {r['key'] for r in x['records']}=={r['key'] for r in records()}
    for item in x['records']:
        row=next(r for r in records() if r['key']==item['key'])
        assert hashlib.sha256(load(path('native-h2',row),row).tobytes()).hexdigest()==item['raw_audio_sha256']
    assert pair_guards('native-h2')==x['pair_guards']
    assert x['pair_guards']['all_pass'],'Native instrument guard failure: stop before actual'
    return x
def native():
    f=check();go('native')
    assert not (OUT/'renders').exists() and not (OUT/'NATIVE-PREDICTIONS-FROZEN.json').exists()
    try:
        lib=ctypes.CDLL(f['bindings']['native_h2']);api=lib.render_schedule
        floats=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS')
        ints=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
        api.argtypes=[ctypes.c_int,floats,floats,floats,ctypes.c_int,ints,floats,ctypes.c_int,ctypes.c_double]
        api.restype=ctypes.c_int
        published=[]
        for row in records():
            x=load(Path(row['input'])/row['probe'],row);y=np.full(x.shape,np.nan,np.float32)
            initial=np.ascontiguousarray([row['own_case']['parameters'][n] for n in NAMES],np.float32)
            status=api(len(x),x,y,initial,0,np.empty(0,np.int32),np.empty((0,4),np.float32),128,float(row['rate']))
            assert status==0 and np.isfinite(y).all(),(row['key'],status)
            dst=path('native-h2',row);dst.parent.mkdir(parents=True,exist_ok=True);assert not dst.exists()
            wavfile.write(dst,row['rate'],y);assert load(dst,row).tobytes()==y.tobytes()
            published.append({'key':row['key'],'file':str(dst),'sha256':sha(dst),
                'raw_audio_sha256':hashlib.sha256(y.tobytes()).hexdigest(),'status':status})
            print('native-h2',row['key'],flush=True)
        check();assert not any((OUT/'renders'/r).exists() for r in ROLES)
        guards=pair_guards('native-h2')
        dump(OUT/'NATIVE-PREDICTIONS-FROZEN.json',{'original_freeze_sha256':sha(OUT/'FROZEN-BEFORE.json'),
          'actual_outputs_absent_at_publication':True,'records':published,
          'files':inventory(OUT/'renders/native-h2'),'pair_guards':guards,
          'fresh_instance_per_input':True,'source_unchanged':True})
        verify_native()
    except Exception as e:failure('NATIVE',e);raise
def verify_manifest(role,j,f):
    folder=OUT/'renders'/role/j['name']/'F0_C0';p=folder/'manifest.json';m=read(p)
    plugin=f['bindings']['reference_bundle' if role=='reference' else 'h2_bundle']
    assert Path(m['plugin']).resolve()==Path(plugin).resolve()
    assert m['plugin_name']==('SausageFattener' if role=='reference' else 'Fatstack')
    assert m['plugin_version']==('1.4.1.0' if role=='reference' else '0.2.9')
    assert m['host']=='JUCE 8.0.12' and m['sample_rate']==j['rate'] and m['buffer_size']==128
    assert m['warmup_cycles']==0 and m['latency_compensation'] is False and m['automation_events']==[]
    expected=j['reference_case' if role=='reference' else 'own_case']['parameters']
    same_mapping(m['normalized_parameters'],expected)
    public=m['actual_parameters'];assert len({v['index'] for v in public})==len(public)
    expected_ids=f['public_parameter_ids'][role]
    assert [str(v['id']) for v in public]==expected_ids
    for name,value in expected.items():
        match=[v for v in public if v['id']==name or v['name']==name]
        assert len(match)==1 and bits(match[0]['normalized'])==bits(value),(role,j['name'],name)
    if role!='reference':
        assert all(bits(v['normalized'])==bits(0.) for v in public if v['name'] in ['Bypass','Program'])
    assert len(m['files'])==2 and {v['file'] for v in m['files']}==set(PROBES)
    assert {q.name for q in folder.glob('*.wav')}==set(PROBES) and not list(folder.glob('*.tmp*'))
    for v in m['files']:
        assert v['frames']==j['frames'] and v['latency_samples']==0
        assert Path(v['input']).resolve()==(Path(j['input'])/v['file']).resolve()
        x=load(folder/v['file'],j)
        assert bits(v['peak'])==bits(np.max(np.abs(x)))
        assert np.isclose(v['rms'],np.sqrt(np.mean(x.astype(np.float64)**2)),rtol=1e-10,atol=1e-18)
    return {'manifest':str(p),'sha256':sha(p),'initial_public_words_exact':True,
      'source_identity_ids_rate_frames_no_events_no_warmup_no_latency_verified':True}
def parity():
    rows=[{'key':r['key'],'metric':metric(load(path('h2-arm64',r),r),load(path('native-h2',r),r))} for r in records()]
    return {'rows':rows,'all12_byte_exact':all(r['metric']['byte_exact'] for r in rows),
            'channel_words':sum(r['metric']['channel_words'] for r in rows)}
def verify_role(role):
    f=check();verify_native();x=read(OUT/('RENDER-'+role+'.json'))
    assert x['original_freeze_sha256']==sha(OUT/'FROZEN-BEFORE.json')
    assert x['native_lock_sha256']==sha(OUT/'NATIVE-PREDICTIONS-FROZEN.json')
    assert x['role']==role and x['outputs']==12
    verify(x['files']);assert len(x['runs'])==6 and all(r['returncode']==0 for r in x['runs'])
    assert {r['job'] for r in x['runs']}=={j['name'] for j in jobs()}
    assert len(list((OUT/'renders'/role).rglob('*.wav')))==12
    for j in jobs():verify_manifest(role,j,f)
    if role=='h2-arm64':assert parity()==x['native_parity'] and x['native_parity']['all12_byte_exact']
    assert pair_guards(role)==x['pair_guards']
    if role=='h2-arm64':assert x['pair_guards']['all_pass'],'Actual H2 instrument guard failure'
    assert x['previous_role_receipts_sha256']=={r:sha(OUT/('RENDER-'+r+'.json')) for r in ROLES[:ROLES.index(role)]}
    return x
def render(role):
    f=check();go(role);verify_native()
    for previous in ROLES[:ROLES.index(role)]:verify_role(previous)
    dst=OUT/'renders'/role;assert not dst.exists() and not (OUT/('RENDER-'+role+'.json')).exists()
    if role=='h2-arm64':assert not (OUT/'renders/reference').exists()
    dst.mkdir(parents=True)
    plugin=f['bindings']['reference_bundle' if role=='reference' else 'h2_bundle']
    def one(j):
        cmd=['/usr/bin/arch','-arm64',f['bindings']['host'],'--plugin',plugin,'--input',j['input'],
            '--output',str(dst/j['name']),'--plan',j['reference_plan' if role=='reference' else 'own_plan'],
            '--sample-rate',str(j['rate']),'--block-size','128']
        log=OUT/(role+'-'+j['name']+'.log')
        with log.open('x') as stream:r=subprocess.run(cmd,stdout=stream,stderr=subprocess.STDOUT)
        return {'job':j['name'],'command':cmd,'returncode':r.returncode,'log':str(log),'log_sha256':sha(log)}
    try:
        with ThreadPoolExecutor(max_workers=2) as pool:runs=list(pool.map(one,jobs()))
        dump(OUT/('RENDER-'+role+'-ATTEMPT.json'),{'runs':runs,'original_freeze_sha256':sha(OUT/'FROZEN-BEFORE.json')})
        assert all(r['returncode']==0 for r in runs)
        metadata=[verify_manifest(role,j,f) for j in jobs()]
        assert len(list(dst.rglob('*.wav')))==12
        p=parity() if role=='h2-arm64' else None
        if p is not None:assert p['all12_byte_exact'],'Actual H2/native mismatch: stop before reference'
        check();verify_native()
        guards=pair_guards(role)
        receipt={'role':role,'outputs':12,'original_freeze_sha256':sha(OUT/'FROZEN-BEFORE.json'),
          'native_lock_sha256':sha(OUT/'NATIVE-PREDICTIONS-FROZEN.json'),'runs':runs,'metadata_checks':metadata,
          'files':inventory(dst)|{r['log']:r['log_sha256'] for r in runs},'pair_guards':guards,
          'previous_role_receipts_sha256':{r:sha(OUT/('RENDER-'+r+'.json')) for r in ROLES[:ROLES.index(role)]}}
        if p is not None:receipt['native_parity']=p
        dump(OUT/('RENDER-'+role+'.json'),receipt);verify_role(role)
        if role=='h2-arm64':assert guards['all_pass'],'Actual H2 instrument guard failure: stop before reference'
    except Exception as e:failure('RENDER-'+role,e);raise
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('stage',choices=['preflight','check','native','render'])
    a.add_argument('--role',choices=ROLES);args=a.parse_args()
    if args.stage=='preflight':
        assert args.role is None and not (OUT/'renders').exists()
        for r in records():load(Path(r['input'])/r['probe'],r)
        print('12inputconditions/6jobs verified; no DSP/native/plugin output.')
    elif args.stage=='check':
        assert args.role is None;check();print('Frozen hashes/plans verified; no DSP/native/plugin output.')
    elif args.stage=='native':assert args.role is None;native()
    else:assert args.role is not None;render(args.role)

