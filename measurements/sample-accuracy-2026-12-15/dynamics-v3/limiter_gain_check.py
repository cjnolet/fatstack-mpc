import sys,ctypes,tempfile,subprocess,json
from pathlib import Path
import numpy as np
from scipy.io import wavfile
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT/'tools'));from research_sample_gain import metrics
OUT=Path(__file__).resolve().parent;SUITE=ROOT/'measurements/sample-accuracy-2026-12-14/automation/suite';rate=96000
folder=OUT/'color-gain-key-input';folder.mkdir(exist_ok=True)
for name in ['noise','stereo_tones']:
 p=folder/f'{name}.wav'
 if not p.exists():
  raw=wavfile.read(SUITE/f'input-{rate}/{name}.wav')[1].copy();t=np.arange(len(raw))/rate;raw[:,1]=.0002*np.sin(2*np.pi*2333*t+.7);wavfile.write(p,rate,raw)
original=next(c for c in json.loads((SUITE/f'plan-reference-{rate}.json').read_text())['cases'] if c['name']=='gain');plan={'cases':[{'name':'F0','parameters':{'0':0.,'1':.5,'2':.5}},{**original,'name':'gain'}]};p=OUT/'color-gain-key-plan.json';p.write_text(json.dumps(plan,indent=2)+'\n');dest=OUT/'color-gain-key-reference'
if not dest.exists():subprocess.run([str(ROOT/'build-mac/FatstackRender_artefacts/Release/FatstackRender'),'--plugin','/Library/Audio/Plug-Ins/VST3/SausageFattener.vst3','--input',str(folder),'--output',str(dest),'--plan',str(p),'--sample-rate',str(rate)],check=True)
rows=[];X=[];Y=[]
for name in ['noise','stereo_tones']:
 base=wavfile.read(dest/f'F0/{name}.wav')[1].astype(float);target=wavfile.read(dest/f'gain/{name}.wav')[1].astype(float)
 for i,event in enumerate(original['events']):
  sl=slice(event['frame'],event['frame']+int(.2*rate));b=base[sl];y=target[sl];mask=abs(b[:,1])>.00005;x=b[mask,0]*y[mask,1]/b[mask,1];a=abs(x);C=.9885520935058594;T=.9*C;S=.1*C;z=np.where(a>T,np.sign(x)*(T+S*np.tanh((a-T)/S)),x);rows.append({'probe':name,'event':i,**metrics(z,y[mask,0])});X.append(a);Y.append(abs(y[mask,0]))
(OUT/'limiter-color-gain-validation.json').write_text(json.dumps(rows,indent=2)+'\n');print(json.dumps(rows,indent=2));np.savez_compressed(OUT/'limiter-color-gain-reconstructed.npz',x=np.concatenate(X),y=np.concatenate(Y))
