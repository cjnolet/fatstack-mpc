from pathlib import Path
import sys,json,gzip,subprocess
import numpy as np
from scipy.io import wavfile
H=Path(__file__).resolve().parent
S=H.parent.parent/'shared';sys.path.insert(0,str(S));import runner_store as R
HOST=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/build-mac/FatstackRender_artefacts/Release/FatstackRender')
PLUGIN=Path('/Library/Audio/Plug-Ins/VST3/SausageFattener.vst3')
seed=20261217101077
rates=[88200,176400,192000,96000]
def dump(p,x):R.dump(p,x)
def check(name):
 for p,h in json.loads((H/name).read_text())['files'].items():assert R.sha(p)==h,p
def prepare():
 assert not (H/'FROZEN-BEFORE.json').exists()
 records=[];rng=np.random.default_rng(seed)
 for rate in rates:
  d=H/'input'/str(rate);d.mkdir(parents=True)
  n=int(1.13*rate)+137;t=np.arange(n)/rate
  freqs=[37,113,397,1493,7213,16381];ph=rng.uniform(-np.pi,np.pi,(2,len(freqs)))
  x=np.stack([sum(np.sin(2*np.pi*f*t+ph[c,j]) for j,f in enumerate(freqs))*.021 for c in range(2)],axis=1)
  x+=rng.normal(0,.0037,x.shape)
  for c in range(2):
   for j,start in enumerate([.041+c*.002,.189+c*.011,.463+c*.007,.807+c*.013]):
    tt=t-start;m=(tt>=0)&(tt<.097);x[m,c]+=(.38+.07*j)*np.exp(-tt[m]*(23+4*j))*np.sin(2*np.pi*(59+j*31+c*7)*tt[m]+.31)
  x*=np.where(t<.31,.62,np.where(t<.69,1.7,.19))[:,None]
  x[t<.037]=0;x[(t>.72)&(t<.759)]=0
  wavfile.write(d/'probe.wav',rate,x.astype(np.float32))
  cases=[]
  for f,c in [(0.,0.),(.5,0.),(0.,.25),(.5,.25)]:cases.append({'name':f'F{f:g}_C{c:g}','parameters':{'0':f,'1':c,'2':.5}})
  cases.append({'name':'FG_event_C0','parameters':{'0':.13,'1':0.,'2':.5},'events':[{'frame':int(rate*.247)+3,'parameters':{'0':.71,'2':.625}},{'frame':int(rate*.683)+7,'parameters':{'0':.29,'2':.375}}]})
  dump(H/f'PLAN-{rate}.json',{'cases':cases})
  for case in cases:
   p={'Output':.8,'Fatness':case['parameters']['0'],'Color':case['parameters']['1'],'Gain':case['parameters']['2']};events=[]
   for e in case.get('events',[]):events.append({'frame':e['frame'],'parameters':{ {'0':'Fatness','1':'Color','2':'Gain'}[k]:v for k,v in e['parameters'].items()}})
   records.append({'id':f"fresh/{rate}/{case['name']}",'cohort':'fresh_anchor' if rate==96000 else 'fresh_offanchor','rate':rate,'block':128,'input':str(d/'probe.wav'),'reference':str(d/'probe.wav'),'actual_reference':str(H/'reference'/str(rate)/case['name']/'probe.wav'),'case':{'name':case['name'],'parameters':p,'events':events}})
 dump(H/'RECORDS.json',records)
 protocol={'hypothesis':'Fixed parent candidate.cpp public fastapprox off-anchor controlDecay, no source change or fitting after selection.','candidate_sha256':R.sha(H.parent/'candidate.cpp'),'seed':seed,'rates':rates,'cases_per_rate':5,'waveform':'New seeded independent stereo37ms initial silence, multisine+noise, asymmetric decaying transients, amplitude regions and39ms middle silence;1.13s+137frames. No09fresh reuse.','freeze':'Script/input/source/protocol before native; all20 H0/H1 compressed predictions frozen before licensed captures. runner_store initial reference field intentionally points at input only to generate predictions; those placeholder metrics are not reference accuracy evidence. Actual licensed captures scored separately.','strict_gate':'All finite; frozen candidate/source and predictions unchanged; exact96k anchor controls; every record RMS and peak nonregression and no lost1e-6FS pass; at least one improvement.','engineering_screen':'All finite and exact96k anchor controls; no lost1e-6FS pass; every record RMS and peak increase<=1e-6FS; at least one nonsilent record with H0 RMS>1e-5FS improves both RMS and peak>=1%.','primary':'Complete raw stereo including silence/startup/events/tails; no alignment, normalization, trimming, output gain fit or candidate tuning. Independent prospective fixed-source validation; small public-parameter matrix only, no wrapper/MPC/CPU conclusion.'}
 dump(H/'PROTOCOL.json',protocol)
 files=[p for p in H.rglob('*') if p.is_file()]+[H.parent/'candidate.cpp',S/'baseline.cpp',S/'runner_store.py',S/'bridge.cpp',S/'FastApproxMath.h',HOST]
 dump(H/'FROZEN-BEFORE.json',{'before_any_native_or_reference':True,'files':{str(p):R.sha(p) for p in files}})
