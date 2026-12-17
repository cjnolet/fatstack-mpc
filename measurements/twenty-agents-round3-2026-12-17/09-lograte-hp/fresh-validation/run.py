from pathlib import Path
import sys,json,hashlib,shutil,ctypes,subprocess,gzip,io,os
import numpy as np
from scipy.io import wavfile
O=Path(__file__).resolve().parent;S=O.parent.parent/'shared';sys.path.insert(0,str(S));import runner_store as R
HOST=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/build-mac/FatstackRender_artefacts/Release/FatstackRender');PLUGIN=Path('/Library/Audio/Plug-Ins/VST3/SausageFattener.vst3')
rates=[46000,64000,72000,88200,92000,48000,96000];seed=202612170903
cases=[{'name':f'F{f}_C{c}','parameters':{'0':f/100,'1':c/100,'2':.5}} for f,c in [(0,0),(50,0),(0,25),(50,25)]]
def check(p):
 for name,h in json.loads(p.read_text())['files'].items():assert R.sha(name)==h,name
def freeze(p,files,**extra):R.dump(p,{'files':{str(x):R.sha(x) for x in files},**extra})
def store(p,y):
 p.parent.mkdir(parents=True,exist_ok=True);b=io.BytesIO();np.save(b,y);raw=b.getvalue();key=hashlib.sha256(raw).hexdigest();cache=S.parent/'audio-store';dest=cache/(key+'.npy.gz')
 if not dest.exists():
  with gzip.open(dest,'wb',compresslevel=3) as f:f.write(raw)
 with gzip.open(dest,'rb') as f:assert hashlib.sha256(f.read()).hexdigest()==key
 os.link(dest,p)
def load(p):
 with gzip.open(p,'rb') as f:return np.load(f,allow_pickle=False)
