#!/usr/bin/env python3
"""Frozen partial numerical trial; native compilation never loads a model."""
import argparse,ctypes,hashlib,json,subprocess,sys
from pathlib import Path
sys.dont_write_bytecode=True
import numpy as np
from scipy.io import wavfile
OUT=Path(__file__).resolve().parent;NAMES=['Output','Fatness','Color','Gain']
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):
    def scalar(v):
        if isinstance(v,np.generic):return v.item()
        raise TypeError(type(v).__name__)
    text=json.dumps(x,indent=2,allow_nan=False,default=scalar)+'\n'
    with Path(p).open('x') as f:f.write(text)
def inventory(p):return {str(q):sha(q) for q in sorted(Path(p).rglob('*')) if q.is_file()}
def verify(files):
    for p,h in files.items():assert sha(p)==h,p
def records():
    rows=read(OUT/'RECORDS.json')
    assert len(rows)==88 and len({r['id'] for r in rows})==88
    assert sum(r.get('golden_H0') is not None for r in rows)==79
    return rows
def check():
    f=read(OUT/'FROZEN-BEFORE-BUILD.json');verify(f['files']);records();return f
def output(role,row):return OUT/'renders'/role/(row['id']+'.wav')
def load(p,row):
    rate,a=wavfile.read(p);assert rate==row['rate'] and a.shape==(row['frames'],2) and a.dtype==np.float32 and np.isfinite(a).all(),str(p)
    return np.ascontiguousarray(a)
def params(mapping,previous=None):
    a=np.array([.8,0,0,.5],np.float32) if previous is None else previous.copy()
    for k,v in mapping.items():assert k in NAMES and np.isfinite(v) and 0<=v<=1;a[NAMES.index(k)]=v
    return np.ascontiguousarray(a)
def compile_candidate():
    f=check();assert not (OUT/'H1.dylib').exists() and not (OUT/'COMPILED-BEFORE-OUTPUT.json').exists()
    assert not (OUT/'renders').exists()
    result=subprocess.run(f['H1_compile_command'],capture_output=True,text=True)
    log=OUT/'H1-compile.log'
    with log.open('x') as stream:stream.write(result.stdout+result.stderr)
    receipt={'source_freeze_sha256':sha(OUT/'FROZEN-BEFORE-BUILD.json'),'command':f['H1_compile_command'],
      'returncode':result.returncode,'log_sha256':sha(log),'no_library_load_or_audio':True}
    if result.returncode:
        dump(OUT/'COMPILE-FAILURE.json',receipt);raise RuntimeError('H1 compile failed')
    check();receipt['H1_library_sha256']=sha(OUT/'H1.dylib')
    receipt['H0_reused_library']=read(OUT/'ARTIFACT-BINDINGS.json')['H0_library']
    receipt['H0_reused_library_sha256']=sha(receipt['H0_reused_library'])
    dump(OUT/'COMPILED-BEFORE-OUTPUT.json',receipt)
    print('CompilelockSHA',sha(OUT/'COMPILED-BEFORE-OUTPUT.json'),'STOPbeforemodelload/audio/rootGO')
def compiled():
    check();x=read(OUT/'COMPILED-BEFORE-OUTPUT.json')
    assert x['source_freeze_sha256']==sha(OUT/'FROZEN-BEFORE-BUILD.json') and x['returncode']==0
    assert sha(OUT/'H1.dylib')==x['H1_library_sha256']
    assert sha(OUT/'H1-compile.log')==x['log_sha256']
    assert sha(x['H0_reused_library'])==x['H0_reused_library_sha256']
    return x
def go(stage):
    a=read(OUT/'ROOT-GO.json')
    assert a['source_freeze_sha256']==sha(OUT/'FROZEN-BEFORE-BUILD.json')
    assert a['compiled_lock_sha256']==sha(OUT/'COMPILED-BEFORE-OUTPUT.json')
    assert stage in a['stages'],stage
def failure(stage,error,extra=None):
    p=OUT/(stage+'-FAILURE.json')
    if not p.exists():dump(p,{'stage':stage,'exception':repr(error),'extra':extra,
        'outputs_preserved':inventory(OUT/'renders'),'no_rerender':True})
