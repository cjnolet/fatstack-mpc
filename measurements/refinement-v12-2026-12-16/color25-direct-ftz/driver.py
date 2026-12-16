#!/usr/bin/env python3
"""24condition staged execution; root GO required for every DSP/host output."""
import argparse,ctypes,math,subprocess,sys
from pathlib import Path
sys.dont_write_bytecode=True
import numpy as np
from scipy.io import wavfile
import prepare as p
import predicates
OUT=p.OUT;ROLES=['h2-arm64','reference']
def plans(role,j):return p.read(j['reference_plan' if role=='reference' else 'own_plan'])['cases']
def path(role,r):return OUT/'renders'/role/r['key']
def same(a,b):
    assert set(a)==set(b)
    assert all(p.bits(a[k])==p.bits(b[k]) for k in a),(a,b)
def check():
    f=p.read(OUT/'FROZEN-BEFORE.json');p.verify(f['files'])
    assert f['conditions_per_role']==24 and f['raw_source_sha256']==p.RAW_SHA
    assert p.sha(p.CANONICAL/'plugins/Fatstack/src/Fatstack.cpp')==p.RAW_SHA
    assert p.read(OUT/'PROTOCOL.json')==p.protocol()
    js=p.jobs();assert [j['name'] for j in js]==['main-cold','negative-cold','main-silent-first','negative-silent-first']
    assert len(p.records())==24
    for j in js:
        assert j['frames']==j['prefix']+p.SUFFIX and j['onset']==j['prefix']+p.ONSET
        assert j['probes']==(p.PROBES if j['kind']=='main' else ['zero.wav'])
        assert {x.name for x in Path(j['input']).iterdir()}==set(j['probes'])
        for role in ROLES:
            cs=plans(role,j);assert [c['name'] for c in cs]==['quarter','eighth']
            for c,(_,_,norm,word) in zip(cs,p.SCALARS):
                color=.25 if j['kind']=='main' else 0.
                expected={'0':0.,'1':color,'2':norm} if role=='reference' else {'Output':.8,'Fatness':0.,'Color':color,'Gain':norm}
                same(c['parameters'],expected);assert p.bits(norm)==word and len(c['events'])==1
                assert c['events'][0]['frame']==j['prefix']+p.NOOP
                same(c['events'][0]['parameters'],{'2' if role=='reference' else 'Gain':norm})
    for row in p.read(OUT/'INPUTS.json')['files']:
        j=next(j for j in js if str(Path(j['input']))==str(Path(row['file']).parent));x=p.load(row['file'],j)
        assert p.rawsha(x)==row['raw_audio_sha256'] and np.all(x[:j['prefix']].view(np.uint32)==0)
    for kind in ['main','negative']:
        cold=next(j for j in js if j['name']==kind+'-cold');silent=next(j for j in js if j['name']==kind+'-silent-first')
        for probe in cold['probes']:
            assert p.load(Path(cold['input'])/probe,cold).tobytes()==p.load(Path(silent['input'])/probe,silent)[silent['prefix']:].tobytes()
    return f
def go(stage):
    a=p.read(OUT/'ROOT-GO.json')
    assert a['frozen_before_sha256']==p.sha(OUT/'FROZEN-BEFORE.json') and stage in a['stages']
def arrays(role):return {(r['name'],r['case'],r['probe']):p.load(path(role,r),r) for r in p.records()}
def gates(role):return predicates.evaluate(role,arrays(role))
def metric(a,b):
    d=a.astype(np.float64)-b.astype(np.float64);v=np.abs(d);rms=float(np.sqrt(np.mean(d*d)))
    rr=float(np.sqrt(np.mean(b.astype(np.float64)**2)))
    au,bu=a.view(np.uint32),b.view(np.uint32)
    ar=np.where(au&0x80000000,np.bitwise_not(au),au^0x80000000).astype(np.int64)
    br=np.where(bu&0x80000000,np.bitwise_not(bu),bu^0x80000000).astype(np.int64)
    return {'max_FS':float(v.max()),'RMS_FS':rms,'reference_RMS_FS':rr,
      'relative_RMS_db':20*math.log10(rms/rr) if rms and rr else None,
      'equal_words':int(np.count_nonzero(au==bu)),'words':int(a.size),'byte_exact':a.tobytes()==b.tobytes(),
      'max_ordered_float_word_distance_including_zeros':int(np.max(abs(ar-br))),
      'count_above_1e_minus6':int(np.count_nonzero(v>1e-6)),'passes_1e_minus6':bool(v.max()<=1e-6),
      'maximum_frame_channel':list(map(int,np.unravel_index(np.argmax(v),v.shape)))}
