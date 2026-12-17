from pathlib import Path
import sys,json,hashlib,subprocess,ctypes,gzip,importlib.util
import numpy as np
from scipy.io import wavfile
O=Path(__file__).resolve().parent;F=O/'fresh';W=O.parents[1];HOST=W/'FATSTACK-build/fatstack-mpc/build-mac/FatstackRender_artefacts/Release/FatstackRender';REF=Path('/Library/Audio/Plug-Ins/VST3/SausageFattener.vst3');PLUGIN=O/'wrapper-build/FATSTACK_artefacts/Release/VST3/Fatstack Wide Experimental.vst3'
spec=importlib.util.spec_from_file_location('proxy',O.parent/'shared/perceptual.py');proxy=importlib.util.module_from_spec(spec);spec.loader.exec_module(proxy)
def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def prepare():
 F.mkdir();rows=[]
 for rate in [48000,96000]:
  rng=np.random.default_rng(202612172036+rate);t=np.arange(rate*2)/rate
  x=np.stack([.0003*np.sin(2*np.pi*53*t+.2*ch)+.00015*sum(np.sin(2*np.pi*f*t+rng.uniform(-np.pi,np.pi)) for f in [149,421,1201,3797]) for ch in range(2)],axis=1)
  for beat in [.19,.61,1.07,1.59]:
   dt=np.maximum(0,t-beat);env=np.exp(-dt*37)*(t>=beat);x+=env[:,None]*(.0007*rng.normal(size=x.shape)+.0009*np.sin(2*np.pi*(75*dt+40*dt*np.exp(-dt*15)))[:,None])
  x=x.astype(np.float32);x[:int(.073*rate)]=0;inp=F/f'input-{rate}';inp.mkdir();wavfile.write(inp/'quiet.wav',rate,x);wavfile.write(inp/'hot.wav',rate,x*120)
  refs=[];actual=[]
  for name,g,fc,hot in [('minus36',-36,False,False),('plus36',36,False,False),('overlap11p3',11.3,True,True),('hot_events',36,True,True)]:
   n=(g+36)/72;c={'parameters':{'Output':.8,'Fatness':.5 if fc else 0.,'Color':.25 if fc else 0.,'Gain':n},'events':[]}
   if name=='hot_events':c['events']=[{'frame':int(.519*rate),'parameters':{'Gain':0.}},{'frame':int(1.213*rate),'parameters':{'Gain':1.}}]
   b=json.loads(json.dumps(c))
   if name=='overlap11p3':b['parameters']['Gain']=(g+24)/48
   i=len(rows);rows.append({'id':f'fresh/{rate}/{name}','cohort':'fresh_overlap' if name=='overlap11p3' else 'fresh_expanded_capability','rate':rate,'block':128,'input':str(inp/('hot.wav' if hot else 'quiet.wav')),'reference':str(F/f'reference-{rate}'/name/('hot.wav' if hot else 'quiet.wav')),'H0_case':b,'H1_case':c,'name':name})
   refs.append({'name':name,'parameters':{'0':c['parameters']['Fatness'],'1':c['parameters']['Color'],'2':n},'events':[{'frame':e['frame'],'parameters':{'2':e['parameters']['Gain']}} for e in c['events']]});actual.append({'name':name,**c})
  dump(F/f'ref-plan-{rate}.json',{'cases':refs});dump(F/f'wide-plan-{rate}.json',{'cases':actual})
 dump(F/'RECORDS.json',rows);dump(F/'PROTOCOL.json',{'design':'8 genuinely fresh fixed-source records,2 seconds stereo bass/drums/harmonics,73ms startup silence,48/96k; seed202612172036+rate. Per rate static+/-36 F0C0 quiet; overlap+11.3 F50C25 hot; +/-36 event F50C25 hot at.519/1.213 sec.','primary':'All stereo samples raw; no gain fit/alignment/trim/normalization; physical overlap separately mapped H0+/-24 H1+/-36. Expanded endpoints explicit capability comparisons. All outputs/failures retained.','proxy':'Same immutable round4 proxy and guard; fresh separate from187 known. No fitting. Predictions pinned before licensed reference output. Actual private wide wrapper rendered using same public host and schedule.'})
 files=[p for p in F.rglob('*') if p.is_file()]+[Path(__file__),O/'PROTOCOL.json',O/'project/plugins/Fatstack/src/Fatstack.cpp',O/'project/desktop/PluginProcessor.cpp',O.parent/'shared/perceptual.py',HOST,PLUGIN/'Contents/MacOS/Fatstack Wide Experimental']+[O/'native'/k/'render.dylib' for k in ['H0','H1']]
 dump(F/'FROZEN-BEFORE.json',{'before_predictions_and_reference':True,'files':{str(p):sha(p) for p in files}})