def run():
 assert not (O/'FROZEN-BEFORE.json').exists()
 records=[]
 for rate in rates:
  rng=np.random.default_rng(seed+rate);n=int(1.15*rate)+139;t=np.arange(n)/rate;freq=[23.7,59.1,177.3,431.7,1301.9,4913.3,12979.7];ph=rng.uniform(-np.pi,np.pi,(2,len(freq)))
  x=np.stack([sum(np.sin(2*np.pi*f*t+ph[c,j]) for j,f in enumerate(freq))*.012 for c in range(2)],axis=1)
  x+=rng.normal(0,.0015,x.shape)
  for c in range(2):
   for j,start in enumerate([.021+c*.003,.163+c*.009,.411+c*.017,.703+c*.011]):
    tt=t-start;mask=(tt>=0)&(tt<.17);x[mask,c]+=(.21+.045*j)*np.exp(-tt[mask]*(21+j*5))*np.sin(2*np.pi*(31.3+17.1*j+c*3.7)*tt[mask]+.11)
  x[(t>=.54)&(t<.62)]*=.035;x[t<.0137]=0;x[t>=1.03]=0
  ip=O/'inputs'/str(rate)/'seeded.wav';ip.parent.mkdir(parents=True);wavfile.write(ip,rate,x.astype(np.float32))
  cs=[dict(c) for c in cases]+[{'name':'F_Gain_events_C0','parameters':{'0':0.,'1':0.,'2':.5},'events':[{'frame':int(rate*.217)+13,'parameters':{'0':.5,'2':.625}},{'frame':int(rate*.537)+29,'parameters':{'0':.75,'2':.375}},{'frame':int(rate*.813)+7,'parameters':{'0':.25,'2':.5}}]}]
  R.dump(O/f'PLAN-{rate}.json',{'cases':cs})
  for c in cs:
   params={'Output':.8,'Fatness':c['parameters']['0'],'Color':c['parameters']['1'],'Gain':c['parameters']['2']};events=[]
   for e in c.get('events',[]):events.append({'frame':e['frame'],'parameters':{{'0':'Fatness','1':'Color','2':'Gain'}[k]:v for k,v in e['parameters'].items()}})
   records.append({'index':len(records),'id':f"{rate}/{c['name']}",'rate':rate,'block':128,'input':str(ip),'reference':str(O/'reference'/str(rate)/c['name']/'seeded.wav'),'cohort':'fresh_anchor' if rate in [48000,96000] else 'fresh_offanchor','case':{'name':c['name'],'parameters':params,'events':events}})
 R.dump(O/'RECORDS.json',records)
 protocol={'source':'Exact selected source; no tuning after selection or fresh outputs.','seed':seed,'rates':rates,'cases_per_rate':5,'frames':'1.15*rate +139','waveform':'New independent stereo phases/noise/transients;13.7ms initial digital silence, asymmetric decays, low tones, amplitude dip, zero tail after1.03s.','primary':'Complete raw stereo, no alignment, normalization, trimming or fitted gain.','strict_gate':'finite/exact c655 H0; every record RMS/peak nonregression; no lost1e-6FS peak pass; anchors word-exact.','engineering_screen':'finite/exact c655 H0; no lost1e-6FS pass; every RMS/peak error increase<=1e-6FS; at least one nonsilent H0 RMS>1e-5FS improves both RMS and peak >=1%; anchors exact.','interpretation':'Genuinely fresh validation of fixed selected source, not fitting; any failure retained, no tuning. Fresh H0 recomputed against same exact selected-baseline binary as an execution check, not cached reference accuracy.','freeze_order':'Source/protocol/scripts/inputs before predictions, then all H0/H1 predictions before any reference acquisition.','public_host':'Static public plugin parameters0 Fatness,1 Color,2 Gain; host splits events at exact frame; block128; no warmup/latency compensation.'}
 R.dump(O/'PROTOCOL.json',protocol)
 for label in ['H0','H1']:
  d=O/'build'/label;d.mkdir(parents=True);shutil.copyfile(O.parent/'trial'/(label+'.cpp'),d/'model.cpp')
  for f in ['bridge.cpp','FastApproxMath.h']:shutil.copyfile(S/f,d/f)
 files=[p for p in O.rglob('*') if p.is_file()]+[HOST,S/'runner_store.py',O.parent/'trial/H0.cpp',O.parent/'trial/H1.cpp']+[R.SDK/p for p in ['mpc_plugin.h','mpc_vst2_abi.h','mpc_resources.h']]
 freeze(O/'FROZEN-BEFORE.json',files,before_native_and_reference=True)
 a=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');i=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS');builds={}
 for label in ['H0','H1']:
  d=O/'build'/label;cmd=['/Library/Developer/CommandLineTools/usr/bin/clang++','-std=c++17','-O3','-fno-fast-math','-ffp-contract=off','-fno-associative-math','-dynamiclib','-nostdinc++','-isysroot','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-I'+str(R.SDK),str(d/'bridge.cpp'),'-o',str(d/'render.dylib')]
  q=subprocess.run(cmd,capture_output=True,text=True);(d/'compile.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr;builds[label]={'command':cmd,'sha256':R.sha(d/'render.dylib')}
  lib=ctypes.CDLL(str(d/'render.dylib'));lib.render_schedule.argtypes=[ctypes.c_int,a,a,a,ctypes.c_int,i,a,ctypes.c_int,ctypes.c_double]
  prior=ctypes.CDLL(str(O.parent/'trial/build'/label/'render.dylib'));prior.render_schedule.argtypes=lib.render_schedule.argtypes
  for r in records:
   sr,x=wavfile.read(r['input']);p=r['case']['parameters'].copy();order=['Output','Fatness','Color','Gain'];initial=np.array([p[k] for k in order],np.float32);frames=[];vals=[]
   for ev in r['case']['events']:p.update(ev['parameters']);frames.append(ev['frame']);vals.extend(p[k] for k in order)
   args=[len(x),np.ascontiguousarray(x),None,initial,len(frames),np.array(frames,np.int32),np.array(vals,np.float32),128,float(sr)]
   y=np.empty_like(x);args[2]=y;assert lib.render_schedule(*args)==0 and np.isfinite(y).all()
   z=np.empty_like(x);args[2]=z;assert prior.render_schedule(*args)==0 and z.tobytes()==y.tobytes()
   store(O/'native'/label/f"{r['index']:03d}.npy.gz",y)
 R.dump(O/'BUILD.json',builds);check(O/'FROZEN-BEFORE.json')
 freeze(O/'PREDICTIONS-BEFORE-REFERENCE.json',[*list((O/'native').rglob('*.gz')),*list((O/'build').rglob('render.dylib')),O/'BUILD.json',O/'FROZEN-BEFORE.json'],before_reference=True,all70_predictions_finite=True,exact_recompile_parity=True)
 runs=[]
 for rate in rates:
  check(O/'FROZEN-BEFORE.json');check(O/'PREDICTIONS-BEFORE-REFERENCE.json')
  dest=O/'reference'/str(rate);cmd=[str(HOST),'--plugin',str(PLUGIN),'--input',str(O/'inputs'/str(rate)),'--output',str(dest),'--plan',str(O/f'PLAN-{rate}.json'),'--sample-rate',str(rate),'--block-size','128']
  q=subprocess.run(cmd,capture_output=True,text=True);(O/f'reference-{rate}.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
  runs.append({'command':cmd,'returncode':q.returncode,'files':{str(p):R.sha(p) for p in dest.rglob('*') if p.is_file()}});R.dump(O/'REFERENCE-PROVENANCE.json',runs);print('captured',rate,flush=True)
 check(O/'FROZEN-BEFORE.json');check(O/'PREDICTIONS-BEFORE-REFERENCE.json')
 rows=[];indexed=[]
 for r in records:
  sr,ref=wavfile.read(r['reference']);manifest=json.loads((Path(r['reference']).parent/'manifest.json').read_text());assert sr==r['rate'] and manifest['warmup_cycles']==0 and manifest['latency_compensation'] is False and np.isfinite(ref).all()
  ys={label:load(O/'native'/label/f"{r['index']:03d}.npy.gz") for label in ['H0','H1']};assert all(y.shape==ref.shape for y in ys.values())
  m={label:R.metric(y,ref) for label,y in ys.items()};b,c=m['H0'],m['H1'];exact=ys['H0'].tobytes()==ys['H1'].tobytes();lost=b['pass_1e_6'] and not c['pass_1e_6'];di=c['rms_FS']-b['rms_FS'];dp=c['peak_FS']-b['peak_FS']
  rows.append({'index':r['index'],'id':r['id'],'cohort':r['cohort'],'models':m,'native_exact':exact,'lost_pass':lost,'strict_nonregression':di<=0 and dp<=0 and not lost,'engineering_increases_ok':di<=1e-6 and dp<=1e-6,'meaningful':b['rms_FS']>1e-5 and c['rms_FS']<=.99*b['rms_FS'] and c['peak_FS']<=.99*b['peak_FS']})
  indexed.append({'index':r['index'],'id':r['id'],'shape':list(ref.shape),'native':{label:{'path':str(O/'native'/label/f"{r['index']:03d}.npy.gz"),'raw_sha256':hashlib.sha256(ys[label].tobytes()).hexdigest()} for label in ys},'reference':r['reference'],'changed_words':int(np.count_nonzero(ys['H0'].view(np.uint32)!=ys['H1'].view(np.uint32)))})
 controls=all(r['native_exact'] for r in rows if r['cohort']=='fresh_anchor')
 summary={'records':len(rows),'all_finite':True,'exact_recompile_parity':True,'anchor_controls_exact':controls,'rms_improved':sum(r['models']['H1']['rms_FS']<r['models']['H0']['rms_FS'] for r in rows),'rms_regressed':sum(r['models']['H1']['rms_FS']>r['models']['H0']['rms_FS'] for r in rows),'peak_regressed':sum(r['models']['H1']['peak_FS']>r['models']['H0']['peak_FS'] for r in rows),'baseline_passes':sum(r['models']['H0']['pass_1e_6'] for r in rows),'candidate_passes':sum(r['models']['H1']['pass_1e_6'] for r in rows),'strict_gate':controls and all(r['strict_nonregression'] for r in rows),'engineering_screen':controls and all(r['engineering_increases_ok'] and not r['lost_pass'] for r in rows) and any(r['meaningful'] for r in rows),'meaningful_indices':[r['index'] for r in rows if r['meaningful']]}
 R.dump(O/'RESULTS.json',{'summary':summary,'rows':rows});R.dump(O/'SUMMARY.json',summary);R.dump(O/'ALL-FAILURES.json',[r for r in rows if not r['strict_nonregression'] or not r['engineering_increases_ok'] or r['lost_pass']]);R.dump(O/'ARRAY-INDEX.json',indexed);print(json.dumps(summary),flush=True)
if __name__=='__main__':run()
