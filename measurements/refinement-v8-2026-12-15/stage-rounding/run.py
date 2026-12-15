#!/usr/bin/env python3
"""One inter-module float-buffer hypothesis, using existing frozen recordings."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import argparse,difflib,hashlib,json,subprocess,sys
import numpy as np
from scipy.io import wavfile

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
V7=ROOT/'measurements/refinement-v7-2026-12-15'
V6=ROOT/'measurements/refinement-v6-2026-12-15'
FRESH=V6/'unseen-full-plugin'
BASE=V7/'candidate/Fatstack-v027.cpp'
SDK=ROOT.parent/'mpc-plugin-builder-sdk'
sys.path.insert(0,str(ROOT/'tools'))
import validate_idle_gate_regression_v5 as api

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):Path(p).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')

def dataset():
 rr=[];plans={}
 def case(path,name):
  path=Path(path)
  if str(path) not in plans:plans[str(path)]=json.loads(path.read_text())
  return next(c for c in plans[str(path)]['cases'] if c['name']==name)
 def add(cohort,path,rate,block,c,inp,golden,reference=None,**extra):
  rr.append({'cohort':cohort,'plan':str(path),'rate':rate,'block':block,'case':c,'input':str(inp),'golden':str(golden),
   'reference':None if reference is None else str(reference),**extra})
 matrix=json.loads((FRESH/'actual-vst/MATRIX-EXPECTED.json').read_text());groups={g['name']:g for g in matrix['groups']}
 for r in matrix['records']:
  p=groups[r['group']]['plan'];add('legacy616',p,r['rate'],r['block'],case(p,r['case']),r['input'],
   FRESH/'actual-vst/generated-renders'/('candidate-matrix-'+r['group'])/r['case']/r['probe'],r['reference'],group=r['group'],probe=r['probe'])
 for r in json.loads((FRESH/'RESULTS.json').read_text())['rows']:
  p=FRESH/f'plan-native-{"odd-" if r["suite"]=="odd" else ""}{r["rate"]}.json'
  name=f'{r["suite"]}-{r["rate"]}-b{r["block"]}'
  add('v6fresh243',p,r['rate'],r['block'],case(p,r['case']),FRESH/f'input-{r["rate"]}'/r['probe'],
   FRESH/'actual-vst/generated-renders'/('candidate-fresh-'+name)/r['case']/r['probe'],
   FRESH/('reference-'+name)/r['case']/r['probe'],group=name,probe=r['probe'])
 fresh7=V7/'unseen-actual-v027'
 for r in json.loads((fresh7/'RESULTS.json').read_text())['records']:
  p=fresh7/f'plan-{r["suite"]}-fatstack-{r["rate"]}.json'
  inp=fresh7/f'input-{r["rate"]}'/r['probe']
  add('v7mapping9' if r['suite']=='mapping' else 'v7ref84',p,r['rate'],r['block'],case(p,r['case']),inp,
   fresh7/'renders/new-arm64'/r['name']/r['case']/r['probe'],None if r['suite']=='mapping' else fresh7/'renders/reference'/r['name']/r['case']/r['probe'],group=r['name'],probe=r['probe'])
 static=V7/'fatstack-static-contract'
 for r in json.loads((static/'RESULTS.json').read_text())['all_actual_recordings']:
  p=static/f'plan-{r["rate"]}.json';cname=f'set{r["set_index"]:02d}_{r["history"]}'
  add('static72',p,r['rate'],128,case(p,cname),static/f'input-{r["rate"]}/continuous_periodic_stereo.wav',static/r['file'],
   group=str(r['set_index']),probe='continuous_periodic_stereo.wav',history=r['history'],cold_name=f'set{r["set_index"]:02d}_static')
 color=V7/'settled-controls';p=color/'plan-fatstack.json'
 for c in json.loads(p.read_text())['cases']:
  for label in ['full','half']:
   add('color32',p,96000,128,c,color/'inputs'/(label+'.wav'),color/'fatstack'/c['name']/(label+'.wav'),
    group=c['name'].rsplit('_',1)[0],probe=label+'.wav',history=c['name'].rsplit('_',1)[1],cold_name=c['name'].rsplit('_',1)[0]+'_static')
 for index,r in enumerate(rr):r['id']=f'{r["cohort"]}/{index:04d}'
 assert len(rr)==1056
 return rr,plans

def prepare():
 assert not (OUT/'FROZEN-BEFORE.json').exists()
 rr,plans=dataset();source=BASE.read_text();assert sha(BASE)=='ced2fbc53d2e99fdeddacf2992fad0de21e7e36ca637c7840bc34cf210213857'
 (OUT/'H0.cpp').write_text(source)
 helper='''// Round graph buffers at module outputs; internal state remains double.
static void roundModuleBuffer(double (&buffer)[2][64], int count) {
    for (int ch=0;ch<2;++ch) for (int n=0;n<count;++n)
        buffer[ch][n]=static_cast<float>(buffer[ch][n]);
}

'''
 point='class Fatstack : public mpc::Plugin {';assert source.count(point)==1;modified=source.replace(point,helper+point)
 for stage in ['stage','3','4','5']:
  point=f'idleGates[{stage}].end(a[0],a[1],b[0],b[1],count,sampleRate);';assert modified.count(point)==1
  modified=modified.replace(point,'roundModuleBuffer(b,count);\n            '+point)
 (OUT/'H1.cpp').write_text(modified)
 (OUT/'H1.patch').write_text(''.join(difflib.unified_diff(source.splitlines(True),modified.splitlines(True),fromfile='frozen207 H0',tofile='private float-module-buffer H1')))
 dump(OUT/'DATASETS.json',{'records':rr,'counts':{c:sum(r['cohort']==c for r in rr) for c in sorted({r['cohort'] for r in rr})}})
 prior={'exact_variant_found':False,'scope':'Search of earlier source/scripts/reports including v4/v5/v6/v7 HP arithmetic, Color state/ramp and dynamics models.',
  'distinct_prior_tests':[
   {'path':'tools/trial_color_precision_v6.py','scope':'Float Color internal state and chained-FMA kernel; not this boundary-only cast.'},
   {'path':'tools/trial_color_ramp_v6.py','scope':'Color coefficient/state/ramp arithmetic change; not boundary-only cast.'},
   {'path':'tools/research_sample_color_schedule.py','scope':'Isolated Color arithmetic predictor returns float output, not joint exact-HP/Gain/comp/limiter full graph.'},
   {'path':'tools/research_hp_arithmetic_v5.py','scope':'Earlier isolated HP/C0/order/gain arithmetic grid before identified HPs; no final207 whole-module-boundary-only cast.'}],
  'peer_constraints':'Linear knows no exact prior boundary-only cast; dynamics prior float envelope test is distinct. Exact measured HP outputs already use float state/output.'}
 dump(OUT/'PRIOR-SEARCH.json',prior)
 declaration={'scope':'ONE general private buffer-rounding hypothesis; existing data selection only. No new reference/input/control plan or coefficient/constant fit.',
  'H0':'Exact frozen207 ced source. Its native output must reproduce every corresponding existing ARM golden byte before H1 interpretation.',
  'H1':'Round b[ch][n] through float at every module output before existing idle end detection/next module: HP1,HP2,Color,InputGain,comp/makeup,limiter. At adopted rates HP outputs are already float. Keep Color/envelope/internal states, coefficients, targets, clocks, smoothing, gates/thresholds and operation order otherwise unchanged.',
  'not_prior_float_Color_model':'Color process() remains the same double-state filter. Only its returned graph-buffer samples are rounded; processMeasured is not extended to Color.',
  'selection_corpora':'Legacy616 plus V6fresh243 and V7reference84. V7arbitraryOutput9 and prior104static histories are separate functional/static guards; no reference claim for them.',
  'engineering_gate':[
   'All outputs finite; all1056 H0 complete native outputs exactly match frozen ARM goldens.',
   'In EACH reference corpus legacy616,v6fresh243,v7ref84 at EACH rate44100,48000,96000, audio-only mean complete RMSE must strictly decrease. Silence is retained separately.',
   'No corpus/rate worst complete raw maximum may increase by >1e-6FS.',
   'Among static initial C0/no-event reference controls at every corpus/rate, number passing full raw1e-6 must not decrease.',
   'All162 meaningful four-control history windows and72 nonstatic Color history windows must remain within1e-6FS of the candidate cold/static history at matching absolute input positions.'],
  'reporting':'Every case/rate/corpus maximum/RMS regression, complete raw1e-6 pass/fail and changed word is retained. No averaging across rates to hide a regression. A passing engineering gate is not acceptance or proof of reference equality; independent new validation would still be required.',
  'baseline_residual_diagnostics':'Existing complete raw records, chronological0–5/5–20/20–100/100–500ms/after500ms, later-event20ms windows, and unwindowed complete-record FFT Parseval energy partitions0–200/200–5000/5000–20000/>20000Hz. Diagnostic bands are not an isolated-stage identification or acceptance score.',
  'static_targets':'No path-dependent target/endpoint table, state-conditioned target law or steady coefficient retune. Existing absolute current-setting targets are textually retained.',
  'source_hashes':{'H0.cpp':sha(OUT/'H0.cpp'),'H1.cpp':sha(OUT/'H1.cpp')},'counts':{c:sum(r['cohort']==c for r in rr) for c in sorted({r['cohort'] for r in rr})}}
 dump(OUT/'DECLARATION.json',declaration)
 frozen_sdk=OUT/'sdk';frozen_sdk.mkdir()
 for name in ['mpc_plugin.h','mpc_vst2_abi.h','mpc_resources.h']:(frozen_sdk/name).write_bytes((SDK/'framework'/name).read_bytes())
 if (SDK/'LICENSE').exists():(frozen_sdk/'LICENSE').write_bytes((SDK/'LICENSE').read_bytes())
 (OUT/'FastApproxMath.h').write_bytes((V7/'candidate/sanitizer/results/FastApproxMath.h').read_bytes())
 assert sha(OUT/'FastApproxMath.h')=='045045860b5fbb610c57577b8781e4450ddf5c80eace18657dce2f45b2df6ed4'
 files={}
 for r in rr:
  for key in ['plan','input','golden','reference']:
   if r[key] is not None and r[key] not in files:files[r[key]]=sha(r[key])
 for p in [BASE,Path(__file__),Path(api.__file__),OUT/'H0.cpp',OUT/'H1.cpp',OUT/'H1.patch',OUT/'FastApproxMath.h',OUT/'DECLARATION.json',OUT/'DATASETS.json',OUT/'PRIOR-SEARCH.json']+list(frozen_sdk.iterdir()):files[str(p)]=sha(p)
 flags=['clang++','-std=c++17','-O3','-fvisibility=hidden','-shared','-dynamiclib','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1']
 dump(OUT/'FROZEN-BEFORE.json',{'before_any_new_native_audio':True,'files':files,'flags':flags,'compiler_version':subprocess.check_output(['clang++','--version'],text=True)})
 print('Frozen one H1 boundary-cast hypothesis and1056 existing cases before new native output.',flush=True)

def check():
 lock=json.loads((OUT/'FROZEN-BEFORE.json').read_text())
 for p,h in lock['files'].items():assert sha(p)==h,p
 return lock

def build():
 lock=check();builds={}
 for label in ['H0','H1']:
  d=OUT/'native-build'/label;d.mkdir(parents=True)
  (d/'model.cpp').write_bytes((OUT/(label+'.cpp')).read_bytes());(d/'FastApproxMath.h').write_bytes((OUT/'FastApproxMath.h').read_bytes());(d/'bridge.cpp').write_text(api.BRIDGE)
  command=lock['flags']+['-I'+str(OUT/'sdk'),str(d/'bridge.cpp'),'-o',str(d/'render.dylib')]
  p=subprocess.run(command,capture_output=True,text=True);(d/'compile.log').write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr
  builds[label]={'command':command,'files':{str(p.relative_to(OUT)):sha(p) for p in d.iterdir() if p.is_file()}}
 dump(OUT/'BUILD-FROZEN-BEFORE.json',{'before_any_new_native_audio':True,'source_lock_sha256':sha(OUT/'FROZEN-BEFORE.json'),'builds':builds});check()

def metric(a,b):
 e=a.astype(float)-b.astype(float)
 return {'max_abs_error':float(np.max(abs(e))),'rmse':float(np.sqrt(np.mean(e*e))),'sum_squared_error':float(np.sum(e*e)),
  'samples':int(a.size),'exact':a.tobytes()==b.tobytes(),'different_float_words':int(np.count_nonzero(a.view(np.uint32)!=b.view(np.uint32))),
  'passes_1e_minus6':bool(np.max(abs(e))<=1e-6),'samples_over_1e_minus6':int(np.count_nonzero(abs(e)>1e-6))}

def category(r):
 p=r['case']['parameters']
 if r['case'].get('events'):return 'automated'
 if p['Color']==0:
  return 'C0_compression' if p['Fatness']!=0 else 'C0_F0_G0' if p['Gain']==.5 else 'C0_F0_Gain'
 return 'Color_F0' if p['Fatness']==0 else 'Color_and_compression'

def baseline_diagnostics():
 check();rr=[r for r in json.loads((OUT/'DATASETS.json').read_text())['records'] if r['reference'] is not None]
 def one(r):
  rate,z=wavfile.read(r['golden']);sr,y=wavfile.read(r['reference']);assert rate==sr==r['rate'];e=z.astype(float)-y.astype(float);n=len(e);time=np.arange(n)/rate
  full=metric(z,y);fr,ch=map(int,np.unravel_index(np.argmax(abs(e)),e.shape));windows={}
  for name,mask in [('0_5ms',time<.005),('5_20ms',(time>=.005)&(time<.02)),('20_100ms',(time>=.02)&(time<.1)),('100_500ms',(time>=.1)&(time<.5)),('after500ms',time>=.5)]:
   v=e[mask];windows[name]={'max_abs_error':float(np.max(abs(v))) if len(v) else 0.,'sum_squared_error':float(np.sum(v*v)),'samples':int(v.size),'rmse':float(np.sqrt(np.mean(v*v))) if len(v) else 0.}
  ef=np.fft.rfft(e,axis=0);yf=np.fft.rfft(y.astype(float),axis=0);freq=np.fft.rfftfreq(n,1/rate);w=np.full(len(freq),2.);w[0]=1.
  if n%2==0:w[-1]=1.
  ep=np.mean(abs(ef)**2,axis=1)*w/(n*n);yp=np.mean(abs(yf)**2,axis=1)*w/(n*n)
  assert np.isclose(np.sum(ep),full['rmse']**2,rtol=1e-10,atol=1e-25)
  bands=[]
  for name,lo,hi in [('low_0_200',0,200),('mid_200_5000',200,5000),('high_5000_20000',5000,20000),('above20000',20000,np.inf)]:
   mask=(freq>=lo)&(freq<hi);power=float(np.sum(ep[mask]));ref=float(np.sum(yp[mask]));bands.append({'band':name,'error_mean_square':power,'reference_mean_square':ref,'error_energy_fraction':power/max(full['rmse']**2,1e-300)})
  _,x=wavfile.read(r['input'])
  return {'id':r['id'],'cohort':r['cohort'],'rate':rate,'case':r['case']['name'],'group':r['group'],'probe':r['probe'],'settings_family':category(r),'silence':bool(not np.any(x)),
   'raw':full,'maximum':{'frame':fr,'channel':ch,'time_seconds':fr/rate,'reference':float(y[fr,ch]),'candidate':float(z[fr,ch])},'windows':windows,'FFT_bands':bands}
 with ThreadPoolExecutor(max_workers=4) as pool:rows=list(pool.map(one,rr))
 summaries=[]
 for cohort in sorted({r['cohort'] for r in rows}):
  for family in sorted({r['settings_family'] for r in rows if r['cohort']==cohort}):
   ss=[r for r in rows if r['cohort']==cohort and r['settings_family']==family and not r['silence']]
   if not ss:continue
   summaries.append({'cohort':cohort,'family':family,'audio_recordings':len(ss),'passes_1e_minus6':sum(r['raw']['passes_1e_minus6'] for r in ss),'worst_max':max(r['raw']['max_abs_error'] for r in ss),
    'mean_rmse':float(np.mean([r['raw']['rmse'] for r in ss])),'maxima_before20ms':sum(r['maximum']['time_seconds']<.02 for r in ss),
    'window_error_energy':{name:sum(r['windows'][name]['sum_squared_error'] for r in ss) for name in ss[0]['windows']},
    'FFT_error_mean_square_sum':{b['band']:sum(r['FFT_bands'][i]['error_mean_square'] for r in ss) for i,b in enumerate(ss[0]['FFT_bands'])}})
 check();dump(OUT/'BASELINE-RESIDUALS.json',{'scope':'Existing baseline audio only; complete raw primary, temporal and full-record unwindowed FFT Parseval partitions descriptive. No model outputs/fits.','summaries':summaries,'rows':rows,
  'limits':['Color/Gain/Fatness joint controls cannot uniquely identify one wrong stage.','Full-record unwindowed FFT includes startup/event leakage and is not an isolated filter transfer.','Odd/reused probes retain their cohort labels and are not new independent waveforms.']})
 print('Localized',len(rows),'existing reference recordings.',flush=True)

def evaluate():
 check();build=json.loads((OUT/'BUILD-FROZEN-BEFORE.json').read_text())
 for b in build['builds'].values():
  for p,h in b['files'].items():assert sha(OUT/p)==h,p
 renderers={label:api.NativeRenderer(OUT/'native-build'/label/'render.dylib') for label in ['H0','H1']}
 rr=json.loads((OUT/'DATASETS.json').read_text())['records'];dest=OUT/'native-audio';dest.mkdir();done=0
 def one(r):
  nonlocal done
  rate,x=wavfile.read(r['input']);sr,golden=wavfile.read(r['golden']);assert sr==rate==r['rate']
  c=r['case'];z={label:api.render_audio(renderer,x,rate,r['block'],c['parameters'],c.get('events',[])) for label,renderer in renderers.items()}
  assert z['H0'].tobytes()==golden.tobytes(),('H0 golden mismatch',r['id'],c['name'])
  assert np.isfinite(z['H1']).all(),r['id'];p=dest/(r['id']+'.f32');p.parent.mkdir(exist_ok=True);z['H1'].tofile(p)
  raw=None
  if r['reference'] is not None:
   sr,y=wavfile.read(r['reference']);assert sr==rate;raw={label:metric(a,y) for label,a in z.items()}
  row={'id':r['id'],'cohort':r['cohort'],'rate':rate,'case':c['name'],'group':r['group'],'probe':r['probe'],'settings_family':category(r),'silence':bool(not np.any(x)),
   'H0_ARM_golden_exact':True,'H1_sha256':sha(p),'H1_vs_H0':metric(z['H1'],z['H0']),'reference_errors':raw}
  if raw is not None:
   row['max_regression']=raw['H1']['max_abs_error']-raw['H0']['max_abs_error'];row['rmse_regression']=raw['H1']['rmse']-raw['H0']['rmse']
  done+=1
  if done%100==0:print('Native cases completed',done,flush=True)
  return row
 with ThreadPoolExecutor(max_workers=4) as pool:rows=list(pool.map(one,rr))
 check();dump(OUT/'NATIVE-RESULTS.json',{'rows':rows,'all1056_H0_goldens_exact':True,'all_H1_outputs_finite':True})
 print('Finished1056 H0/H1 cases; all H0 ARM goldens exact.',flush=True)

def summarize():
 check();rows=json.loads((OUT/'NATIVE-RESULTS.json').read_text())['rows'];records=json.loads((OUT/'DATASETS.json').read_text())['records'];summary=[];gates=[]
 for cohort in ['legacy616','v6fresh243','v7ref84']:
  for rate in [44100,48000,96000]:
   ss=[r for r in rows if r['cohort']==cohort and r['rate']==rate and not r['silence']]
   a={'cohort':cohort,'rate':rate,'audio_recordings':len(ss),'H0_mean_rmse':float(np.mean([r['reference_errors']['H0']['rmse'] for r in ss])),
    'H1_mean_rmse':float(np.mean([r['reference_errors']['H1']['rmse'] for r in ss])),
    'H0_worst_max':max(r['reference_errors']['H0']['max_abs_error'] for r in ss),'H1_worst_max':max(r['reference_errors']['H1']['max_abs_error'] for r in ss),
    'H0_passes_1e_minus6':sum(r['reference_errors']['H0']['passes_1e_minus6'] for r in ss),'H1_passes_1e_minus6':sum(r['reference_errors']['H1']['passes_1e_minus6'] for r in ss),
    'strict_RMS_improved':sum(r['rmse_regression']<0 for r in ss),'strict_RMS_regressed':sum(r['rmse_regression']>0 for r in ss),'strict_max_regressed':sum(r['max_regression']>0 for r in ss),
    'max_regressions_over1e_minus6':sum(r['max_regression']>1e-6 for r in ss),'maximum_case_max_regression':max(r['max_regression'] for r in ss)}
   c0=[r for r in ss if r['settings_family'] in ['C0_compression','C0_F0_G0','C0_F0_Gain']]
   a['C0_static_cases']=len(c0);a['C0_H0_passes']=sum(r['reference_errors']['H0']['passes_1e_minus6'] for r in c0);a['C0_H1_passes']=sum(r['reference_errors']['H1']['passes_1e_minus6'] for r in c0)
   a['gate_mean_strictly_improves']=a['H1_mean_rmse']<a['H0_mean_rmse'];a['gate_worst_max']=a['H1_worst_max']<=a['H0_worst_max']+1e-6;a['gate_C0_passes']=a['C0_H1_passes']>=a['C0_H0_passes'];summary.append(a)
   gates += [a['gate_mean_strictly_improves'],a['gate_worst_max'],a['gate_C0_passes']]
 static=[]
 for r in records:
  if r['cohort'] not in ['static72','color32']:continue
  cold=next(q for q in records if q['cohort']==r['cohort'] and q['rate']==r['rate'] and q['case']['name']==r['cold_name'] and q['probe']==r['probe'])
  a=np.fromfile(OUT/'native-audio'/(r['id']+'.f32'),np.float32).reshape((-1,2));b=np.fromfile(OUT/'native-audio'/(cold['id']+'.f32'),np.float32).reshape((-1,2))
  for wait in [2,10,20]:
   lo=(4+wait)*r['rate'];hi=lo+r['rate']//4
   static.append({'id':r['id'],'cohort':r['cohort'],'case':r['case']['name'],'rate':r['rate'],'probe':r['probe'],'history':r['history'],'wait_seconds':wait,**metric(a[lo:hi],b[lo:hi])})
 meaningful=[r for r in static if r['history']!='static'];assert len([r for r in meaningful if r['cohort']=='static72'])==162 and len([r for r in meaningful if r['cohort']=='color32'])==72
 static_pass=all(r['passes_1e_minus6'] for r in meaningful);gates.append(static_pass)
 decision='PROMISING_SELECTION_ONLY_REQUIRES_INDEPENDENT_VALIDATION' if all(gates) else 'REJECT_ENGINEERING_GATE_NO_PROMOTION'
 check();dump(OUT/'RESULTS.json',{'decision':decision,'summary_by_corpus_rate':summary,'static_guard_pass':static_pass,'static_guard_worst_max':max(r['max_abs_error'] for r in meaningful),
  'static_history_windows':static,'all_per_case_results':'NATIVE-RESULTS.json','all_H0_goldens_exact':True,'all_H1_finite':True,
  'no_new_reference_or_production_Git_device_changes':True,'limitation':'All source selection uses existing data; no result establishes exact reference identity or independent generalization.'})
 print(json.dumps({'decision':decision,'summary':summary,'static_guard_pass':static_pass,'static_worst':max(r['max_abs_error'] for r in meaningful)},indent=2),flush=True)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('stage',choices=['prepare','build','baseline_diagnostics','evaluate','summarize']);a=p.parse_args();globals()[a.stage]()