def check():
 for p,h in json.loads((F/'FROZEN-BEFORE.json').read_text())['files'].items():assert sha(Path(p))==h,p

def predict():
 check();arr=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');ints=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS');keys=['Output','Fatness','Color','Gain'];files=[]
 for label in ['H0','H1']:
  lib=ctypes.CDLL(str(O/'native'/label/'render.dylib'));lib.render_schedule.argtypes=[ctypes.c_int,arr,arr,arr,ctypes.c_int,ints,arr,ctypes.c_int,ctypes.c_double];d=F/'audio'/label;d.mkdir(parents=True)
  for i,r in enumerate(json.loads((F/'RECORDS.json').read_text())):
   sr,x=wavfile.read(r['input']);x=np.ascontiguousarray(x,np.float32);y=np.empty_like(x);c=r[label+'_case'];cur=dict(c['parameters']);initial=np.array([cur[k] for k in keys],np.float32);ef=[];ev=[]
   for e in c.get('events',[]):cur.update(e['parameters']);ef.append(e['frame']);ev.extend(cur[k] for k in keys)
   assert lib.render_schedule(len(x),x,y,initial,len(ef),np.array(ef,np.int32),np.array(ev,np.float32),128,float(sr))==0 and np.isfinite(y).all();p=d/f'{i:03d}.npy.gz'
   with gzip.open(p,'wb',compresslevel=3) as f:np.save(f,y)
   files.append(p)
 dump(F/'PREDICTIONS-BEFORE-REFERENCE.json',{'files':{str(p):sha(p) for p in files}})
def reference():
 check()
 for p,h in json.loads((F/'PREDICTIONS-BEFORE-REFERENCE.json').read_text())['files'].items():assert sha(Path(p))==h
 logs=[]
 for rate in [48000,96000]:
  for label,plugin,plan in [('reference',REF,'ref'),('wrapper',PLUGIN,'wide')]:
   cmd=[str(HOST),'--plugin',str(plugin),'--input',str(F/f'input-{rate}'),'--output',str(F/f'{label}-{rate}'),'--plan',str(F/f'{plan}-plan-{rate}.json'),'--sample-rate',str(rate),'--block-size','128'];q=subprocess.run(cmd,capture_output=True,text=True);(F/f'{label}-{rate}.log').write_text(q.stdout+q.stderr);logs.append({'command':cmd,'returncode':q.returncode});dump(F/'HOST-COMMANDS.json',logs);assert q.returncode==0
 check()
def evaluate():
 check();scores=proxy.trial_scores(F);rows=[]
 for i,r in enumerate(json.loads((F/'RECORDS.json').read_text())):
  sr,y=wavfile.read(F/f"wrapper-{r['rate']}"/r['name']/Path(r['input']).name);_,ref=wavfile.read(r['reference']);native=proxy.load_array(F/'audio/H1'/f'{i:03d}.npy.gz');row={'id':r['id'],'models':{k:proxy.features(proxy.load_array(F/'audio'/k/f'{i:03d}.npy.gz'),ref,sr) for k in ['H0','H1']},'wrapper':proxy.features(y,ref,sr),'wrapper_vs_native_peak_FS':float(np.max(abs(y.astype(float)-native.astype(float))))};rows.append(row)
 dump(F/'WRAPPER-RESULTS.json',{'rows':rows,'all_finite':True});print(json.dumps({k:v for k,v in scores.items() if k!='rows'}))
if __name__=='__main__':
 for step in sys.argv[1:]:globals()[step]()