def verify_role(role):
    f=check();c=compiled();x=read(OUT/('RENDER-'+role+'.json'))
    assert x['role']==role and len(x['records'])==88
    assert x['source_freeze_sha256']==sha(OUT/'FROZEN-BEFORE-BUILD.json')
    assert x['compiled_lock_sha256']==sha(OUT/'COMPILED-BEFORE-OUTPUT.json')
    verify(x['files']);assert len(list((OUT/'renders'/role).rglob('*.wav')))==88
    assert {r['id'] for r in x['records']}=={r['id'] for r in records()}
    goldens=0
    for row in records():
        m=next(v for v in x['records'] if v['id']==row['id'])
        a=load(output(role,row),row);assert hashlib.sha256(a.tobytes()).hexdigest()==m['raw_audio_sha256']
        if role=='H0' and row.get('golden_H0'):
            assert a.tobytes()==load(row['golden_H0'],row).tobytes(),row['id'];goldens+=1
    if role=='H0':assert goldens==79 and x['all79_H0_goldens_exact']
    return x
def render(role):
    check();c=compiled();go('render-'+role)
    assert not (OUT/'renders'/role).exists() and not (OUT/('RENDER-'+role+'.json')).exists()
    if role=='H0':assert not (OUT/'renders/H1').exists()
    else:verify_role('H0')
    library=c['H0_reused_library'] if role=='H0' else str(OUT/'H1.dylib')
    try:
        lib=ctypes.CDLL(library);api=lib.render_schedule
        f=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');i=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
        api.argtypes=[ctypes.c_int,f,f,f,ctypes.c_int,i,f,ctypes.c_int,ctypes.c_double];api.restype=ctypes.c_int
        published=[];goldens=0
        for row in records():
            a=load(row['input'],row);b=np.full(a.shape,np.nan,np.float32)
            initial=params(row['case']['parameters']);current=initial;frames=[];values=[]
            for event in row['case'].get('events',[]):
                current=params(event['parameters'],current);frames.append(event['frame']);values.append(current.copy())
            ef=np.ascontiguousarray(frames,np.int32);ev=np.ascontiguousarray(np.asarray(values,np.float32).reshape((-1,4)))
            status=api(len(a),a,b,initial,len(frames),ef,ev,row['block'],float(row['rate']))
            if status!=0 or not np.isfinite(b).all():
                failure('RENDER-'+role,RuntimeError('nonfinite/status'),{'id':row['id'],'status':status,'nonfinite_words':int(np.count_nonzero(~np.isfinite(b)))})
                raise RuntimeError(row['id'])
            p=output(role,row);assert not p.exists();p.parent.mkdir(parents=True,exist_ok=True);wavfile.write(p,row['rate'],b)
            assert load(p,row).tobytes()==b.tobytes()
            if role=='H0' and row.get('golden_H0'):
                assert b.tobytes()==load(row['golden_H0'],row).tobytes(),row['id'];goldens+=1
            published.append({'id':row['id'],'file':str(p),'sha256':sha(p),'raw_audio_sha256':hashlib.sha256(b.tobytes()).hexdigest()})
        check();compiled()
        if role=='H0':assert goldens==79
        dump(OUT/('RENDER-'+role+'.json'),{'role':role,'source_freeze_sha256':sha(OUT/'FROZEN-BEFORE-BUILD.json'),
          'compiled_lock_sha256':sha(OUT/'COMPILED-BEFORE-OUTPUT.json'),'library':library,'library_sha256':sha(library),
          'records':published,'files':inventory(OUT/'renders'/role),'all88_finite':True,
          'all79_H0_goldens_exact':goldens==79 if role=='H0' else None,
          'H0_receipt_sha256':sha(OUT/'RENDER-H0.json') if role=='H1' else None})
        verify_role(role);print(role,'88outputslocked')
    except Exception as error:failure('RENDER-'+role,error);raise
def metric(a,b):
    d=a.astype(np.float64)-b.astype(np.float64);v=np.abs(d);different=int(np.count_nonzero(a.view(np.uint32)!=b.view(np.uint32)))
    return {'max_abs_error_fs':float(v.max()),'rmse_fs':float(np.sqrt(np.mean(d*d))),
      'different_words':different,'channel_words':int(a.size),'byte_exact':different==0,
      'passes_1e_minus6':bool(v.max()<=1e-6),'maximum_frame_channel':list(map(int,np.unravel_index(v.argmax(),v.shape)))}
