#!/usr/bin/env python3
"""Isolated detector-input boundary on raw209/H2, reused selection only."""
from pathlib import Path
import ctypes,difflib,hashlib,importlib.util,json,os,shutil,subprocess,sys,time
sys.dont_write_bytecode=True
import numpy as np
from scipy.io import wavfile

OUT=Path(__file__).resolve().parent
V10=OUT.parent;BASE=V10.parent.parent
V9=BASE/'measurements/refinement-v9-2026-12-15'
REPO=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
NAMES=['Output','Fatness','Color','Gain']
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def dump(p,j):
    data=json.dumps(j,indent=2,allow_nan=False)+'\n'
    with Path(p).open('x') as f:f.write(data)
def module(name,p):
    spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def hashes(folder):return {str(p):sha(p) for p in sorted(Path(folder).rglob('*')) if p.is_file()}
def verify(files):
    for p,h in files.items():assert sha(p)==h,p
def params(mapping,previous=None):
    result=np.array([.8,0,0,.5],np.float32) if previous is None else previous.copy()
    for k,v in mapping.items():assert k in NAMES and np.isfinite(v) and 0<=v<=1;result[NAMES.index(k)]=v
    return np.ascontiguousarray(result)
def prepare():
    assert not (OUT/'FROZEN-BEFORE.json').exists()
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip()=='30ac3e959d77d0dabc5dd3a1bf74b753a89833ea'
    assert not subprocess.check_output(['git','status','--porcelain'],cwd=REPO)
    audit=module('v10_audit_deps',V9/'gain-audit/driver.py')
    conf=module('v10_confirm_deps',V9/'gain-inverse-confirmation/driver.py')
    records=[];deps={str(Path(__file__).resolve()):sha(__file__)}
    for mod in (audit,conf):deps[str(Path(mod.__file__))]=sha(mod.__file__)
    for job in audit.jobs():
        deps[str(job['fatstack_plan'])]=sha(job['fatstack_plan']);deps[str(job['reference_plan'])]=sha(job['reference_plan'])
        for case in read(job['fatstack_plan'])['cases']:
            key=f"{job['name']}/{case['name']}/probe.wav"
            records.append({'id':'gain-audit/'+key,'cohort':'v9-gain-audit','family':job['family'],
                'rate':job['rate'],'block':128,'frames':job['frames'],'case':case,
                'input':str(job['input']/'probe.wav'),'reference':str(audit.OUT/'renders/reference'/key),
                'golden_H2':str(V9/'gain-inverse-known64/renders/native-h2'/key)})
    for job in conf.jobs():
        deps[str(job['own_plan'])]=sha(job['own_plan']);deps[str(job['reference_plan'])]=sha(job['reference_plan'])
        for case in read(job['own_plan'])['cases']:
            for probe in ['full.wav','half.wav']:
                key=f"{job['name']}/{case['name']}/{probe}"
                records.append({'id':'confirmation/'+key,'cohort':'v9-confirmation','family':'static-fresh-history',
                    'rate':job['rate'],'block':128,'frames':job['frames'],'case':case,
                    'prefix_frames':job['prefix_frames'],'live_frames':job['live_frames'],
                    'input':str(job['input']/probe),'reference':str(conf.OUT/'renders/reference'/key),
                    'golden_H2':str(conf.OUT/'renders/native-h2'/key)})
    temporal=V10/'dynamics-planning/TEMPORAL-NULL-ROWS.json'
    assert sha(temporal)=='3a983812bc4f8227ce4aefa44b1777a7eabff4fb379c10e9a28b62a0bbd297a5'
    deps[str(temporal)]=sha(temporal)
    for row in read(temporal)['records']:
        for key in ['input','reference']:assert sha(row[key])==row[key+'_sha256']
        records.append({k:row[k] for k in ['id','cohort','rate','block','frames','case','input','reference']}|{'family':'C0-G0-null'})
    assert len(records)==67 and len(set(r['id'] for r in records))==67
    for row in records:
        for key in ['input','reference','golden_H2']:
            if key in row:deps[row[key]]=sha(row[key])
    seed=V9/'gain-parameter-candidate/native209-build'
    for role in ['H0','H1']:
        dst=OUT/'sources'/role;assert not dst.exists();dst.mkdir(parents=True)
        shutil.copytree(seed/'framework',dst/'framework')
        for name in ['bridge.cpp','LICENSE'] :shutil.copy2(seed/name,dst/name)
        for name in ['Fatstack.cpp','FastApproxMath.h','FloatGainMapping.h']:
            shutil.copy2(REPO/'plugins/Fatstack/src'/name,dst/('model.cpp' if name=='Fatstack.cpp' else name))
    h0=(OUT/'sources/H0/model.cpp').read_text()
    assert sha(OUT/'sources/H0/model.cpp')=='094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b'
    old='const double level=std::max(std::abs(a[0][n]),std::abs(a[1][n]))*linear;'
    assert h0.count(old)==1
    replacement='''// Match the float sample already consumed by the compressor audio path.
                // This changes only the detector input, before its existing calibration.
                const double level=identifiedHpPair
                    ?std::max(std::abs(double(measuredAudioFloat(a[0][n]))),
                              std::abs(double(measuredAudioFloat(a[1][n]))))*linear
                    :std::max(std::abs(a[0][n]),std::abs(a[1][n]))*linear;'''
    h1=h0.replace(old,replacement).replace('info.version = 209;','info.version = 210;')
    (OUT/'sources/H1/model.cpp').write_text(h1)
    (OUT/'H1.patch').write_text(''.join(difflib.unified_diff(h0.splitlines(True),h1.splitlines(True),fromfile='raw209/model.cpp',tofile='detector-input-float/model.cpp')))
    dump(OUT/'RECORDS.json',records)
    criteria={'not_product_promotion':'Reused selection; any survivor requires broader safety and separately frozen fresh actual-plugin validation.',
        'primary':'Complete raw float32 stereo at original samples/levels; no fit, normalization, alignment, trim or omitted cases.',
        'gates':{
          'baseline58_exact_prior_H2_goldens':'Every v9 H0 byte matches saved native H2.',
          'all9_temporal_null_H1_exact_H0':'No changed sample word in C0/G0 temporal controls.',
          'ten_static_and_two_quiet_audit_H1_exact_H0':'Preserve all12 exact quiet/static controls.',
          'all42_held_confirmations_exact_H0':'Preserve complete declared1.25..2.25s held windows.',
          'startup_failure_max_and_RMS_strictly_improve':'confirmation/r44100/G4/full.wav',
          'hot_mean_RMS_strictly_improves_each_rate':'Both hot48k/96k mean complete RMS strictly lower.',
          'no_complete_RMS_regression':'Report every exact regression; all67newRMSE<=baseline.',
          'no_maximum_increase_above_1e_minus6':'Every complete maximum<=baseline+1e-6FS.',
          'no_lost_complete_1e_minus6_pass':'Never turn a prior pass into failure.'},
        'prior_overlap':'v8stage-rounding included this boundary on old207 together with other boundaries; scalar-audio-graph kept detector unchanged. This isolates that intervention on current209/H2.',
        'scope':'Only cast the two detector operands using existing measuredAudioFloat in the current identifiedHpPair branch. Buffers/idle/envelope/linear calibration/threshold/pow/audio remain unchanged. Fallback branch unchanged. No fitted constants.'}
    dump(OUT/'CRITERIA-BEFORE.json',criteria)
    deps.update(hashes(OUT/'sources'))
    for p in [OUT/'H1.patch',OUT/'RECORDS.json',OUT/'CRITERIA-BEFORE.json']:deps[str(p)]=sha(p)
    commands={}
    for role in ['H0','H1']:
        src=OUT/'sources'/role
        commands[role]=['/usr/bin/clang++','-std=c++17','-O3','-ffp-contract=off','-fno-fast-math','-DNDEBUG','-arch','arm64','-mmacosx-version-min=11.0','-fvisibility=hidden','-shared','-dynamiclib','-isysroot','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-I'+str(src/'framework'),str(src/'bridge.cpp'),'-o',str(OUT/(role+'.dylib'))]
    dump(OUT/'FROZEN-BEFORE.json',{'status':'BEFORE_COMPILE_OR_ANY_NEW_MODEL_OUTPUT','files':deps,'commands':commands,
        'records':67,'outputs':134,'new_reference_outputs':0,'candidate_version':210,
        'baseline_git':'30ac3e959d77d0dabc5dd3a1bf74b753a89833ea','no_production_UI_or_device_changes':True})
    print(json.dumps({'prepared':67,'freeze_sha256':sha(OUT/'FROZEN-BEFORE.json'),'H1_source_sha256':sha(OUT/'sources/H1/model.cpp')}))