def failure(stage,error):
    q=OUT/(stage+'-FAILURE.json')
    if not q.exists():p.dump(q,{'stage':stage,'exception':repr(error),'outputs_preserved':p.inventory(OUT/'renders')})
def verify_native():
    check();n=p.read(OUT/'NATIVE-PREDICTIONS-FROZEN.json')
    assert n['source_freeze_sha256']==p.sha(OUT/'FROZEN-BEFORE.json') and n['actual_outputs_absent_at_publication']
    assert n['outputs']==24 and len(n['records'])==24;p.verify(n['files'])
    assert {x['key'] for x in n['records']}=={r['key'] for r in p.records()}
    for r in p.records():
        q=next(x for x in n['records'] if x['key']==r['key'])
        assert p.rawsha(p.load(path('native-h2',r),r))==q['raw_audio_sha256']
    assert gates('native-h2')==n['gates'] and n['gates']['all_pass'],'Nativeinstrumentfailure; stopbeforeactual.'
    return n
def native():
    f=check();go('native');assert not(OUT/'renders').exists()
    try:
        lib=ctypes.CDLL(f['bindings']['native_h2']);api=lib.render_schedule
        fs=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');ints=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
        api.argtypes=[ctypes.c_int,fs,fs,fs,ctypes.c_int,ints,fs,ctypes.c_int,ctypes.c_double];api.restype=ctypes.c_int
        written=[]
        for r in p.records():
            call=next(c for c in r['native_calls'] if c['case']==r['case']);x=p.load(Path(r['input'])/r['probe'],r)
            y=np.full(x.shape,np.nan,np.float32)
            initial=np.ascontiguousarray(call['initial'],np.float32);ef=np.ascontiguousarray(call['event_frames'],np.int32)
            ev=np.ascontiguousarray(call['event_values'],np.float32)
            status=api(r['frames'],x,y,initial,1,ef,ev,p.BLOCK,float(p.RATE))
            assert status==0 and np.isfinite(y).all(),(r['key'],status)
            dst=path('native-h2',r);dst.parent.mkdir(parents=True,exist_ok=True);assert not dst.exists()
            wavfile.write(dst,p.RATE,y);assert p.load(dst,r).tobytes()==y.tobytes()
            written.append({'key':r['key'],'path':str(dst),'sha256':p.sha(dst),'raw_audio_sha256':p.rawsha(y),'status':status})
            print('native-h2',r['key'],flush=True)
        check();assert not any((OUT/'renders'/role).exists() for role in ROLES)
        p.dump(OUT/'NATIVE-PREDICTIONS-FROZEN.json',{'source_freeze_sha256':p.sha(OUT/'FROZEN-BEFORE.json'),
          'outputs':24,'records':written,'files':p.inventory(OUT/'renders/native-h2'),
          'actual_outputs_absent_at_publication':True,'gates':gates('native-h2'),'fresh_instance_per_call':True})
        verify_native()
    except Exception as e:failure('NATIVE',e);raise
def verify_manifest(role,j,f):
    out=[]
    for c in plans(role,j):
        folder=OUT/'renders'/role/j['name']/c['name'];q=folder/'manifest.json';a=p.read(q)
        plugin=f['bindings']['reference_bundle' if role=='reference' else 'h2_bundle']
        assert Path(a['plugin']).resolve()==Path(plugin).resolve()
        assert a['plugin_name']==('SausageFattener' if role=='reference' else 'Fatstack')
        assert a['plugin_version']==('1.4.1.0' if role=='reference' else '0.2.9')
        assert a['host']=='JUCE 8.0.12' and a['sample_rate']==p.RATE and a['buffer_size']==p.BLOCK
        assert a['warmup_cycles']==0 and a['latency_compensation'] is False
        same(a['normalized_parameters'],c['parameters']);assert len(a['automation_events'])==1
        assert a['automation_events'][0]['frame']==j['prefix']+p.NOOP
        same(a['automation_events'][0]['parameters'],c['events'][0]['parameters'])
        pub=a['actual_parameters'];assert [str(x['id']) for x in pub]==f['public_parameter_ids'][role]
        assert len({x['index'] for x in pub})==len(pub)
        for name,value in c['parameters'].items():
            hits=[x for x in pub if x['id']==name or x['name']==name]
            assert len(hits)==1 and p.bits(hits[0]['normalized'])==p.bits(value),(role,j['name'],name)
        if role=='h2-arm64':assert all(p.bits(x['normalized'])==0 for x in pub if x['name'] in ['Bypass','Program'])
        assert len(a['files'])==len(j['probes']) and {x['file'] for x in a['files']}==set(j['probes'])
        assert {x.name for x in folder.glob('*.wav')}==set(j['probes']) and not list(folder.glob('*.tmp*'))
        for item in a['files']:
            assert item['frames']==j['frames'] and item['latency_samples']==0
            assert Path(item['input']).resolve()==(Path(j['input'])/item['file']).resolve()
            x=p.load(folder/item['file'],j);assert p.bits(item['peak'])==p.bits(np.max(np.abs(x)))
            assert math.isclose(item['rms'],float(np.sqrt(np.mean(x.astype(float)**2))),rel_tol=1e-10,abs_tol=1e-18)
        out.append({'job':j['name'],'case':c['name'],'manifest':str(q),'sha256':p.sha(q),'metadata_pass':True})
    return out
