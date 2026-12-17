from pathlib import Path
import ctypes,difflib,hashlib,importlib.util,json,shutil,sys
import numpy as np
from scipy.io import wavfile
O=Path(__file__).resolve().parent;P=O.parent
spec=importlib.util.spec_from_file_location('prior',P/'run.py');api=importlib.util.module_from_spec(spec);spec.loader.exec_module(api);api.O=O
sha=api.sha;dump=api.dump;metric=api.metric

def prepare():
 assert not (O/'FROZEN-BEFORE.json').exists()
 baseline=(P/'H0.cpp').read_text();source=baseline
 edits=[('        if (!awake) return;','        if (!awake) { quiet+=static_cast<uint64_t>(count);return; }'),
 ('                makeupDbState=smoothFloat(makeupDbState,targetMakeupDb,controlDecay);\n',''),
 ('                inputGainState=smoothFloat(inputGainState,static_cast<float>(targetInputGain),controlDecay);\n',''),
 ('                thresholdState=smoothFloat(thresholdState,targetThreshold,controlDecay);\n',''),
 ('                p[n].inGain=fatstackMath::decibels(inputGainState);\n',''),
 ('                p[n].rawMakeup=fatstackMath::decibels(makeupDbState);\n',''),
 ('                p[n].fatGain=p[n].rawMakeup/double(fatstackMath::decibels(1.f));\n',''),
 ('                p[n].outGain=outputGain;p[n].threshold=thresholdState;p[n].knee=kneeState;','                p[n].outGain=outputGain;p[n].knee=kneeState;')]
 for a,b in edits:assert source.count(a)==1,a;source=source.replace(a,b)
 a='            const bool gainAwake=idleGates[3].begin(a[0],a[1],count);'
 b='''            const bool gainExpired=!idleGates[3].awake && idleGates[3].quiet>=static_cast<uint64_t>(sampleRate);
            const bool gainAwake=idleGates[3].begin(a[0],a[1],count);
            if(gainExpired && gainAwake) inputGainState=static_cast<float>(targetInputGain);
            for(int n=0;n<count;++n) {
                inputGainState=smoothFloat(inputGainState,static_cast<float>(targetInputGain),controlDecay);
                p[n].inGain=fatstackMath::decibels(inputGainState);
            }'''
 assert source.count(a)==1;source=source.replace(a,b)
 a='''            const bool compAwake=idleGates[4].begin(a[0],a[1],count);
            for(int n=0;n<count;++n) {'''
 b='''            const bool compExpired=!idleGates[4].awake && idleGates[4].quiet>=static_cast<uint64_t>(sampleRate);
            const bool compAwake=idleGates[4].begin(a[0],a[1],count);
            if(compExpired && compAwake) { makeupDbState=targetMakeupDb;thresholdState=targetThreshold; }
            for(int n=0;n<count;++n) {
                makeupDbState=smoothFloat(makeupDbState,targetMakeupDb,controlDecay);
                thresholdState=smoothFloat(thresholdState,targetThreshold,controlDecay);
                p[n].rawMakeup=fatstackMath::decibels(makeupDbState);
                p[n].fatGain=p[n].rawMakeup/double(fatstackMath::decibels(1.f));
                p[n].threshold=thresholdState;'''
 assert source.count(a)==1;source=source.replace(a,b)
 (O/'H0.cpp').write_text(baseline);(O/'H1.cpp').write_text(source)
 (O/'H1.patch').write_text(''.join(difflib.unified_diff(baseline.splitlines(True),source.splitlines(True),fromfile='current main raw206',tofile='private main minimal accepted V20 wake semantics')))
 # A separate diagnostic candidate adds only integer reset counts; never score
 # its runtime performance or use it in place of the uninstrumented outputs.
 instrumented=source.replace('if(gainExpired && gainAwake) inputGainState=static_cast<float>(targetInputGain);','if(gainExpired && gainAwake) { ++wakeGainResets; inputGainState=static_cast<float>(targetInputGain); }').replace('if(compExpired && compAwake) { makeupDbState=targetMakeupDb;thresholdState=targetThreshold; }','if(compExpired && compAwake) { ++wakeCompResets; makeupDbState=targetMakeupDb;thresholdState=targetThreshold; }')
 (O/'Trace.cpp').write_text(instrumented)
 for label,model in [('H0',baseline),('H1',source),('Trace',instrumented)]:
  folder=O/'build'/label;folder.mkdir(parents=True)
  (folder/'model.cpp').write_text(model)
  for name in ['FastApproxMath.h']:
   shutil.copyfile(P/'build/H0'/name,folder/name)
  bridge=(P/'build/H0/bridge.cpp').read_text()
  if label=='Trace':
   bridge=bridge.replace('#include "model.cpp"','#include <cstdint>\nstatic uint64_t wakeGainResets=0,wakeCompResets=0;\n#include "model.cpp"')
   bridge=bridge.replace('    mpc::ScopedDenormalsOff denormals;','    wakeGainResets=wakeCompResets=0;\n    mpc::ScopedDenormalsOff denormals;')
   bridge+='\nextern "C" __attribute__((visibility("default"))) uint64_t get_gain_resets(){return wakeGainResets;}\nextern "C" __attribute__((visibility("default"))) uint64_t get_comp_resets(){return wakeCompResets;}\n'
  (folder/'bridge.cpp').write_text(bridge)
 rows=json.loads((P/'RECORDS.json').read_text())
 for i,r in enumerate(rows):r['H1_case']=r['H0_case'];r['h0_golden']=str(P/'audio/H0'/f'{i:03d}.npy');r['golden']=None
 dump(O/'RECORDS.json',rows)
 dump(O/'PROTOCOL.json',{'hypothesis':'Backport only independently accepted V20 own-stage long-idle Gain/Fatness wake semantics to private current main raw206. Count asleep time; on stage input wake after >=1s quiet seed Gain or makeup/threshold to current targets; ordinary per-sample smoothing is moved to that stage unchanged.','unchanged':'Main parameter ranges/IDs/version/presets, numerical scalar/audio math, filters/Color/limiter, wrapper/UI/defaults remain byte-identical outside this state-clock patch. No replay or CPU optimization introduced.','separate_successor':'The prior whole-H2 screen remains failed and immutable. This independently frozen successor addresses the isolated prior accepted state semantics only; no gate relabeling.','selection':'Same114 known records, same original main parameter settings/H0 goldens. No new reference/input/controls.','gate':'All114 H0 outputs must reproduce prior-main cache words. Trace and H1 must match complete words. All records with zero actual expired-stage reset counts must be bitwise H1/H0 exact. Every full raw peak/RMS must not regress; no numeric pass loss. At least1% complete peak/RMS improvement required on gain-held0dB and color_gain_held factorial witnesses. Any failure rejects automatic promotion.','primary':'Complete original stereo with no fitted gain/alignment/trimming/normalization. Trace integer counts classify wake invocation, not observed reference state.','scope':'Native raw-source selection only; full actual VST3/wrapper parity, saved-state compatibility, CPU/deadline and unseen validation remain necessary before product use.'})
 files=[Path(__file__),P/'run.py',P/'REPORT.md',P/'RESULTS.json',O/'H0.cpp',O/'H1.cpp',O/'Trace.cpp',O/'H1.patch',O/'RECORDS.json',O/'PROTOCOL.json']
 files += [p for p in (O/'build').rglob('*') if p.is_file()]
 for r in rows:files += [Path(r['input']),Path(r['reference']),Path(r['h0_golden'])]
 dump(O/'FROZEN-BEFORE.json',{'files':{str(p):sha(p) for p in files},'before_build_or_audio':True,'baseline_sha256':sha(O/'H0.cpp'),'candidate_sha256':sha(O/'H1.cpp')})

