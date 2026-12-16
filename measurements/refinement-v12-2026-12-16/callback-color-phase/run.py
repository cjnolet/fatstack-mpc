#!/usr/bin/env python3
"""Root-controlled build/parity/variant stages for the one frozen mechanism."""
import argparse, ctypes, math, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode=True
import numpy as np
from scipy.io import wavfile
import prepare as p
OUT=p.OUT
def check():
    f=p.read(OUT/'FROZEN-BEFORE-BUILD.json');p.verify(f['files'])
    assert f['records']==822 and f['holdout_records']==0
    assert p.sha(p.OLD/'render.dylib')==p.NATIVE_SHA
    assert p.sha(p.CANONICAL/'plugins/Fatstack/src/Fatstack.cpp')==p.RAW_SHA
    return f
def go(stage):
    a=p.read(OUT/'ROOT-GO.json')
    assert a['frozen_before_build_sha256']==p.sha(OUT/'FROZEN-BEFORE-BUILD.json') and stage in a['stages']
def failure(stage,error):
    path=OUT/(stage+'-FAILURE.json')
    if not path.exists():p.dump(path,{'exception':repr(error),'stage':stage,'existing_outputs_preserved':True})
def build():
    check();go('build');assert not(OUT/'COMPILED-BEFORE-OUTPUT.json').exists()
    assert not(OUT/'BASELINE-REFACTOR-PARITY.json').exists() and not(OUT/'renders').exists()
    logs=[];libs={}
    try:
        version=subprocess.run(['/usr/bin/clang++','--version'],capture_output=True,text=True,check=True)
        for name,cmd in p.read(OUT/'BUILD-COMMANDS.json')['commands'].items():
            lib=OUT/'models'/name/'render.dylib';assert not lib.exists()
            result=subprocess.run(cmd,capture_output=True,text=True)
            item={'model':name,'command':cmd,'returncode':result.returncode,
              'stdout':result.stdout,'stderr':result.stderr}
            logs.append(item);p.dump(OUT/('COMPILE-'+name+'.json'),item)
            assert result.returncode==0
            libs[name]={'path':str(lib),'sha256':p.sha(lib),'source_sha256':p.sha(lib.parent/'model.cpp')}
        check();p.dump(OUT/'COMPILED-BEFORE-OUTPUT.json',{'source_freeze_sha256':p.sha(OUT/'FROZEN-BEFORE-BUILD.json'),
          'libraries':libs,'compiler_version':version.stdout,'commands':logs,'no_library_loaded_yet':True,
          'baseline_library':str(p.OLD/'render.dylib'),'baseline_library_sha256':p.NATIVE_SHA})
        print('Bothlibraries compiled/frozen; no native audio/libraryload.')
    except Exception as e:failure('BUILD',e);raise
def compiled():
    check();c=p.read(OUT/'COMPILED-BEFORE-OUTPUT.json')
    assert c['source_freeze_sha256']==p.sha(OUT/'FROZEN-BEFORE-BUILD.json')
    for model,row in c['libraries'].items():
        assert p.sha(row['path'])==row['sha256'] and p.sha(OUT/'models'/model/'model.cpp')==row['source_sha256']
    return c
def api(path):
    lib=ctypes.CDLL(str(path));fn=lib.render_schedule
    floats=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS')
    ints=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
    fn.argtypes=[ctypes.c_int,floats,floats,floats,ctypes.c_int,ints,floats,ctypes.c_int,ctypes.c_double]
    fn.restype=ctypes.c_int;return lib,fn
def load(path,row):
    rate,x=wavfile.read(path)
    assert rate==row['rate'] and x.dtype==np.float32 and x.shape==(row['frames'],2) and np.isfinite(x).all()
    return np.ascontiguousarray(x)
def render(fn,row,x):
    y=np.full(x.shape,np.nan,np.float32)
    initial=np.ascontiguousarray(row['initial'],np.float32)
    frames=np.ascontiguousarray([e['frame'] for e in row['events']],np.int32)
    values=np.ascontiguousarray([e['values'] for e in row['events']],np.float32).reshape(-1,4)
    status=fn(len(x),x,y,initial,len(frames),frames,values,row['block'],float(row['rate']))
    assert status==0 and np.isfinite(y).all(),(row['key'],status)
    return y