def parity():
    rows=[{'key':r['key'],'metric':metric(p.load(path('h2-arm64',r),r),p.load(path('native-h2',r),r))} for r in p.records()]
    return {'rows':rows,'all24_byte_exact':all(x['metric']['byte_exact'] for x in rows),
      'words':sum(x['metric']['words'] for x in rows)}
def verify_role(role):
    f=check();verify_native();a=p.read(OUT/('RENDER-'+role+'.json'))
    assert a['source_freeze_sha256']==p.sha(OUT/'FROZEN-BEFORE.json')
    assert a['native_lock_sha256']==p.sha(OUT/'NATIVE-PREDICTIONS-FROZEN.json')
    assert a['role']==role and a['outputs']==24 and len(a['runs'])==4 and all(x['returncode']==0 for x in a['runs'])
    p.verify(a['files']);assert len(list((OUT/'renders'/role).rglob('*.wav')))==24
    assert [x for j in p.jobs() for x in verify_manifest(role,j,f)]==a['metadata']
    assert gates(role)==a['gates']
    if role=='h2-arm64':
        assert parity()==a['native_parity'] and a['native_parity']['all24_byte_exact']
        assert a['gates']['all_pass'],'ActualH2instrumentfailure; stopbeforeref.'
    assert a['prior_receipts_sha256']=={q:p.sha(OUT/('RENDER-'+q+'.json')) for q in ROLES[:ROLES.index(role)]}
    return a
def render(role):
    f=check();go(role);verify_native()
    for old in ROLES[:ROLES.index(role)]:verify_role(old)
    dst=OUT/'renders'/role;assert not dst.exists()
    runs=[]
    try:
        for j in p.jobs():
            cmd=['/usr/bin/arch','-arm64',f['bindings']['host'],'--plugin',f['bindings']['reference_bundle' if role=='reference' else 'h2_bundle'],
              '--input',j['input'],'--output',str(dst/j['name']),'--plan',j['reference_plan' if role=='reference' else 'own_plan'],
              '--sample-rate',str(p.RATE),'--block-size',str(p.BLOCK)]
            log=OUT/(role+'-'+j['name']+'.log');dst.parent.mkdir(parents=True,exist_ok=True)
            with log.open('x') as stream:r=subprocess.run(cmd,stdout=stream,stderr=subprocess.STDOUT)
            item={'job':j['name'],'command':cmd,'returncode':r.returncode,'log':str(log),'log_sha256':p.sha(log)}
            runs.append(item);p.dump(OUT/('RENDER-'+role+'-'+j['name']+'-ATTEMPT.json'),item)
            assert r.returncode==0
        metadata=[x for j in p.jobs() for x in verify_manifest(role,j,f)]
        assert len(list(dst.rglob('*.wav')))==24
        exact=parity() if role=='h2-arm64' else None
        if exact is not None:assert exact['all24_byte_exact'],'ActualH2/native mismatch; stopbeforeref.'
        check();verify_native()
        receipt={'role':role,'outputs':24,'source_freeze_sha256':p.sha(OUT/'FROZEN-BEFORE.json'),
          'native_lock_sha256':p.sha(OUT/'NATIVE-PREDICTIONS-FROZEN.json'),'runs':runs,'metadata':metadata,
          'files':p.inventory(dst)|{r['log']:r['log_sha256'] for r in runs},'gates':gates(role),
          'prior_receipts_sha256':{q:p.sha(OUT/('RENDER-'+q+'.json')) for q in ROLES[:ROLES.index(role)]}}
        if exact is not None:receipt['native_parity']=exact
        p.dump(OUT/('RENDER-'+role+'.json'),receipt);verify_role(role)
    except Exception as e:failure('RENDER-'+role,e);raise