def check():
    frozen=read(OUT/'FROZEN-BEFORE.json');verify(frozen['files']);return frozen
def compile_models():
    frozen=check();receipts=[]
    for role,cmd in frozen['commands'].items():
        assert not (OUT/(role+'.dylib')).exists()
        start=time.time();r=subprocess.run(cmd,capture_output=True,text=True)
        (OUT/(role+'-compile.log')).write_text(r.stdout+r.stderr)
        receipts.append({'role':role,'command':cmd,'returncode':r.returncode,'seconds':time.time()-start,'log_sha256':sha(OUT/(role+'-compile.log'))})
        if r.returncode:dump(OUT/'COMPILE-FAILURE.json',receipts);raise RuntimeError(role)
        receipts[-1]['library_sha256']=sha(OUT/(role+'.dylib'))
    check();dump(OUT/'COMPILED-BEFORE-AUDIO.json',{'source_freeze_sha256':sha(OUT/'FROZEN-BEFORE.json'),'records':receipts})
    print(json.dumps({'compiled':2,'lock_sha256':sha(OUT/'COMPILED-BEFORE-AUDIO.json')}))
def load(path,row):
    rate,x=wavfile.read(path);assert rate==row['rate'] and x.shape==(row['frames'],2) and x.dtype==np.float32 and np.isfinite(x).all();return np.ascontiguousarray(x)