def predict():
 check('FROZEN-BEFORE.json')
 R.trial(H/'predictions', (H.parent/'candidate.cpp').read_text(),json.loads((H/'PROTOCOL.json').read_text()),json.loads((H/'RECORDS.json').read_text()))
 files=[p for p in (H/'predictions').rglob('*') if p.is_file()]
 dump(H/'PREDICTIONS-BEFORE-REFERENCE.json',{'before_any_reference':True,'all20_H0_and_H1_finite':True,'files':{str(p):R.sha(p) for p in files}})
def reference():
 check('FROZEN-BEFORE.json');check('PREDICTIONS-BEFORE-REFERENCE.json');runs=[]
 for rate in rates:
  dest=H/'reference'/str(rate)
  cmd=[str(HOST),'--plugin',str(PLUGIN),'--input',str(H/'input'/str(rate)),'--output',str(dest),'--plan',str(H/f'PLAN-{rate}.json'),'--sample-rate',str(rate),'--block-size','128']
  q=subprocess.run(cmd,capture_output=True,text=True);(H/f'reference-{rate}.log').write_text(q.stdout+q.stderr)
  runs.append({'command':cmd,'returncode':q.returncode,'files':{str(p):R.sha(p) for p in dest.rglob('*') if p.is_file()}});dump(H/'REFERENCE-PROVENANCE.json',runs)
  assert q.returncode==0,q.stderr
  print('captured',rate,flush=True)
def evaluate():
 check('FROZEN-BEFORE.json');check('PREDICTIONS-BEFORE-REFERENCE.json');rows=[]
 for i,r in enumerate(json.loads((H/'RECORDS.json').read_text())):
  sr,ref=wavfile.read(r['actual_reference']);assert sr==r['rate'] and np.isfinite(ref).all()
  manifest=json.loads((Path(r['actual_reference']).parent/'manifest.json').read_text());assert manifest['warmup_cycles']==0 and manifest['latency_compensation'] is False
  models={};arrays={}
  for label in ['H0','H1']:
   with gzip.open(H/'predictions/audio'/label/f'{i:03d}.npy.gz','rb') as f:y=np.load(f)
   assert y.shape==ref.shape and np.isfinite(y).all();arrays[label]=y;models[label]=R.metric(y,ref)
  b,c=models['H0'],models['H1'];row={'index':i,'id':r['id'],'rate':sr,'models':models,'H0_H1_exact':arrays['H0'].tobytes()==arrays['H1'].tobytes(),'rms_increase_FS':c['rms_FS']-b['rms_FS'],'peak_increase_FS':c['peak_FS']-b['peak_FS']};row['nonregression']=row['rms_increase_FS']<=0 and row['peak_increase_FS']<=0 and (not b['pass_1e_6'] or c['pass_1e_6']);row['meaningful']=b['rms_FS']>1e-5 and c['rms_FS']<=.99*b['rms_FS'] and c['peak_FS']<=.99*b['peak_FS'];rows.append(row)
 s={'records':len(rows),'all_finite':True,'anchor_exact':all(r['H0_H1_exact'] for r in rows if r['rate']==96000),'rms_improved':sum(r['rms_increase_FS']<0 for r in rows),'rms_regressed':sum(r['rms_increase_FS']>0 for r in rows),'peak_improved':sum(r['peak_increase_FS']<0 for r in rows),'peak_regressed':sum(r['peak_increase_FS']>0 for r in rows),'H0_passes':sum(r['models']['H0']['pass_1e_6'] for r in rows),'H1_passes':sum(r['models']['H1']['pass_1e_6'] for r in rows),'lost_passes':sum(r['models']['H0']['pass_1e_6'] and not r['models']['H1']['pass_1e_6'] for r in rows),'max_rms_increase_FS':max(r['rms_increase_FS'] for r in rows),'max_peak_increase_FS':max(r['peak_increase_FS'] for r in rows),'meaningful_records':sum(r['meaningful'] for r in rows)}
 s['strict_pass']=s['anchor_exact'] and not s['lost_passes'] and all(r['nonregression'] for r in rows) and s['rms_improved']>0
 s['engineering_pass']=s['anchor_exact'] and not s['lost_passes'] and s['max_rms_increase_FS']<=1e-6 and s['max_peak_increase_FS']<=1e-6 and s['meaningful_records']>0
 dump(H/'RESULTS.json',{'summary':s,'rows':rows});dump(H/'ALL-REGRESSIONS.json',[r for r in rows if not r['nonregression']]);dump(H/'SCREENS.json',s);print(json.dumps(s,indent=2),flush=True)
if __name__=='__main__':globals()[sys.argv[1]]()
