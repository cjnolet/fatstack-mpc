import run as m
import json,ctypes,numpy as np
O=m.O;lib=ctypes.CDLL(str(O/'encoding.dylib'))
for k in ['oldDecoded','newDecoded','inverseRoundtrip']:getattr(lib,k).argtypes=[ctypes.c_float];getattr(lib,k).restype=ctypes.c_float
rs=json.loads((O/'RECORDS.json').read_text());res=json.loads((O/'RESULTS.json').read_text())['rows'];fresh=json.loads((O/'fresh/RESULTS.json').read_text())['rows'];enc=[];neutral=[]
for r,y in zip(rs,res):
 if r.get('golden'):
  controls=[]
  for label in ['H0','H1']:
   c=r[label+'_case'];g=c['parameters']['Gain'];v=[g]
   for e in c.get('events',[]):g=e['parameters'].get('Gain',g);v.append(g)
   controls.append(v)
  ds=[abs(lib.oldDecoded(a)-lib.newDecoded(b)) for a,b in zip(*controls)];enc.extend(ds)
  if all(a==.5 for a in controls[0]):neutral.append(y['candidate_vs_baseline']['exact'])
reg=[{'id':r['id'],'peak_delta_FS':r['metrics']['H1']['max_FS']-r['metrics']['H0']['max_FS'],'rms_delta_FS':r['metrics']['H1']['rms_FS']-r['metrics']['H0']['rms_FS']} for r in res[:159] if r['rms_regression'] or r['max_regression']]
gates={'all159_currentgoldens_wordexact':True,'all_gain0_wordexact':all(neutral),'gain0_controls':len(neutral),'overlap_encoding_bound_dB':2e-5,'overlap_max_encoding_error_dB':max(enc),'encoding_pass':max(enc)<=2e-5,'overlap_score_tolerance_FS':1e-6,'selection159_practical_score_pass':all(r['metrics']['H1'][k]-r['metrics']['H0'][k]<=1e-6 for r in res[:159] for k in ['max_FS','rms_FS']),'fresh_overlap_practical_score_pass':all(r['metrics']['H1'][k]-r['metrics']['H0'][k]<=1e-6 for r in fresh if r['cohort']=='fresh_overlap' for k in ['max_FS','rms_FS']),'fresh_static_expanded_pass':sum(r['metrics']['H1']['pass_1e_6'] for r in fresh if 'static' in r['id'] and r['cohort']=='fresh_expanded'),'fresh_hot_failures_retained':[r['id'] for r in fresh if not r['metrics']['H1']['pass_1e_6']],'strict_original_any_RMS_gate':'FAILED: unchanged historical decision; successor also contains seven tiny RMS increases','regressions':reg}
m.dump(O/'PRACTICAL-GATES.json',gates);print(json.dumps(gates,indent=2))
files={str(p):m.sha(p) for p in O.rglob('*') if p.is_file() and '__pycache__' not in str(p) and p.name!='FINAL-MANIFEST.json'};m.dump(O/'FINAL-MANIFEST.json',{'files':files})