def render():
    check();records=read(OUT/'RECORDS.json');compiled=read(OUT/'COMPILED-BEFORE-AUDIO.json');published=[]
    for role in ['H0','H1']:
        assert sha(OUT/(role+'.dylib'))==next(x['library_sha256'] for x in compiled['records'] if x['role']==role)
        api=ctypes.CDLL(str(OUT/(role+'.dylib'))).render_schedule
        f=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');i=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
        api.argtypes=[ctypes.c_int,f,f,f,ctypes.c_int,i,f,ctypes.c_int,ctypes.c_double];api.restype=ctypes.c_int
        for ix,row in enumerate(records):
            x=load(row['input'],row);y=np.full(x.shape,np.nan,np.float32)
            initial=params(row['case']['parameters']);current=initial;frames=[];values=[]
            for event in row['case'].get('events',[]):
                current=params(event['parameters'],current);frames.append(event['frame']);values.append(current.copy())
            frame_values=np.ascontiguousarray(frames,np.int32);event_values=np.ascontiguousarray(np.array(values,np.float32).reshape((-1,4)))
            status=api(len(x),x,y,initial,len(frames),frame_values,event_values,row['block'],float(row['rate']))
            assert status==0 and np.isfinite(y).all()
            dst=OUT/'renders'/role/(row['id']+'.wav');assert not dst.exists();dst.parent.mkdir(parents=True,exist_ok=True)
            wavfile.write(dst,row['rate'],y)
            if role=='H0' and 'golden_H2' in row:assert y.tobytes()==load(row['golden_H2'],row).tobytes(),row['id']
            published.append({'role':role,'id':row['id'],'file':str(dst),'sha256':sha(dst),'raw_audio_sha256':hashlib.sha256(y.tobytes()).hexdigest()})
            if ix%10==0:print(role,ix+1,'/',len(records),flush=True)
    check();dump(OUT/'OUTPUTS-FROZEN.json',{'source_freeze_sha256':sha(OUT/'FROZEN-BEFORE.json'),'compiled_lock_sha256':sha(OUT/'COMPILED-BEFORE-AUDIO.json'),'files':{r['file']:r['sha256'] for r in published},'records':published,'all58_H0_exact_H2':True})
