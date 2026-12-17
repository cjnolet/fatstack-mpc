from pathlib import Path
import hashlib,json,subprocess
import numpy as np
from scipy.io import wavfile
O=Path(__file__).resolve().parent;R=O.parents[1]/'18-short-wake';F=R/'fresh';HOST=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/build-mac/FatstackRender_artefacts/Release/FatstackRender')
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
records=json.loads((F/'RECORDS.json').read_text());dump(O/'RECORDS.json',records)
parity=json.loads((R/'final-bundle/PARITY-BEFORE-TIMING.json').read_text());assert parity['all_exact'] and parity['records']==741
plans={}
for r in records:
 key=(r['rate'],str(Path(r['input']).parent));plans.setdefault(key,{})[Path(r['reference']).parent.name]={'name':Path(r['reference']).parent.name,'parameters':dict(zip(['Output','Fatness','Color','Gain'],r['initial'])),'events':[{'frame':e['frame'],'parameters':dict(zip(['Output','Fatness','Color','Gain'],e['values']))} for e in r['events']]}
planpaths={}
for (rate,inp),cases in plans.items():
 p=O/f'plan-{Path(inp).name}.json';dump(p,{'cases':list(cases.values())});planpaths[(rate,inp)]=p
plugins={m:next((O/m/'build2/FATSTACK_artefacts/Release/VST3').glob('*.vst3')) for m in ['H0','H1']}
valids={m:O/m/'build2/FatstackValidate_artefacts/Release/FatstackValidate' for m in ['H0','H1']}
files=[Path(__file__),HOST,F/'RECORDS.json',F/'RESULTS.json',R/'final-bundle/PARITY-BEFORE-TIMING.json',R/'final-bundle/candidate.cpp',O/'BUILD-FROZEN-BEFORE.json']+list(planpaths.values())+list(valids.values())
for p in plugins.values():files.extend(x for x in p.rglob('*') if x.is_file())
for r in records:files.extend([Path(r['input']),Path(r['reference']),F/'audio/H0'/f'{r["index"]:02d}.wav',F/'audio/H1'/f'{r["index"]:02d}.wav'])
assert not (O/'ACTUAL-FROZEN-BEFORE.json').exists()
dump(O/'ACTUAL-FROZEN-BEFORE.json',{'before_any_actual_plugin_render':True,'scope':'Existing fresh18 panel actual plugin reproduction; not new independent reference. Every raw RMS/peak nonregression, all12 short-wake both >=1% improvement; continuous6 wordexact; no fitting, alignment, trimming or rate changes. Standalone/native differences separately measured. Optimized741 scalar wordexact source gate passed before build. No promotion even if passing until CPU limitations resolved.','files':{str(p):sha(p) for p in files}})
validation=[]
for m in ['H0','H1']:
 cmd=[str(valids[m]),str(plugins[m])];q=subprocess.run(cmd,text=True,capture_output=True);(O/f'validator-{m}.log').write_text(q.stdout+q.stderr);validation.append({'model':m,'command':cmd,'returncode':q.returncode});assert q.returncode==0,q.stdout+q.stderr
 for (rate,inp),plan in planpaths.items():
  cmd=[str(HOST),'--plugin',str(plugins[m]),'--input',inp,'--output',str(O/'audio'/m/Path(inp).name),'--plan',str(plan),'--sample-rate',str(rate),'--block-size','128'];q=subprocess.run(cmd,text=True,capture_output=True);(O/f'render-{m}-{Path(inp).name}.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stdout+q.stderr
rows=[]
for r in records:
 rate,ref=wavfile.read(r['reference']);a={};row={'index':r['index'],'record':r,'models':{}}
 for m in ['H0','H1']:
  p=O/'audio'/m/Path(r['input']).parent.name/Path(r['reference']).parent.name/Path(r['input']).name;sr,y=wavfile.read(p);assert sr==rate and y.shape==ref.shape and np.isfinite(y).all();a[m]=y;e=y.astype(float)-ref.astype(float);native=wavfile.read(F/'audio'/m/f'{r["index"]:02d}.wav')[1];de=y.astype(float)-native.astype(float)
  row['models'][m]={'path':str(p),'peak_FS':float(np.max(abs(e))),'rms_FS':float(np.sqrt(np.mean(e*e))),'pass_1e_6':bool(np.max(abs(e))<=1e-6),'native_words_exact':y.tobytes()==native.tobytes(),'native_max_difference_FS':float(np.max(abs(de))),'native_rms_difference_FS':float(np.sqrt(np.mean(de*de))),'raw_sha256':hashlib.sha256(y.tobytes()).hexdigest()}
 b,c=[row['models'][m] for m in ['H0','H1']];row['nonregression']=c['peak_FS']<=b['peak_FS'] and c['rms_FS']<=b['rms_FS'] and (not b['pass_1e_6'] or c['pass_1e_6']);row['target_improvement']=r['role']!='expired_wake' or(c['peak_FS']<=.99*b['peak_FS'] and c['rms_FS']<=.99*b['rms_FS']);row['negativecontrol_exact']=r['role']!='continuous' or a['H0'].tobytes()==a['H1'].tobytes();rows.append(row)
for p,h in json.loads((O/'ACTUAL-FROZEN-BEFORE.json').read_text())['files'].items():assert sha(p)==h,p
result={'all_actual_gates_pass':all(r['nonregression'] and r['target_improvement'] and r['negativecontrol_exact'] for r in rows),'compatibility_validators':validation,'records':len(rows),'all_native_actual_words_exact':all(r['models'][m]['native_words_exact'] for r in rows for m in ['H0','H1']),'rows':rows};dump(O/'ACTUAL-RESULTS.json',result)
print(json.dumps({k:v for k,v in result.items() if k!='rows'}))