def analyze():
    check();compiled();go('analyze')
    for role in ['H0','H1']:verify_role(role)
    rows=[]
    for row in records():
        ref=load(row['reference'],row);a=load(output('H0',row),row);b=load(output('H1',row),row)
        x={'id':row['id'],'cohort':row['cohort'],'family':row['family'],'rate':row['rate'],
          'H0_reference':metric(a,ref),'H1_reference':metric(b,ref),'H1_H0':metric(b,a)}
        if row['cohort']=='v9-confirmation':
            lo=row['prefix_frames']+round(1.25*row['rate']);hi=row['prefix_frames']+round(2.25*row['rate'])
            x['held_H1_H0']=metric(b[lo:hi],a[lo:hi])
        old,new=x['H0_reference'],x['H1_reference']
        x['regression']={'RMS':new['rmse_fs']>old['rmse_fs'],'maximum':new['max_abs_error_fs']>old['max_abs_error_fs'],
          'word_mismatch_count':new['different_words']>old['different_words'],
          'lost_complete_1e_minus6':old['passes_1e_minus6'] and not new['passes_1e_minus6']}
        rows.append(x)
    cells=[]
    for cohort,rate in sorted({(r['cohort'],r['rate']) for r in rows}):
        cell={'cohort':cohort,'rate':rate,'recordings':sum(r['cohort']==cohort and r['rate']==rate for r in rows)}
        for role in ['H0_reference','H1_reference']:
            cell[role]=float(np.mean([r[role]['rmse_fs'] for r in rows if r['cohort']==cohort and r['rate']==rate]))
        cell['passes_plus_1e_minus8']=cell['H1_reference']<=cell['H0_reference']+1e-8;cells.append(cell)
    hot={str(rate):{role:float(np.mean([r[role]['rmse_fs'] for r in rows if r['family']=='hot-events' and r['rate']==rate])) for role in ['H0_reference','H1_reference']} for rate in [48000,96000]}
    startup=next(r for r in rows if r['id']=='confirmation/r44100/G4/full.wav')
    gates={'all79_H0_goldens_exact':True,'all176_outputs_finite':True,
      'ten_static_two_quiet_audit_exact_H0':all(r['H1_H0']['byte_exact'] for r in rows if r['cohort']=='v9-gain-audit' and r['family'] in ['static','quiet-events']),
      'all42_confirmation_held_windows_exact_H0':all(r['held_H1_H0']['byte_exact'] for r in rows if 'held_H1_H0'in r),
      'targeted_startup_max_RMS_strictly_improve':all(startup['H1_reference'][k]<startup['H0_reference'][k] for k in ['max_abs_error_fs','rmse_fs']),
      'each_hot_rate_mean_RMS_strictly_improves':all(v['H1_reference']<v['H0_reference'] for v in hot.values()),
      'each_cohort_rate_mean_RMS_at_most_H0_plus_1e_minus8':all(c['passes_plus_1e_minus8'] for c in cells),
      'no_individual_maximum_increase_above_1e_minus6':all(r['H1_reference']['max_abs_error_fs']<=r['H0_reference']['max_abs_error_fs']+1e-6 for r in rows),
      'no_lost_complete_1e_minus6_pass':not any(r['regression']['lost_complete_1e_minus6'] for r in rows)}
    summary={role:{'recordings':88,'passes_1e_minus6':sum(r[role]['passes_1e_minus6'] for r in rows),
      'whole_record_exact':sum(r[role]['byte_exact'] for r in rows),'mean_recording_RMS_fs':float(np.mean([r[role]['rmse_fs'] for r in rows])),
      'worst_maximum_fs':max(r[role]['max_abs_error_fs'] for r in rows)} for role in ['H0_reference','H1_reference']}
    dump(OUT/'RESULTS.json',{'status':'REUSED_PARTIAL_NUMERICAL_SELECTION_NOT_PROMOTION','gates':gates,
      'all_partial_gates_pass':all(gates.values()),'original_scalar_near_full_closure_still_failed':True,
      'decision_scope':'Only eligibility for separately authorized broader522/safety/freshvalidation; never productpromotion.',
      'summary':summary,'cohort_rate_cells':cells,'hot_means':hot,'targeted_startup':startup,
      'regressions':[r for r in rows if any(r['regression'].values())],'rows':rows})
    print(json.dumps({'gates':gates,'summary':summary,'hot_means':hot},indent=2))
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('stage',choices=['check','compile','render','analyze']);a.add_argument('--role',choices=['H0','H1']);args=a.parse_args()
    if args.stage=='check':assert args.role is None;check();print('Before-buildsource/math/artifact/88rowpinsverified; noload/output.')
    elif args.stage=='compile':assert args.role is None;compile_candidate()
    elif args.stage=='render':assert args.role is not None;render(args.role)
    else:assert args.role is None;analyze()