def rawsha(x):return p.hashlib.sha256(x.tobytes()).hexdigest()
def metric(a,b):
    d=a.astype(np.float64)-b.astype(np.float64);v=np.abs(d)
    rms=float(np.sqrt(np.mean(d*d)));rr=float(np.sqrt(np.mean(b.astype(np.float64)**2)))
    peak=float(np.max(v));words=a.view(np.uint32)==b.view(np.uint32)
    return {'peak_FS':peak,'rms_FS':rms,'reference_rms_FS':rr,
      'relative_rms_db':20*math.log10(rms/rr) if rms and rr else None,
      'equal_words':int(np.count_nonzero(words)),'words':int(a.size),'bitwise_exact':bool(words.all()),
      'peak_pass':peak<=1e-6,'numeric_gate_pass':peak<=1e-6 and (rms==0 or (rr>0 and rms/rr<=1e-5)),
      'count_above_1e_minus6':int(np.count_nonzero(v>1e-6)),
      'peak_at_frame_channel':list(map(int,np.unravel_index(np.argmax(v),v.shape)))}
def save(path,row,x):
    path.parent.mkdir(parents=True,exist_ok=True);assert not path.exists()
    wavfile.write(path,row['rate'],x);assert load(path,row).tobytes()==x.tobytes()
def parity():
    c=compiled();go('parity');assert not(OUT/'BASELINE-REFACTOR-PARITY.json').exists()
    assert not(OUT/'renders').exists()
    baseline_lib,baseline=api(p.OLD/'render.dylib');refactor_lib,refactor=api(c['libraries']['refactor']['path'])
    items=[]
    try:
        for i,row in enumerate(p.read(OUT/'RECORDS.json')['records']):
            x=load(row['input'],row);gold=load(row['golden'],row)
            a=render(baseline,row,x);b=render(refactor,row,x)
            old=metric(a,gold);new=metric(b,a)
            item={'key':row['key'],'native_vs_actual_golden':old,'refactor_vs_native':new,
              'native_raw_sha256':rawsha(a),'refactor_raw_sha256':rawsha(b),'golden_raw_sha256':rawsha(gold)}
            if not old['bitwise_exact'] or not new['bitwise_exact']:
                for name,y in [('native209',a),('refactor',b)]:save(OUT/'parity-failures'/name/row['key'],row,y)
                item['failed_full_raw_retained']=True
            items.append(item)
            if (i+1)%25==0:print('parity',i+1,'/822',flush=True)
        check();compiled();allpass=all(q['native_vs_actual_golden']['bitwise_exact'] and q['refactor_vs_native']['bitwise_exact'] for q in items)
        p.dump(OUT/'BASELINE-REFACTOR-PARITY.json',{'source_freeze_sha256':p.sha(OUT/'FROZEN-BEFORE-BUILD.json'),
          'compiled_lock_sha256':p.sha(OUT/'COMPILED-BEFORE-OUTPUT.json'),'all822_byte_exact':allpass,
          'records':items,'retention':'Exactnative/refactor rawwords aliasedbypinnedactualgolden; allfailures savedcomplete.',
          'failure_files':p.inventory(OUT/'parity-failures'),'no_variant_output':not(OUT/'renders').exists()})
        print('all822 native/refactor/golden exact:',allpass)
    except Exception as e:failure('PARITY',e);raise
def verify_parity():
    compiled();r=p.read(OUT/'BASELINE-REFACTOR-PARITY.json')
    assert r['source_freeze_sha256']==p.sha(OUT/'FROZEN-BEFORE-BUILD.json')
    assert r['compiled_lock_sha256']==p.sha(OUT/'COMPILED-BEFORE-OUTPUT.json')
    assert r['all822_byte_exact'] and len(r['records'])==822,'Baseline/refactor failure: stop variant.'
    assert {q['key'] for q in r['records']}=={q['key'] for q in p.read(OUT/'RECORDS.json')['records']}
    assert all(q['native_raw_sha256']==q['refactor_raw_sha256']==q['golden_raw_sha256'] for q in r['records'])
    p.verify(r['failure_files']);return r