def analyze():
    check();verify_role('h2-arm64');refreceipt=verify_role('reference')
    rows=[];interventions=[]
    for r in p.records():
        a=p.load(path('h2-arm64',r),r);b=p.load(path('reference',r),r)
        windows=[('prime',r['prefix'],r['prime_end']),('postprime_preprobe',r['prime_end'],r['onset']),
          ('probe',r['onset'],r['window_end']),('extra_tail',r['window_end'],r['frames'])]
        if r['prefix']:windows.insert(0,('prefix',0,r['prefix']))
        rows.append({'key':r['key'],'kind':r['kind'],'history':r['history'],'scalar':r['case'],'probe':r['probe'],
          'complete_raw_stereo':metric(a,b),'per_channel':[metric(a[:,ch],b[:,ch]) for ch in range(2)],
          'windows':{name:metric(a[lo:hi],b[lo:hi]) for name,lo,hi in windows}})
        if r['history']=='silent-first':
            cold=next(c for c in p.records() if c['kind']==r['kind'] and c['history']=='cold' and c['case']==r['case'] and c['probe']==r['probe'])
            interventions.append({'kind':r['kind'],'scalar':r['case'],'probe':r['probe'],
              'planned_suffix_correspondence_not_fitted_alignment':True,
              'H2':metric(a[r['prefix']:],p.load(path('h2-arm64',cold),cold)),
              'reference':metric(b[r['prefix']:],p.load(path('reference',cold),cold))})
    p.dump(OUT/'RESULTS.json',{'source_freeze_sha256':p.sha(OUT/'FROZEN-BEFORE.json'),
      'main_and_negative_reference_instrument_feasible':refreceipt['gates']['all_pass'],
      'coefficient_extraction_authorized':False,'raw_rows':rows,'reference_gates':refreceipt['gates'],
      'native_actual_baseline_parity':parity(),'cold_silent_interventions':interventions,
      'V11_C1_extraction_failure_unchanged':True,'noDSPformula_fit_or_output_correction':True})
    print({'instrument_feasible':refreceipt['gates']['all_pass'],'coefficient_extraction_authorized':False,'complete_raw_pairs':24})

def adopt_native():
    import shutil
    check();go('adopt-native')
    assert not(OUT/'renders').exists()
    origin=p.PRIOR/'NATIVE-PREDICTIONS-FROZEN.json'
    old=p.read(origin);p.verify(old['files'])
    assert old['gates']['all_pass'] is False
    assert not(p.PRIOR/'renders/reference').exists() and not(p.PRIOR/'renders/h2-arm64').exists()
    records=[]
    for r in p.records():
        src=p.PRIOR/'renders/native-h2'/r['key'];dst=path('native-h2',r)
        dst.parent.mkdir(parents=True,exist_ok=True);assert not dst.exists();shutil.copy2(src,dst)
        assert p.sha(dst)==p.sha(src)
        x=p.load(dst,r)
        records.append({'key':r['key'],'path':str(dst),'sha256':p.sha(dst),'raw_audio_sha256':p.rawsha(x),
            'status':0,'immutable_origin':str(src),'origin_sha256':p.sha(src)})
    p.dump(OUT/'NATIVE-PREDICTIONS-FROZEN.json',{'source_freeze_sha256':p.sha(OUT/'FROZEN-BEFORE.json'),
        'outputs':24,'records':records,'files':p.inventory(OUT/'renders/native-h2'),
        'actual_outputs_absent_at_publication':True,'gates':gates('native-h2'),
        'origin_native_receipt':str(origin),'origin_native_receipt_sha256':p.sha(origin),
        'native_predictions_reused_unchanged':True,'new_native_renderer_or_plugin_load':False,
        'known_native_arithmetic_feasibility_not_blind_prediction':True,'original_failure_remains_immutable':True})
    verify_native()

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['check','adopt-native','native','render','verify','analyze']);parser.add_argument('--role',choices=ROLES);a=parser.parse_args()
    if a.stage=='adopt-native':assert a.role is None;adopt_native()
    elif a.stage=='check':assert a.role is None;check();print('24preparedconditions/hashes verified; noDSP/pluginload.')
    elif a.stage=='native':raise RuntimeError('Use frozen adopt-native; original predictions are reused transparently, not rerendered.')
    elif a.stage=='render':assert a.role is not None;render(a.role)
    elif a.stage=='verify':assert a.role is not None;verify_role(a.role)
    else:assert a.role is None;analyze()
