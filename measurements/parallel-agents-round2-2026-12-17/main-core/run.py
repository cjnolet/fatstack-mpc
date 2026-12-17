from pathlib import Path
import ast,ctypes,difflib,hashlib,json,shutil,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy.io import wavfile
O=Path(__file__).resolve().parent
D=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc')
MAIN=Path('/Users/cnolet/.codex/worktrees/fatstack-five-agent-research/fatstack-mpc')
CANON=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
PRIOR=Path('/Users/cnolet/Documents/New project 2/fatstack-parallel-20261217')
SDK=D/'measurements/refinement-v19-2026-12-16/sleep-target-snap/source209'
KEYS=['Output','Fatness','Color','Gain']
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def convert(c,oldspan,newspan):
 out=json.loads(json.dumps(c))
 for p in [out['parameters']]+[e['parameters'] for e in out.get('events',[])]:
  if 'Gain' in p:p['Gain']=.5+(p['Gain']-.5)*oldspan/newspan
  assert all(0<=float(v)<=1 for v in p.values())
 return out

def collect():
 rows=[]
 old=json.loads((D/'measurements/refinement-v8-2026-12-15/stage-rounding/DATASETS.json').read_text())['records']
 for r in old:
  if r['cohort']=='v7ref84':
   rows.append({'id':'v7/'+r['id'],'cohort':'v7_broad84','rate':r['rate'],'block':r['block'],'input':r['input'],'reference':r['reference'],'H0_case':r['case'],'H1_case':convert(r['case'],48.,72.),'golden':None})
 new=json.loads((D/'measurements/refinement-v21-2026-12-16/control-wake-catchup/executor/KNOWN-994-v2.json').read_text())['records']
 for q in new:
  r=q['row'];take=None
  if q['panel']=='known930' and r.get('history') in ['immediate','delayed'] and r['initial'][1:3]==[0.,0.] and r['initial'][3] in [.25,.5,.75] and not r['events']:take='static_gain18'
  elif q['panel']=='factorial16' and r['repeat']=='A' and r['kind'] in ['gain_held_0dB','fatness_gain_held','color_gain_held','all_controls_held']:take='gain_held_automation4'
  elif q['panel']=='prefix48' and r['repeat']=='A' and r['kind']=='all_neutral':take='neutral_prefix8'
  if take:
   c={'name':r.get('case',q['key']),'parameters':dict(zip(KEYS,r['initial'])),'events':[{'frame':e['frame'],'parameters':dict(zip(KEYS,e['values']))} for e in r['events']]}
   rows.append({'id':q['key'],'cohort':take,'rate':r['rate'],'block':r['block'],'input':q['input']['path'],'reference':q['reference']['path'],'H0_case':convert(c,72.,48.),'H1_case':c,'golden':q['h2']['path']})
 assert len(rows)==114,len(rows)
 return rows

