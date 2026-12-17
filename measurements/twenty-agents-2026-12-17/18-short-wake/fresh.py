from pathlib import Path
import sys,json,hashlib,importlib.util,shutil,subprocess
import numpy as np
from scipy.io import wavfile
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parent; O=ROOT/'fresh';O.mkdir(exist_ok=True)
old=ROOT.parents[1]/'fatstack-parallel-round2-20261217/sample-rates/minimal-wake-fresh/run.py'
spec=importlib.util.spec_from_file_location('freshhelpers',old);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.O=O;m.P=ROOT/'trial'
def prepare():
 assert not (O/'FROZEN-BEFORE.json').exists()
 files=[Path(__file__),m.P/'H0.cpp',m.P/'H1.cpp',m.HOST,m.PLUGIN/'Contents/MacOS/SausageFattener']
 for label in ['H0','H1']:
  d=O/'build'/label;d.mkdir(parents=True)
  for name in ['model.cpp','bridge.cpp','FastApproxMath.h','render.dylib']:
   shutil.copyfile(ROOT/'trial/build'/label/name,d/name);files.append(d/name)
 records=[]
 for rate in [44100,48000,96000]:
  n=rate//2+8192;t=np.arange(n)/rate;rng=np.random.default_rng(202612171818+rate)
  phase=rng.uniform(-np.pi,np.pi,(2,6));freq=[37,83,179,421,1327,3539]
  x=np.stack([sum(np.sin(2*np.pi*f*t+phase[ch,k]) for k,f in enumerate(freq))*.013 for ch in [0,1]],axis=1)
  for ch in [0,1]:
   for start in [.011+.003*ch,.071+.007*ch,.211+.009*ch,.393+.011*ch]:
    tt=t-start;mask=(tt>=0)&(tt<.07);x[mask,ch]+=.115*np.exp(-tt[mask]*39)*np.sin(2*np.pi*(67+13*ch)*tt[mask]+.43)
  x=x.astype(np.float32)
  for prefix in [256,8192]:
   inp=O/f'input-{rate}-{prefix}';inp.mkdir();quiet=x.copy();quiet[:prefix]=0
   signals={'expired_wake':quiet}
   if prefix==8192:signals['continuous']=x
   for role,y in signals.items():p=inp/(role+'.wav');wavfile.write(p,rate,y);files.append(p)
   cases=[]
   for fat,lead in [(50,1),(100,65)]:
    name=f'F{fat}_before{lead}';frame=prefix-lead
    cases.append({'name':name,'parameters':{'0':0.,'1':0.,'2':.5},'events':[{'frame':frame,'parameters':{'0':fat/100}}]})
    for role in signals:
     records.append({'index':len(records),'id':f'r{rate}/p{prefix}/{name}/{role}','rate':rate,'block':128,'role':role,'input':str(inp/(role+'.wav')),'reference':str(O/f'reference-{rate}-{prefix}'/name/(role+'.wav')),'initial':[.8,0.,0.,.5],'events':[{'frame':frame,'values':[.8,fat/100,0.,.5]}],'wake_frame':prefix,'frames':n,'fatness':fat,'event_lead_frames':lead})
   p=O/f'plan-reference-{rate}-{prefix}.json';m.dump(p,{'cases':cases});files.append(p)
 m.dump(O/'RECORDS.json',records);files.append(O/'RECORDS.json')
 m.dump(O/'PROTOCOL.json',{'candidate_source_sha256':m.sha(m.P/'H1.cpp'),'baseline_source_sha256':m.sha(m.P/'H0.cpp'),'input_seed':'202612171818+rate; fresh independent multisine/transients','design':'18 fresh complete raw stereo cases: rates44100/48000/96000, prefixes256/8192, F0->50 at1sample before onset or F0->100 at65 before onset; C0/G0;6continuous negative controls at8192 event timing. No source change or retuning.','gate':'Every condition fullraw max/RMS nonregression; all12short-wake conditions improve BOTH max/RMS by>1%; all6continuous negativecontrols H0/H1 bitwise equal; no pass losses; all finite. Failed gates retained.','prediction_lock':'All36 native predictions frozen before first blackbox licensed reference render.','primary':'No gain fitting, normalization, alignment or trimming. Reference public audio only; no sealed data. Scalar CPU limitations remain independent acceptance blockers.'});files.append(O/'PROTOCOL.json')
 m.dump(O/'FROZEN-BEFORE.json',{'before_build_native_or_reference_output':True,'files':{str(p):m.sha(p) for p in files}})
def reference():
 m.check();pin=json.loads((O/'PREDICTIONS-BEFORE-REFERENCE.json').read_text())
 for p,h in pin['files'].items():assert m.sha(p)==h
 runs=[]
 for rate in [44100,48000,96000]:
  for prefix in [256,8192]:
   cmd=[str(m.HOST),'--plugin',str(m.PLUGIN),'--input',str(O/f'input-{rate}-{prefix}'),'--output',str(O/f'reference-{rate}-{prefix}'),'--plan',str(O/f'plan-reference-{rate}-{prefix}.json'),'--sample-rate',str(rate),'--block-size','128']
   q=subprocess.run(cmd,text=True,capture_output=True);(O/f'reference-{rate}-{prefix}.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
   runs.append({'command':cmd,'files':{str(p):m.sha(p) for p in (O/f'reference-{rate}-{prefix}').rglob('*') if p.is_file()}})
 m.dump(O/'REFERENCE-PROVENANCE.json',runs)
if __name__=='__main__':{'prepare':prepare,'predict':m.predict,'reference':reference,'evaluate':m.evaluate}[sys.argv[1]]()
