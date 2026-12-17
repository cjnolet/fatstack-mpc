from pathlib import Path
import json,csv,gzip,hashlib
import numpy as np
D=Path(__file__).resolve().parent;T=D/'trial'
def dump(name,x): (D/name).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
r=json.loads((T/'RESULTS.json').read_text());records=json.loads((T/'RECORDS.json').read_text());rows=r['rows'];strict=[];engineering=[];meaningful=[];controls=[];index=[];flat=[]
for z,rec in zip(rows,records):
 b=z['models']['H0']['full'];c=z['models']['H1']['full'];dr=c['rms_FS']-b['rms_FS'];dp=c['peak_FS']-b['peak_FS'];lost=b['pass_1e_6'] and not c['pass_1e_6'];entry={'index':z['index'],'id':z['id'],'rms_delta_FS':dr,'peak_delta_FS':dp,'H0':b,'H1':c}
 flat.append({'index':z['index'],'id':z['id'],'rms_delta_FS':dr,'peak_delta_FS':dp,'H0_rms_FS':b['rms_FS'],'H1_rms_FS':c['rms_FS'],'H0_peak_FS':b['peak_FS'],'H1_peak_FS':c['peak_FS']})
 if not z['nonregression']:strict.append(entry)
 if dr>1e-6 or dp>1e-6 or lost:engineering.append(entry)
 if not z['silence'] and b['rms_FS']>1e-5 and c['rms_FS']<=.99*b['rms_FS'] and c['peak_FS']<=.99*b['peak_FS']:meaningful.append(entry)
 case=rec['case'];neutral=case['parameters']['Color']==0 and all(e['parameters'].get('Color',0)==0 for e in case.get('events',[]))
 if neutral:controls.append({'index':z['index'],'id':z['id'],'exact':z['models']['H0']['raw_sha256']==z['models']['H1']['raw_sha256']})
 for label in ['H0','H1']:
  path=T/'audio'/label/f'{z["index"]:03d}.npy.gz'
  with gzip.open(path,'rb') as f:y=np.load(f,allow_pickle=False)
  digest=hashlib.sha256(y.tobytes()).hexdigest();assert digest==z['models'][label]['raw_sha256'];assert np.isfinite(y).all()
  index.append({'index':z['index'],'id':z['id'],'model':label,'path':str(path),'shape':list(y.shape),'dtype':str(y.dtype),'raw_sha256':digest})
negative=all(c['exact'] for c in controls)
analysis={'records':len(rows),'strict_pass':not strict and any(x['rms_delta_FS']<0 for x in flat),'engineering_pass':not engineering and bool(meaningful) and negative,'strict_failures':len(strict),'engineering_error_bound_failures':len(engineering),'meaningful_improvements':len(meaningful),'negative_controls_count':len(controls),'negative_controls_exact':negative,'lost_passes':sum(z['models']['H0']['full']['pass_1e_6'] and not z['models']['H1']['full']['pass_1e_6'] for z in rows),'worst_rms_delta':max(flat,key=lambda z:z['rms_delta_FS']),'worst_peak_delta':max(flat,key=lambda z:z['peak_delta_FS']),'audio_verified':len(index)}
dump('ANALYSIS.json',analysis);dump('STRICT-FAILURES.json',strict);dump('ENGINEERING-FAILURES.json',engineering);dump('MEANINGFUL-IMPROVEMENTS.json',meaningful);dump('NEGATIVE-CONTROLS.json',controls);dump('ARRAY-INDEX.json',index)
with (D/'ALL-RECORDS.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=list(flat[0]));w.writeheader();w.writerows(flat)
checks=[]
for path in [D/'PRE-OUTPUT-FREEZE.json',T/'FROZEN-BEFORE.json']:
 for p,h in json.loads(path.read_text())['files'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h;checks.append(p)
dump('AUDIT.json',{'frozen_files_checked':len(checks),'all_hashes_match':True,'compressed_arrays_verified':len(index)})
print(json.dumps(analysis,indent=2))