def prepare():
 assert not (O/'FROZEN-BEFORE.json').exists()
 sources={'H0':MAIN,'H1':CANON};files=[Path(__file__)]
 for label,root in sources.items():
  p=root/'plugins/Fatstack/src/Fatstack.cpp';folder=O/'build'/label;folder.mkdir(parents=True)
  shutil.copyfile(p,folder/'model.cpp');shutil.copyfile(p,O/(label+'.cpp'));files.append(p)
  for name in ['FastApproxMath.h','FloatGainMapping.h']:
   f=root/'plugins/Fatstack/src'/name
   if f.exists():shutil.copyfile(f,folder/name);files.append(f)
 bridge=(PRIOR/'color-targets/build/H0/bridge.cpp').read_text()
 (O/'build/H1/bridge.cpp').write_text(bridge)
 oldbridge=bridge.replace('#include "FloatGainMapping.h"\n','').replace('        if (k == 3) dsp.setNormalised(3, fatstackParameters::gainNormalised(plain));\n        else dsp.set(k, plain);','        dsp.set(k, plain);')
 assert oldbridge!=bridge
 (O/'build/H0/bridge.cpp').write_text(oldbridge)
 for f in (O/'build').rglob('*'):
  if f.is_file():files.append(f)
 (O/'H1.patch').write_text(''.join(difflib.unified_diff((O/'H0.cpp').read_text().splitlines(True),(O/'H1.cpp').read_text().splitlines(True),fromfile='current main raw206',tofile='previously accepted H2 raw209')))
 rows=collect();dump(O/'RECORDS.json',rows)
 dump(O/'PROTOCOL.json',{'hypothesis':'The current main raw206 lags independently accepted H2 raw209; evaluate the H2 upgrade under matched physical Gain, retaining the parameter encoding consequences. This is a source-backport opportunity study, not new model identification or permission to overwrite current main CPU/UI work.','selection':'114 already known reference conditions:84 v7 broad,18 static neutral Color/Fatness with Gain-18/0/+18 at44.1/48/96k and immediate/delayed histories,4gain-held factorial controls and8neutral prefixes. All H2 cache-control inputs/events remain unchanged.','gain':'Main-24..24 maps v7 normalized directly; H2-36..36 receives .5+(v7-.5)*48/72. Current H2 controls use unchanged normalized values; main receives .5+(H2-.5)*72/48. Inputs outside overlap excluded before output. No clipping or output gain fitting. Float mapping consequences retained.','primary':'Complete original stereo, no alignment/trimming/normalization/fitted gains. Silence is separately summarized.','gate':'H2 must reproduce all30 current H2 control caches word-exact. All output finite. Adoption requires every full peak/RMS nonregression and no numeric pass loss in this selection; any regression precludes automatic adoption and is retained. No product promotion from this study.','native_scope':'Owned raw C++ source and version-specific desktop-style parameter bridges. No fresh actual VST3 build/parity for current main; main native results conditional on this harness/flags. No wrapper UI/oversampling comparison.'})
 files += [O/'H0.cpp',O/'H1.cpp',O/'H1.patch',O/'RECORDS.json',O/'PROTOCOL.json']
 for r in rows:
  files += [Path(r['input']),Path(r['reference'])]
  if r['golden']:files.append(Path(r['golden']))
 for name in ['mpc_plugin.h','mpc_vst2_abi.h','mpc_resources.h']:
  f=SDK/name
  if not f.exists():f=SDK/'framework'/name
  files.append(f)
 dump(O/'FROZEN-BEFORE.json',{'files':{str(p):sha(p) for p in files},'baseline_sha256':sha(O/'H0.cpp'),'candidate_sha256':sha(O/'H1.cpp'),'before_build_or_audio':True,'main_head':subprocess.check_output(['git','-C',str(MAIN),'rev-parse','HEAD'],text=True).strip(),'H2_head':subprocess.check_output(['git','-C',str(CANON),'rev-parse','HEAD'],text=True).strip()})

def check():
 for p,h in json.loads((O/'FROZEN-BEFORE.json').read_text())['files'].items():assert sha(p)==h,p

def build():
 check();builds=[]
 for label in ['H0','H1']:
  folder=O/'build'/label
  cmd=['/Library/Developer/CommandLineTools/usr/bin/clang++','-std=c++17','-O3','-fno-fast-math','-ffp-contract=off','-fno-associative-math','-dynamiclib','-nostdinc++','-isysroot','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-I',str(SDK),'-I',str(SDK/'framework'),str(folder/'bridge.cpp'),'-o',str(folder/'render.dylib')]
  p=subprocess.run(cmd,capture_output=True,text=True);(folder/'compile.log').write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr
  builds.append({'model':label,'command':cmd,'library_sha256':sha(folder/'render.dylib')})
 dump(O/'BUILD.json',builds)

def metric(y,ref):
 e=y.astype(np.float64)-ref.astype(np.float64)
 return {'max_FS':float(np.max(np.abs(e))),'rms_FS':float(np.sqrt(np.mean(e*e))),'pass_1e_6':bool(np.max(abs(e))<=1e-6),'exact':y.tobytes()==ref.tobytes()}

