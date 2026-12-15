#!/usr/bin/env python3
"""One missing float-target/float-state/absolute-interpolation combination."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import argparse,difflib,hashlib,json,subprocess,sys
import numpy as np
from scipy.io import wavfile

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
STAGE=OUT.parent/'stage-rounding'
TARGET=OUT.parent/'static-color-id/arithmetic-comparison'
BROAD=TARGET/'broad1056'
sys.path.insert(0,str(ROOT/'tools'))
import validate_idle_gate_regression_v5 as api

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):Path(p).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')

def prepare():
 assert not (OUT/'FROZEN-BEFORE.json').exists()
 h0=(TARGET/'H0.cpp').read_text();h1=(TARGET/'H1.cpp').read_text()
 assert sha(TARGET/'H0.cpp')=='ced2fbc53d2e99fdeddacf2992fad0de21e7e36ca637c7840bc34cf210213857'
 assert sha(TARGET/'H1.cpp')=='ad01c15618d6b9e4c3142a6d3b74fe681646e0d106d6fb1c81b4a4a242f2adee'
 before='b[ch][n]=!awake?a[ch][n]:(stage<2 && identifiedHpPair)'
 after='b[ch][n]=!awake?a[ch][n]:(stage<3 && identifiedHpPair)'
 assert h1.count(before)==1
 h2=h1.replace(before,after)
 assert h2.replace(after,before)==h1
 assert h2.count('if(stage<2 && identifiedHpPair)')==h1.count('if(stage<2 && identifiedHpPair)')==1
 for name,s in [('H0',h0),('H1',h1),('H2',h2)]:(OUT/(name+'.cpp')).write_text(s)
 (OUT/'H2.patch').write_text(''.join(difflib.unified_diff(h1.splitlines(True),h2.splitlines(True),fromfile='frozen target-only H1 ad01c156',tofile='one conditional float-state H2')))
 (OUT/'DATASETS.json').write_bytes((STAGE/'DATASETS.json').read_bytes());records=json.loads((OUT/'DATASETS.json').read_text())['records'];assert len(records)==1056
 prior_rows=json.loads((BROAD/'NATIVE-RESULTS.json').read_text())['rows'];assert len(prior_rows)==1056
 old={r['id']:r for r in prior_rows};cached=[]
 for r in records:
  p=BROAD/'native-audio'/(r['id']+'.f32');assert sha(p)==old[r['id']]['H1_sha256'];cached.append({'id':r['id'],'path':str(p),'sha256':sha(p)})
 dump(OUT/'CACHED-H1.json',{'source_sha256':sha(TARGET/'H1.cpp'),'prior_results_sha256':sha(BROAD/'NATIVE-RESULTS.json'),'files':cached})
 declaration={'scope':'Exactly ONE new private conditional-state trial; all existing data are selection only. No new reference/input/control plan or reserved C.067 render.',
  'H0':'Exact canonical207 ced; every new native output must reproduce its prior actual ARM golden exactly.',
  'H1':'Exact rejected target-only ad01c156, reused from all1056 cached outputs with hashes; remains a diagnostic comparator, not accepted.',
  'H2':'Exact H1 plus one anchored sample-dispatch change stage<2→stage<3. At identified44.1/48/96rates Color now uses existing processMeasured(float input): float coefficient casts, input/output and DFI/FMA feedback state. HP preparation guard remainsstage<2. Double absolute interpolation, controls/clocks/current-setting targets/firstsnap and every other source byte retained.',
  'why_new':'Earlier float-state-only kept double target math; old float target+state RAMP accumulated coefficient endpoints. H1 uses float target+double state+absolute interpolation. Boundary-buffer rounding did not change Color feedback state. This missing combination is not an unchanged revival; the comparison tests float state conditional on frozen target math, not a complete2x2 factorial estimate.',
  'gate':[
   'All1056 H0 whole recordings exactly match prior ARM goldens; H2 finite.',
   'At EACH of3rates in EACH reference corpus legacy616/v6fresh243/v7ref84, audio-only mean complete raw RMS H2 must strictly improve canonical H0.',
   'No corpus/rate worst complete raw maximum increase above1e-6FS versus H0; static C0 full raw1e-6 pass counts cannot decrease.',
   'All162 meaningful four-control and72 meaningful Color matched-time history windows must remain within1e-6FS of H2 own static/cold history.'],
  'reporting':'Every case/rate/corpus H0/H1/H2 raw max/RMS/pass/fail and regression retained. No source adjustment after scores. Full raw original levels/positions include startup/events/tails; no alignment, gain fit or normalization.',
  'decision':'Any failed gate rejects promotion. Passing old1056 is selection only; only then may separately frozen new dense42 outputs be scored as additional SELECTION. ReservedC.067 remains unrendered. Genuine independent full-plugin validation and source/artifact checks required before any acceptance.',
  'current_setting_policy':'No endpoint accumulation, bandwidth change, coefficient/target fitting, lookup or prior-knob modifier. Ordinary float filter state is allowed but practical cross-history guards remain mandatory.',
  'sources':{m:sha(OUT/(m+'.cpp')) for m in ['H0','H1','H2']},'cases':1056}
 dump(OUT/'DECLARATION.json',declaration)
 sdk=OUT/'sdk';sdk.mkdir()
 for p in (STAGE/'sdk').iterdir():
  if p.is_file():(sdk/p.name).write_bytes(p.read_bytes())
 (OUT/'FastApproxMath.h').write_bytes((STAGE/'FastApproxMath.h').read_bytes())
 files={}
 for r in records:
  for key in ['plan','input','golden','reference']:
   if r[key] is not None and r[key] not in files:files[r[key]]=sha(r[key])
 for r in cached:files[r['path']]=r['sha256']
 for p in [Path(__file__),Path(api.__file__),STAGE/'run.py',BROAD/'NATIVE-RESULTS.json',TARGET/'FROZEN-BEFORE.json',OUT/'H0.cpp',OUT/'H1.cpp',OUT/'H2.cpp',OUT/'H2.patch',OUT/'DECLARATION.json',OUT/'DATASETS.json',OUT/'CACHED-H1.json',OUT/'FastApproxMath.h']+list(sdk.iterdir()):files[str(p)]=sha(p)
 flags=['clang++','-std=c++17','-O3','-shared','-dynamiclib','-fvisibility=hidden','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1']
 builds={}
 for model in ['H0','H2']:
  d=OUT/'native-build'/model;d.mkdir(parents=True);(d/'model.cpp').write_bytes((OUT/(model+'.cpp')).read_bytes());(d/'FastApproxMath.h').write_bytes((OUT/'FastApproxMath.h').read_bytes());(d/'bridge.cpp').write_text(api.BRIDGE)
  command=flags+['-I'+str(sdk),str(d/'bridge.cpp'),'-o',str(d/'render.dylib')]
  p=subprocess.run(command,capture_output=True,text=True);(d/'compile.log').write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr
  builds[model]={'command':command,'files':{str(p):sha(p) for p in d.iterdir() if p.is_file()}}
  files.update(builds[model]['files'])
 builds['H1']={'reused_cached_outputs':True,'prior_binary_sha256':sha(TARGET/'native-build/H1/render.dylib'),'prior_source_sha256':sha(TARGET/'H1.cpp')}
 for p in (TARGET/'native-build/H1').iterdir():
  if p.is_file():files[str(p)]=sha(p)
 dump(OUT/'BUILD-FROZEN-BEFORE.json',{'before_any_new_output':True,'builds':builds})
 files[str(OUT/'BUILD-FROZEN-BEFORE.json')]=sha(OUT/'BUILD-FROZEN-BEFORE.json')
 dump(OUT/'FROZEN-BEFORE.json',{'before_any_new_output':True,'files':files,'compiler_version':subprocess.check_output(['clang++','--version'],text=True),'flags':flags})
 print('Frozen one anchored H2 plus sources/builds/SDK/plans and1056 cached H1 outputs before new audio.',flush=True)

def check():
 d=json.loads((OUT/'FROZEN-BEFORE.json').read_text())
 for p,h in d['files'].items():assert sha(p)==h,p
 return d

def metric(a,b):
 e=a.astype(float)-b.astype(float)
 return {'max_abs_error':float(np.max(abs(e))),'rmse':float(np.sqrt(np.mean(e*e))),'passes_1e_minus6':bool(np.max(abs(e))<=1e-6),
  'exact':a.tobytes()==b.tobytes(),'different_float_words':int(np.count_nonzero(a.view(np.uint32)!=b.view(np.uint32))),'samples':int(a.size)}

def evaluate():
 check();rr=json.loads((OUT/'DATASETS.json').read_text())['records'];cached={r['id']:r for r in json.loads((OUT/'CACHED-H1.json').read_text())['files']}
 models={m:api.NativeRenderer(OUT/'native-build'/m/'render.dylib') for m in ['H0','H2']};dest=OUT/'native-audio';dest.mkdir();done=0
 def one(r):
  nonlocal done
  rate,x=wavfile.read(r['input']);sr,gold=wavfile.read(r['golden']);assert sr==rate==r['rate'];c=r['case']
  z={m:api.render_audio(renderer,x,rate,r['block'],c['parameters'],c.get('events',[])) for m,renderer in models.items()}
  assert z['H0'].tobytes()==gold.tobytes(),r['id'];assert np.isfinite(z['H2']).all(),r['id']
  cache=cached[r['id']];assert sha(cache['path'])==cache['sha256'];z['H1']=np.fromfile(cache['path'],np.float32).reshape(gold.shape)
  p=dest/(r['id']+'.f32');p.parent.mkdir(exist_ok=True);z['H2'].tofile(p)
  errors=None
  if r['reference'] is not None:
   sr,y=wavfile.read(r['reference']);assert sr==rate and y.shape==gold.shape;errors={m:metric(a,y) for m,a in z.items()}
  row={'id':r['id'],'cohort':r['cohort'],'rate':rate,'group':r['group'],'probe':r['probe'],'case':c['name'],'silence':not bool(np.any(x)),
   'C0_static':not c.get('events') and c['parameters']['Color']==0,'H0_ARM_golden_exact':True,'H1_cached_sha256':cache['sha256'],'H2_sha256':sha(p),
   'reference_errors':errors,'H2_vs_H0':metric(z['H2'],z['H0']),'H2_vs_H1':metric(z['H2'],z['H1'])}
  done+=1
  if done%100==0:print('Conditional-state cases completed',done,flush=True)
  return row
 with ThreadPoolExecutor(max_workers=4) as pool:rows=list(pool.map(one,rr))
 check();dump(OUT/'NATIVE-RESULTS.json',{'all1056_H0_goldens_exact':True,'all_H2_finite':True,'all_H1_cached_hashes_verified':True,'rows':rows})
 print('Completed1056 fixed H2 cases; all H0 goldens exact.',flush=True)

def summarize():
 check();rows=json.loads((OUT/'NATIVE-RESULTS.json').read_text())['rows'];records=json.loads((OUT/'DATASETS.json').read_text())['records'];summary=[];gates=[]
 for corpus in ['legacy616','v6fresh243','v7ref84']:
  for rate in [44100,48000,96000]:
   ss=[r for r in rows if r['cohort']==corpus and r['rate']==rate and not r['silence']]
   stats={m:{'mean_rmse':float(np.mean([r['reference_errors'][m]['rmse'] for r in ss])),
    'worst_max':max(r['reference_errors'][m]['max_abs_error'] for r in ss),'passes_1e_minus6':sum(r['reference_errors'][m]['passes_1e_minus6'] for r in ss),
    'C0_static_passes':sum(r['reference_errors'][m]['passes_1e_minus6'] for r in ss if r['C0_static'])} for m in ['H0','H1','H2']}
   checks=[stats['H2']['mean_rmse']<stats['H0']['mean_rmse'],stats['H2']['worst_max']<=stats['H0']['worst_max']+1e-6,stats['H2']['C0_static_passes']>=stats['H0']['C0_static_passes']]
   gates+=checks
   regress={m:{'RMS_improved_vs_H0':sum(r['reference_errors'][m]['rmse']<r['reference_errors']['H0']['rmse'] for r in ss),
    'RMS_regressed_vs_H0':sum(r['reference_errors'][m]['rmse']>r['reference_errors']['H0']['rmse'] for r in ss),
    'max_regressed_vs_H0':sum(r['reference_errors'][m]['max_abs_error']>r['reference_errors']['H0']['max_abs_error'] for r in ss),
    'max_regressed_over1e_minus6_vs_H0':sum(r['reference_errors'][m]['max_abs_error']>r['reference_errors']['H0']['max_abs_error']+1e-6 for r in ss)} for m in ['H1','H2']}
   summary.append({'cohort':corpus,'rate':rate,'audio_recordings':len(ss),'models':stats,'gates_mean_max_C0':checks,'regressions':regress})
 static=[]
 for r in records:
  if r['cohort'] not in ['static72','color32'] or r['history']=='static':continue
  cold=next(q for q in records if q['cohort']==r['cohort'] and q['rate']==r['rate'] and q['probe']==r['probe'] and q['case']['name']==r['cold_name'])
  a=np.fromfile(OUT/'native-audio'/(r['id']+'.f32'),np.float32).reshape((-1,2));b=np.fromfile(OUT/'native-audio'/(cold['id']+'.f32'),np.float32).reshape((-1,2))
  for wait in [2,10,20]:
   lo=(4+wait)*r['rate'];hi=lo+r['rate']//4;static.append({'id':r['id'],'cohort':r['cohort'],'case':r['case']['name'],'rate':r['rate'],'probe':r['probe'],'wait_seconds':wait,**metric(a[lo:hi],b[lo:hi])})
 assert len(static)==234;static_pass=all(r['passes_1e_minus6'] for r in static);gates.append(static_pass)
 decision='PROMISING_OLD_DATA_SELECTION_ONLY' if all(gates) else 'REJECT_NO_PROMOTION_NO_DENSE_RESERVED_SCORING'
 check();dump(OUT/'RESULTS.json',{'decision':decision,'summary':summary,'static_history_pass':static_pass,'static_worst_max':max(r['max_abs_error'] for r in static),'static_windows':static,
  'all_per_case':'NATIVE-RESULTS.json','all1056_H0_goldens_exact':True,'all_H2_finite':True,'cached_H1_verified':True,
  'new_dense_or_reserved_output_scored':False,'product_source_Git_device_changes':False,'limit':'Existing selection data only. Any failed gate rejects; no candidate change after scores or new coefficient/endpoint policy.'})
 print(json.dumps({'decision':decision,'summary':summary,'static_history_pass':static_pass,'static_worst_max':max(r['max_abs_error'] for r in static)},indent=2),flush=True)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('stage',choices=['prepare','evaluate','summarize']);globals()[p.parse_args().stage]()
