from pathlib import Path
import sys,ctypes,json,hashlib,subprocess
sys.dont_write_bytecode=True
import numpy as np
from scipy.io import wavfile
import run as m
O=m.O/'fresh';HOST=m.P.parents[1]/'FATSTACK-build/fatstack-mpc/build-mac/FatstackRender_artefacts/Release/FatstackRender'
HOST=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/build-mac/FatstackRender_artefacts/Release/FatstackRender')
PLUGIN=Path('/Library/Audio/Plug-Ins/VST3/SausageFattener.vst3')
def prepare():
 O.mkdir();files=[Path(__file__),m.O/'FROZEN-BEFORE.json',m.O/'PROTOCOL.json',HOST,PLUGIN/'Contents/MacOS/SausageFattener']
 rows=[]
 for rate in [48000,96000]:
  t=np.arange(int(rate*1.31))/rate;rng=np.random.default_rng(202612170136+rate)
  x=np.stack([sum(np.sin(2*np.pi*f*t+rng.uniform(-np.pi,np.pi)) for f in [41,113,337,1151,3907])*.00039 for ch in range(2)],axis=1)
  x+=(rng.standard_normal(x.shape)*.000021);x=x.astype(np.float32);x[:389]=0
  inp=O/f'input-{rate}';inp.mkdir();wavfile.write(inp/'probe.wav',rate,x);files.append(inp/'probe.wav');cases=[]
  for db in [0.,-11.3,11.3,-36.,36.,99.]:
   hot=db==99.;g=36. if hot else db;name='hot_pm36' if hot else 'static_'+str(db)
   if hot:
    # Same new waveform at high level; both static and event paths remain complete raw.
    y=(x*260).astype(np.float32);wavfile.write(inp/'hot.wav',rate,y)
   events=[{'frame':int(rate*.413),'parameters':{'Gain':0.}}, {'frame':int(rate*.827),'parameters':{'Gain':1.}}] if hot else []
   c={'parameters':{'Output':.8,'Fatness':.65 if hot else 0.,'Color':.4 if hot else 0.,'Gain':(g+36)/72},'events':events}
   b=json.loads(json.dumps(c))
   if abs(g)<=24:
    b=m.api.convert(c,72,48)
   ref={'name':name,'parameters':{'0':c['parameters']['Fatness'],'1':c['parameters']['Color'],'2':c['parameters']['Gain']},'events':[{'frame':e['frame'],'parameters':{'2':e['parameters']['Gain']}} for e in events]}
   cases.append(ref);rows.append({'index':len(rows),'id':f'fresh/{rate}/{name}','cohort':'fresh_expanded' if abs(g)>24 else 'fresh_overlap','rate':rate,'block':128,'input':str(inp/('hot.wav' if hot else 'probe.wav')),'reference':str(O/f'reference-{rate}'/name/('hot.wav' if hot else 'probe.wav')),'H0_case':b,'H1_case':c,'golden':None,'requested_dB':g})
  files.append(inp/'hot.wav');p=O/f'plan-{rate}.json';m.dump(p,{'cases':cases});files.append(p)
 m.dump(O/'RECORDS.json',rows);files.append(O/'RECORDS.json')
 m.dump(O/'PROTOCOL.json',{'source':'Frozen currentc655 minimal Gain candidate, no changes from selection','seed':'202612170136+rate','design':'12 fresh complete stereo records at48/96k: Gain0,+/-11.3,+/-36 static plus hot +/-36 automation. Host renders both waveform files for every case; indexed cases score declared intended waveform only. No source/parameter fitting.','gates':'Gain0 exact; overlap every peak/RMS score worsens by no more than1e-6FS, physical encoding <=2e-5dB; expanded static improves; retain all hot failures. Existing original strict any-RMS gate remains FAILED.','primary':'Every raw stereo frame, no trim alignment fit or normalization','prediction_lock':'All H0/H1 native audio predictions pinned before any new reference audio'});files.append(O/'PROTOCOL.json')
 for label in ['H0','H1']:files.extend([m.O/'build'/label/'render.dylib',m.O/(label+'.cpp')])
 m.dump(O/'FROZEN-BEFORE.json',{'before_outputs':True,'files':{str(p):m.sha(p) for p in files}})
def check():
 for p,h in json.loads((O/'FROZEN-BEFORE.json').read_text())['files'].items():assert m.sha(p)==h,p

def predict():
 check();arr=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');ints=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS');files=[]
 for label in ['H0','H1']:
  lib=ctypes.CDLL(str(m.O/'build'/label/'render.dylib'));lib.render_schedule.argtypes=[ctypes.c_int,arr,arr,arr,ctypes.c_int,ints,arr,ctypes.c_int,ctypes.c_double]
  dest=O/'audio'/label;dest.mkdir(parents=True)
  for r in json.loads((O/'RECORDS.json').read_text()):
   sr,x=wavfile.read(r['input']);x=np.ascontiguousarray(x,np.float32);y=np.empty_like(x);c=r[label+'_case'];cur=dict(c['parameters']);initial=np.array([cur[k] for k in m.api.KEYS],np.float32);ef=[];ev=[]
   for e in c.get('events',[]):cur.update(e['parameters']);ef.append(e['frame']);ev.extend(cur[k] for k in m.api.KEYS)
   assert lib.render_schedule(len(x),x,y,initial,len(ef),np.array(ef,np.int32),np.array(ev,np.float32),128,float(sr))==0
   assert np.isfinite(y).all();p=dest/f"{r['index']:03d}.npy";np.save(p,y);files.append(p)
 check();m.dump(O/'PREDICTIONS-BEFORE-REFERENCE.json',{'files':{str(p):m.sha(p) for p in files}})
def reference():
 check()
 for p,h in json.loads((O/'PREDICTIONS-BEFORE-REFERENCE.json').read_text())['files'].items():assert m.sha(p)==h
 runs=[]
 for rate in [48000,96000]:
  cmd=[str(HOST),'--plugin',str(PLUGIN),'--input',str(O/f'input-{rate}'),'--output',str(O/f'reference-{rate}'),'--plan',str(O/f'plan-{rate}.json'),'--sample-rate',str(rate),'--block-size','128']
  q=subprocess.run(cmd,capture_output=True,text=True);(O/f'reference-{rate}.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr;runs.append({'command':cmd,'files':{str(p):m.sha(p) for p in (O/f'reference-{rate}').rglob('*') if p.is_file()}})
 m.dump(O/'REFERENCE-PROVENANCE.json',runs)
def evaluate():
 check();rows=[]
 for r in json.loads((O/'RECORDS.json').read_text()):
  sr,ref=wavfile.read(r['reference']);ys={k:np.load(O/'audio'/k/f"{r['index']:03d}.npy") for k in ['H0','H1']};rows.append({'index':r['index'],'id':r['id'],'cohort':r['cohort'],'metrics':{k:m.api.metric(y,ref) for k,y in ys.items()},'candidate_vs_baseline':m.api.metric(ys['H1'],ys['H0'])})
 m.dump(O/'RESULTS.json',{'all_finite':True,'rows':rows});print(json.dumps(rows,indent=2))
if __name__=='__main__':globals()[sys.argv[1]]()