def run():
 check();rows=json.loads((O/'RECORDS.json').read_text());libs={};arr=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');ints=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
 for label in ['H0','H1']:
  lib=ctypes.CDLL(str(O/'build'/label/'render.dylib'));lib.render_schedule.argtypes=[ctypes.c_int,arr,arr,arr,ctypes.c_int,ints,arr,ctypes.c_int,ctypes.c_double];lib.render_schedule.restype=ctypes.c_int;libs[label]=lib
 def one(pair):
  i,r=pair;sr,x=wavfile.read(r['input']);rr,ref=wavfile.read(r['reference']);assert sr==rr==r['rate'] and x.shape==ref.shape
  x=np.ascontiguousarray(x,np.float32);metrics={};hashes={};cached=None;outputs={}
  for label in ['H0','H1']:
   c=r[label+'_case'];initial=np.array([c['parameters'][k] for k in KEYS],np.float32);cur=initial.copy();frames=[];values=[]
   for e in c.get('events',[]):
    for k,v in e['parameters'].items():cur[KEYS.index(k)]=v
    frames.append(e['frame']);values.extend(cur)
   frames=np.array(frames,np.int32);values=np.array(values,np.float32);y=np.empty_like(x)
   status=libs[label].render_schedule(len(x),x,y,initial,len(frames),frames,values,r['block'],float(sr));assert status==0 and np.isfinite(y).all()
   if label=='H1' and r['golden']:
    gold=np.load(r['golden'],allow_pickle=False) if Path(r['golden']).suffix=='.npy' else wavfile.read(r['golden'])[1];assert gold.tobytes()==y.tobytes(),r['id'];cached=True
   dest=O/'audio'/label;dest.mkdir(parents=True,exist_ok=True);np.save(dest/f'{i:03d}.npy',y)
   metrics[label]=metric(y,ref);hashes[label]=hashlib.sha256(y.tobytes()).hexdigest();outputs[label]=y
  return {'index':i,'id':r['id'],'cohort':r['cohort'],'rate':sr,'frames':len(x),'silence':not bool(np.any(x)),'metrics':metrics,'hashes':hashes,'H2_cache_exact':cached,'candidate_vs_baseline':metric(outputs['H1'],outputs['H0'])}
 with ThreadPoolExecutor(max_workers=2) as ex:result=list(ex.map(one,enumerate(rows)))
 check();dump(O/'RESULTS.json',{'rows':result,'all_finite':True,'all_H2_cache_controls_exact':True})
 summaries=[]
 for cohort in sorted({r['cohort'] for r in result}):
  for rate in sorted({r['rate'] for r in result if r['cohort']==cohort}):
   rs=[r for r in result if r['cohort']==cohort and r['rate']==rate and not r['silence']]
   if not rs:continue
   s={'cohort':cohort,'rate':rate,'audio_records':len(rs),'models':{label:{'mean_rms_FS':float(np.mean([r['metrics'][label]['rms_FS'] for r in rs])),'worst_max_FS':max(r['metrics'][label]['max_FS'] for r in rs),'passes_1e_6':sum(r['metrics'][label]['pass_1e_6'] for r in rs)} for label in ['H0','H1']},'rms_improved':sum(r['metrics']['H1']['rms_FS']<r['metrics']['H0']['rms_FS'] for r in rs),'rms_regressed':sum(r['metrics']['H1']['rms_FS']>r['metrics']['H0']['rms_FS'] for r in rs),'peak_regressed':sum(r['metrics']['H1']['max_FS']>r['metrics']['H0']['max_FS'] for r in rs)}
   summaries.append(s)
 regress=[r['id'] for r in result if any(r['metrics']['H1'][k]>r['metrics']['H0'][k] for k in ['rms_FS','max_FS'])]
 dump(O/'SUMMARY.json',{'decision':'BACKPORT_OPPORTUNITY_REQUIRES_RECONCILIATION' if not regress else 'BACKPORT_MIXED_REQUIRES_RECONCILIATION_NO_AUTOMATIC_PROMOTION','records':len(result),'H2_cache_controls':sum(r['H2_cache_exact'] is True for r in result),'regressed_record_ids':regress,'summary':summaries,'runtime_sources_unchanged':True})
 print(json.dumps(json.loads((O/'SUMMARY.json').read_text()),indent=2))
if __name__=='__main__':{'prepare':prepare,'build':build,'run':run}[sys.argv[1]]()