def variant():
    c=compiled();go('variant');verify_parity();assert not(OUT/'renders').exists() and not(OUT/'RESULTS.json').exists()
    lib,fn=api(c['libraries']['callback-phase']['path'])
    oldrows={r['key']+'/'+r['case']+'/probe.wav':r for r in p.read(p.DATA/'RESULTS.json')['records']
      if r['kind'] in ['main','odd-block'] and r['family'] in ['grid','automation']}
    assert len(oldrows)==822;rows=[];files={}
    try:
        for i,row in enumerate(p.read(OUT/'RECORDS.json')['records']):
            x=load(row['input'],row);ref=load(row['reference'],row);y=render(fn,row,x)
            target=OUT/'renders/callback-phase'/row['key'];save(target,row,y);files[str(target)]=p.sha(target)
            before=oldrows[row['key']]['metrics'];after=metric(y,ref)
            peakdelta=after['peak_FS']-before['peak_FS'];rmsdelta=after['rms_FS']-before['rms_FS']
            onset=row['prefix'];split=onset+round(.1*row['rate'])
            rows.append({k:row[k] for k in ['key','job','case','kind','family','rate','history','block','prefix']}|
              {'before':before,'after':after,'max_delta_FS':peakdelta,'RMS_delta_FS':rmsdelta,
               'strict_max_regression':peakdelta>0,'strict_RMS_regression':rmsdelta>0,
               'max_tie':peakdelta==0,'RMS_tie':rmsdelta==0,
               'passes_per_record_gate':peakdelta<=1e-6 and rmsdelta<=1e-6 and not(before['peak_pass'] and not after['peak_pass']),
               'first100ms':metric(y[onset:split],ref[onset:split]),'post100ms':metric(y[split:],ref[split:]),
               'output':str(target),'sha256':files[str(target)],'raw_audio_sha256':rawsha(y),
               'public_requested_initial':row['initial'],'public_requested_events':row['events']})
            if (i+1)%25==0:print('callback-phase',i+1,'/822',flush=True)
        cohorts=[]
        keys=sorted({(r['kind'],r['family'],r['rate'],r['history'],r['block']) for r in rows})
        assert len(keys)==18
        for key in keys:
            selected=[r for r in rows if (r['kind'],r['family'],r['rate'],r['history'],r['block'])==key]
            before=float(np.mean([r['before']['rms_FS'] for r in selected]));after=float(np.mean([r['after']['rms_FS'] for r in selected]))
            cohorts.append({'key':list(key),'records':len(selected),'before_mean_RMS_FS':before,
              'after_mean_RMS_FS':after,'nonincrease':after<=before})
        macro=next(r for r in rows if r['key']=='main-r44100-delayed/automation_jumps/probe.wav')
        beforemean=float(np.mean([r['before']['rms_FS'] for r in rows]));aftermean=float(np.mean([r['after']['rms_FS'] for r in rows]))
        gates={'all822_record_max_RMS_and_passloss':all(r['passes_per_record_gate'] for r in rows),
          'overall_mean_RMS_nonincrease':aftermean<=beforemean,'all18_cohort_mean_RMS_nonincrease':all(r['nonincrease'] for r in cohorts),
          'macro441_delayed_jumps_complete_max_strictly_improved':macro['max_delta_FS']<0,
          'macro441_delayed_jumps_complete_RMS_strictly_improved':macro['RMS_delta_FS']<0}
        check();compiled();verify_parity()
        p.dump(OUT/'OUTPUTS-FROZEN.json',{'source_freeze_sha256':p.sha(OUT/'FROZEN-BEFORE-BUILD.json'),
          'compiled_lock_sha256':p.sha(OUT/'COMPILED-BEFORE-OUTPUT.json'),'files':files,'outputs':822,
          'all_inputs_controls_levels_histories_unchanged':True,'no_holdout_or_actual_candidate_host_output':True})
        p.dump(OUT/'RESULTS.json',{'passed_existing_data_mechanism_gate':all(gates.values()),'gates':gates,
          'before_overall_mean_RMS_FS':beforemean,'after_overall_mean_RMS_FS':aftermean,'cohorts':cohorts,
          'rows':rows,'strict_max_regressions':[r['key'] for r in rows if r['strict_max_regression']],
          'strict_RMS_regressions':[r['key'] for r in rows if r['strict_RMS_regression']],
          'source_freeze_sha256':p.sha(OUT/'FROZEN-BEFORE-BUILD.json'),
          'output_lock_sha256':p.sha(OUT/'OUTPUTS-FROZEN.json'),
          'rule':'Allfailures/ties retained; no tuning. Passingexistingdata would still require separatelyfrozen freshvalidation/actualartifact proof.'})
        print({'passed_existing_data_mechanism_gate':all(gates.values()),'gates':gates})
    except Exception as e:failure('VARIANT',e);raise
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['check','build','parity','variant']);a=parser.parse_args()
    if a.stage=='check':check();print('Source/data/822plans verified; no build or DSPload.')
    elif a.stage=='build':build()
    elif a.stage=='parity':parity()
    else:variant()
