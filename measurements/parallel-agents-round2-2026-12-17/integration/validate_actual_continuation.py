from pathlib import Path
import hashlib,json,subprocess,time
import numpy as np
from scipy.io import wavfile
O=Path(__file__).resolve().parent
F=O.parent/'sample-rates/minimal-wake-fresh'
HOST=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/build-mac/FatstackRender_artefacts/Release/FatstackRender')
VALID=O/'FatstackValidate-adapted'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,d):p.write_text(json.dumps(d,indent=2)+'\n')
records=json.loads((F/'RECORDS.json').read_text())
assert not (O/'ACTUAL-CONTINUATION-FREEZE.json').exists()
plans={}
for rate in sorted({r['rate'] for r in records}):
 cases=[]
 for r in records:
  if r['rate']!=rate or r['role']!='continuous':continue
  cases.append({'name':r['id'].split('/')[1],'parameters':dict(zip(['Output','Fatness','Color','Gain'],r['initial'])),'events':[{'frame':e['frame'],'parameters':dict(zip(['Output','Fatness','Color','Gain'],e['values']))} for e in r['events']]})
 plan=O/f'actual-plan-{rate}.json';dump(plan,{'cases':cases});plans[rate]=plan
files=[O/'VALIDATOR-ADAPTATION.json',O/'Validate-adapted.cpp',Path(__file__),HOST,VALID,O/'H0.cpp',O/'H1.cpp',F/'RECORDS.json',F/'RESULTS.json']+list(plans.values())
for model in ['H0','H1']:files.extend(p for p in (O/'artifacts'/model).rglob('*') if p.is_file())
for r in records:files += [Path(r['input']),Path(r['reference'])]
dump(O/'ACTUAL-CONTINUATION-FREEZE.json',{'before_any_actual_plugin_render':True,'scope':'Both freshly built native ARM actual VST3s evaluated on the frozen12 fresh reference conditions. Fullraw peak/RMS nonregression on every record; continuous H0/H1 words exact; all6 expired targets>=1%peak/RMSimprovement; plugin compatibility validator passes. Native model agreement is measured separately, with no alignment or fitted gain.','files':{str(p):sha(p) for p in files}})
validation=[]
for model in ['H0','H1']:
 plugin=next((O/'artifacts'/model).glob('*.vst3'))
 command=[str(VALID),str(plugin)]
 run=subprocess.run(command,capture_output=True,text=True);(O/f'validate-continuation-{model}.log').write_text(run.stdout+run.stderr)
 validation.append({'model':model,'command':command,'returncode':run.returncode})
 assert run.returncode==0,run.stdout+run.stderr
 for rate,plan in plans.items():
  cmd=[str(HOST),'--plugin',str(plugin),'--input',str(F/f'input-{rate}'),'--output',str(O/'actual-continuation'/model/str(rate)),'--plan',str(plan),'--sample-rate',str(rate),'--block-size','128']
  run=subprocess.run(cmd,capture_output=True,text=True);(O/f'render-continuation-{model}-{rate}.log').write_text(run.stdout+run.stderr)
  assert run.returncode==0,run.stdout+run.stderr
rows=[]
for r in records:
 rate,ref=wavfile.read(r['reference']);arrays={};row={'record':r,'models':{}}
 for model in ['H0','H1']:
  path=O/'actual-continuation'/model/str(rate)/r['id'].split('/')[1]/Path(r['input']).name
  sr,y=wavfile.read(path);assert sr==rate and y.shape==ref.shape and np.isfinite(y).all();arrays[model]=y
  e=y.astype(float)-ref.astype(float);_,native=wavfile.read(F/'audio'/model/f'{r["index"]:02d}.wav')
  delta=y.astype(float)-native.astype(float)
  row['models'][model]={'path':str(path),'peak_FS':float(np.max(abs(e))),'rms_FS':float(np.sqrt(np.mean(e*e))),'native_words_exact':y.tobytes()==native.tobytes(),'native_max_difference_FS':float(np.max(abs(delta))),'raw_sha256':hashlib.sha256(y.tobytes()).hexdigest()}
 b,c=row['models']['H0'],row['models']['H1']
 row['nonregression']=c['peak_FS']<=b['peak_FS'] and c['rms_FS']<=b['rms_FS']
 row['target_improvement']=r['role']!='expired_wake' or (c['peak_FS']<=.99*b['peak_FS'] and c['rms_FS']<=.99*b['rms_FS'])
 row['negativecontrol_exact']=r['role']!='continuous' or arrays['H0'].tobytes()==arrays['H1'].tobytes()
 rows.append(row)
for p,h in json.loads((O/'ACTUAL-CONTINUATION-FREEZE.json').read_text())['files'].items():assert sha(Path(p))==h,p
passed=all(r['nonregression'] and r['target_improvement'] and r['negativecontrol_exact'] for r in rows)
dump(O/'ACTUAL-CONTINUATION-RESULTS.json',{'all_actual_gates_pass':passed,'compatibility_validators':validation,'records':len(rows),'all_native_actual_words_exact':all(r['models'][m]['native_words_exact'] for r in rows for m in ['H0','H1']),'rows':rows})
print(json.dumps({'all_actual_gates_pass':passed,'records':len(rows),'native_exact_outputs':sum(r['models'][m]['native_words_exact'] for r in rows for m in ['H0','H1'])}));assert passed