def metric(x,y):
    delta=x.astype(float)-y.astype(float);maximum=float(np.max(np.abs(delta)));different=int(np.count_nonzero(x.view(np.uint32)!=y.view(np.uint32)))
    return {'max_abs_error':maximum,'rmse':float(np.sqrt(np.mean(delta*delta))),'different_words':different,'byte_exact':different==0,'passes_1e_minus6':maximum<=1e-6,'maximum_frame_channel':list(map(int,np.unravel_index(np.argmax(np.abs(delta)),delta.shape)))}
def analyze():
    check();verify(read(OUT/'OUTPUTS-FROZEN.json')['files']);rows=[]
    for row in read(OUT/'RECORDS.json'):
        ref=load(row['reference'],row);h0=load(OUT/'renders/H0'/(row['id']+'.wav'),row);h1=load(OUT/'renders/H1'/(row['id']+'.wav'),row)
        item={'id':row['id'],'cohort':row['cohort'],'family':row['family'],'rate':row['rate'],'H0_reference':metric(h0,ref),'H1_reference':metric(h1,ref),'H1_H0':metric(h1,h0)}
        if row['cohort']=='v9-confirmation':
            start=row['prefix_frames']+round(1.25*row['rate']);end=row['prefix_frames']+round(2.25*row['rate'])
            item['held_H1_H0']=metric(h1[start:end],h0[start:end])
        item['regression']={'RMS':item['H1_reference']['rmse']>item['H0_reference']['rmse'],'maximum':item['H1_reference']['max_abs_error']>item['H0_reference']['max_abs_error'],'exact_words':item['H1_reference']['different_words']>item['H0_reference']['different_words'],'lost_1e_minus6':item['H0_reference']['passes_1e_minus6'] and not item['H1_reference']['passes_1e_minus6']}
        rows.append(item)
    startup=next(r for r in rows if r['id']=='confirmation/r44100/G4/full.wav')
    hot={str(rate):{role:float(np.mean([r[role]['rmse'] for r in rows if r['family']=='hot-events' and r['rate']==rate])) for role in ['H0_reference','H1_reference']} for rate in [48000,96000]}
    gates={
      'baseline58_exact_prior_H2_goldens':True,
      'all9_temporal_null_H1_exact_H0':all(r['H1_H0']['byte_exact'] for r in rows if r['family']=='C0-G0-null'),
      'ten_static_and_two_quiet_audit_H1_exact_H0':all(r['H1_H0']['byte_exact'] for r in rows if r['cohort']=='v9-gain-audit' and r['family'] in ['static','quiet-events']),
      'all42_held_confirmations_exact_H0':all(r['held_H1_H0']['byte_exact'] for r in rows if 'held_H1_H0' in r),
      'startup_failure_max_and_RMS_strictly_improve':all(startup['H1_reference'][key]<startup['H0_reference'][key] for key in ['max_abs_error','rmse']),
      'hot_mean_RMS_strictly_improves_each_rate':all(v['H1_reference']<v['H0_reference'] for v in hot.values()),
      'no_complete_RMS_regression':not any(r['regression']['RMS'] for r in rows),
      'no_maximum_increase_above_1e_minus6':all(r['H1_reference']['max_abs_error']<=r['H0_reference']['max_abs_error']+1e-6 for r in rows),
      'no_lost_complete_1e_minus6_pass':not any(r['regression']['lost_1e_minus6'] for r in rows)}
    summary={role:{'recordings':len(rows),'passes_1e_minus6':sum(r[role]['passes_1e_minus6'] for r in rows),'byte_exact':sum(r[role]['byte_exact'] for r in rows),'mean_rmse':float(np.mean([r[role]['rmse'] for r in rows])),'worst_maximum':max(r[role]['max_abs_error'] for r in rows)} for role in ['H0_reference','H1_reference']}
    dump(OUT/'RESULTS.json',{'scope':'REUSED_NATIVE_SELECTION_NOT_ACTUAL_PLUGIN_OR_FRESH_VALIDATION','gates':gates,'all_gates_pass':all(gates.values()),'summary':summary,'hot_means':hot,'targeted_startup':startup,'regressions':[r for r in rows if any(r['regression'].values())],'rows':rows})
    print(json.dumps({'gates':gates,'summary':summary,'hot_means':hot,'target_startup':startup},indent=2))
if __name__=='__main__':
    {'prepare':prepare,'compile':compile_models,'render':render,'analyze':analyze}[sys.argv[1]]()
