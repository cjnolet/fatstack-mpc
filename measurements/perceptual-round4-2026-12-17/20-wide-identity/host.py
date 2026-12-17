from pathlib import Path
import subprocess,json,hashlib
import numpy as np
from scipy.io import wavfile
O=Path(__file__).resolve().parent;W=O.parents[1];H=W/'FATSTACK-build/fatstack-mpc/build-mac/FatstackRender_artefacts/Release/FatstackRender';P=O/'wrapper-build/FATSTACK_artefacts/Release/VST3/Fatstack Wide Experimental.vst3'
rows=json.loads((O/'RECORDS.json').read_text());chosen=[(i,r) for i,r in enumerate(rows) if r['id'].startswith('known-prior-fresh/48000/')];cases=[]
for i,r in chosen:
 c=r['H1_case'];cases.append({'name':str(i),'parameters':c['parameters'],'events':c.get('events',[])})
plan=O/'HOST-PLAN.json';plan.write_text(json.dumps({'cases':cases},indent=2));(O/'HOST-FREEZE.json').write_text(json.dumps({'before_host_output':True,'files':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [Path(__file__),plan,P/'Contents/MacOS/Fatstack Wide Experimental',H]}},indent=2))
logs=[]
def run(args,name):
 q=subprocess.run([str(H)]+[str(x) for x in args],capture_output=True,text=True);(O/(name+'.log')).write_text(q.stdout+q.stderr);logs.append({'command':[str(H)]+[str(x) for x in args],'returncode':q.returncode});(O/'HOST-COMMANDS.json').write_text(json.dumps(logs,indent=2));assert q.returncode==0;return q.stdout
s=run(['--plugin',P,'--list'],'host-list');(O/'HOST-PARAMETERS.json').write_text(s)
run(['--plugin',P,'--input',Path(chosen[0][1]['input']).parent,'--output',O/'host-audio','--plan',plan,'--sample-rate','48000','--block-size','128'],'host-render')
results=[]
for i,r in chosen:
 sr,y=wavfile.read(O/'host-audio'/str(i)/Path(r['input']).name);_,ref=wavfile.read(r['reference']);d=y.astype(float)-ref
 results.append({'id':r['id'],'peak_FS':float(np.max(abs(d))),'rms_FS':float(np.sqrt(np.mean(d*d))),'finite':bool(np.isfinite(y).all())})
(O/'HOST-RESULTS.json').write_text(json.dumps(results,indent=2))