def build():
 api.build()
 # Same recipe for non-scoring diagnostic trace.
 import subprocess
 b=json.loads((O/'BUILD.json').read_text());cmd=b[1]['command'];cmd=[x.replace('/H1/','/Trace/') for x in cmd]
 p=subprocess.run(cmd,text=True,capture_output=True);(O/'build/Trace/compile.log').write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr
 b.append({'model':'Trace','command':cmd,'library_sha256':sha(O/'build/Trace/render.dylib')});dump(O/'BUILD.json',b)

def run():
 api.check();records=json.loads((O/'RECORDS.json').read_text());libs={};arr=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');inte=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
 for label in ['H0','H1','Trace']:
  lib=ctypes.CDLL(str(O/'build'/label/'render.dylib'));lib.render_schedule.argtypes=[ctypes.c_int,arr,arr,arr,ctypes.c_int,inte,arr,ctypes.c_int,ctypes.c_double];lib.render_schedule.restype=ctypes.c_int;libs[label]=lib
 for name in ['get_gain_resets','get_comp_resets']:getattr(libs['Trace'],name).restype=ctypes.c_uint64
 rows=[]
 for i,r in enumerate(records):
  rate,x=wavfile.read(r['input']);rs,ref=wavfile.read(r['reference']);assert rate==rs==r['rate'];x=np.ascontiguousarray(x,np.float32)
  c=r['H0_case'];initial=np.array([c['parameters'][k] for k in api.KEYS],np.float32);current=initial.copy();frames=[];values=[]
  for e in c.get('events',[]):
   for k,v in e['parameters'].items():current[api.KEYS.index(k)]=v
   frames.append(e['frame']);values.extend(current)
  frames=np.array(frames,np.int32);values=np.array(values,np.float32);out={};met={};hashes={}
  for label in ['H0','H1','Trace']:
   y=np.empty_like(x);status=libs[label].render_schedule(len(x),x,y,initial,len(frames),frames,values,r['block'],float(rate));assert status==0 and np.isfinite(y).all()
   if label=='H0':assert y.tobytes()==np.load(r['h0_golden'],allow_pickle=False).tobytes(),r['id']
   if label=='Trace':assert y.tobytes()==out['H1'].tobytes(),r['id']
   out[label]=y;met[label]=metric(y,ref);hashes[label]=hashlib.sha256(y.tobytes()).hexdigest()
   dest=O/'audio'/label;dest.mkdir(parents=True,exist_ok=True);np.save(dest/f'{i:03d}.npy',y)
  counts={'Gain':int(libs['Trace'].get_gain_resets()),'Fatness':int(libs['Trace'].get_comp_resets())};changed=out['H1'].tobytes()!=out['H0'].tobytes()
  row={'index':i,'id':r['id'],'cohort':r['cohort'],'rate':rate,'frames':len(x),'silence':not bool(np.any(x)),'metrics':met,'hashes':hashes,'expired_stage_resets':counts,'H1_H0_words_exact':not changed,'trace_H1_words_exact':True,'no_wake_preservation_gate':bool(any(counts.values()) or not changed),'nonregression_gate':all(met['H1'][k]<=met['H0'][k] for k in ['max_FS','rms_FS']) and (not met['H0']['pass_1e_6'] or met['H1']['pass_1e_6'])}
  row['target_improvement_gate']=True
  if r['id'] in ['factorial16/A/gain_held_0dB','factorial16/A/color_gain_held']:row['target_improvement_gate']=all(met['H1'][k]<=.99*met['H0'][k] for k in ['max_FS','rms_FS'])
  rows.append(row)
 api.check();dump(O/'RESULTS.json',{'rows':rows,'all114_H0_goldens_exact':True,'all_trace_H1_words_exact':True,'all_finite':True})
 summaries=[]
 for cohort in sorted({r['cohort'] for r in rows}):
  for rate in sorted({r['rate'] for r in rows if r['cohort']==cohort}):
   rs=[r for r in rows if r['cohort']==cohort and r['rate']==rate and not r['silence']]
   if rs:summaries.append({'cohort':cohort,'rate':rate,'audio_records':len(rs),'models':{label:{'mean_rms_FS':float(np.mean([r['metrics'][label]['rms_FS'] for r in rs])),'worst_max_FS':max(r['metrics'][label]['max_FS'] for r in rs),'passes_1e_6':sum(r['metrics'][label]['pass_1e_6'] for r in rs)} for label in ['H0','H1']},'rms_improved':sum(r['metrics']['H1']['rms_FS']<r['metrics']['H0']['rms_FS'] for r in rs),'rms_regressed':sum(r['metrics']['H1']['rms_FS']>r['metrics']['H0']['rms_FS'] for r in rs),'peak_regressed':sum(r['metrics']['H1']['max_FS']>r['metrics']['H0']['max_FS'] for r in rs)})
 gates=all(all(r[k] for k in ['no_wake_preservation_gate','nonregression_gate','target_improvement_gate']) for r in rows)
 summary={'decision':'PROMISING_SELECTION_ONLY_NOT_PRODUCT_VALIDATION' if gates else 'REJECT_STRICT_SELECTION_GATE','records':len(rows),'all_H0_golden_words_exact':True,'all_trace_H1_words_exact':True,'all_no_wake_preservation_pass':all(r['no_wake_preservation_gate'] for r in rows),'zero_wake_records':sum(not any(r['expired_stage_resets'].values()) for r in rows),'unchanged_complete_records':sum(r['H1_H0_words_exact'] for r in rows),'failed_ids':[r['id'] for r in rows if not all(r[k] for k in ['no_wake_preservation_gate','nonregression_gate','target_improvement_gate'])],'summary':summaries}
 dump(O/'SUMMARY.json',summary);print(json.dumps(summary,indent=2))
if __name__=='__main__':{'prepare':prepare,'build':build,'run':run}[sys.argv[1]]()
