from pathlib import Path
import sys,json,csv,hashlib
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'shared'))
from runner_store import dump,sha
from perceptual import load_array
import numpy as np
trial=HERE/'trial'
raw=json.loads((trial/'RESULTS.json').read_text())
proxy=json.loads((trial/'PERCEPTUAL.json').read_text())
records=json.loads((trial/'RECORDS.json').read_text())
metrics=[];index=[]
for r,p,data in zip(raw['rows'],proxy['rows'],records):
 row={'index':r['index'],'id':r['id'],'rate':r['rate'],'Color':data['case']['parameters']['Color'],'nonregression':r['nonregression']}
 for label in ['H0','H1']:
  for k,v in r['models'][label]['full'].items():row[label+'_'+k]=v
  for k in ['erb_abs_dB','envelope_abs_dB','ild_abs_dB']:
   for stat in ['mean','p95','max']:row[label+'_'+k+'_'+stat]=p['models'][label][k][stat]
  row[label+'_proxy_loss']=p['models'][label]['loss_dB_heuristic']
  path=trial/'audio'/label/f"{r['index']:03d}.npy.gz"
  a=load_array(path)
  index.append({'index':r['index'],'id':r['id'],'model':label,'path':str(path),'shape':list(a.shape),'dtype':str(a.dtype),'compressed_sha256':sha(path),'raw_sha256':r['models'][label]['raw_sha256']})
 row['rms_delta']=row['H1_rms_FS']-row['H0_rms_FS']
 row['peak_delta']=row['H1_peak_FS']-row['H0_peak_FS']
 row['proxy_delta']=row['H1_proxy_loss']-row['H0_proxy_loss']
 metrics.append(row)
with (HERE/'ALL-METRICS.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=list(metrics[0]));w.writeheader();w.writerows(metrics)
dump(HERE/'OUTPUT-INDEX.json',index)
dump(HERE/'REGRESSIONS.json',{'raw':[r for r in metrics if not r['nonregression']],'proxy_loss':[r for r in metrics if r['proxy_delta']>0],'proxy_guard_ids':proxy['proxy_guard_failures']})
low=[r for r in metrics if r['rate']==96000 and 0<r['Color']<=.15]
summary={'raw_summary':json.loads((trial/'SUMMARY.json').read_text()),'goldens_exact':raw['baseline_goldens_exact'],'all_finite':raw['all_finite'],'raw_joint_failures':sum(not r['nonregression'] for r in metrics),'proxy':{k:v for k,v in proxy.items() if k!='rows'},'proxy_loss_improved':sum(r['proxy_delta']<0 for r in metrics),'proxy_loss_worse':sum(r['proxy_delta']>0 for r in metrics),'worst_raw_rms_regression':max(metrics,key=lambda r:r['rms_delta']),'best_raw_rms_improvement':min(metrics,key=lambda r:r['rms_delta']),'worst_proxy_regression':max(metrics,key=lambda r:r['proxy_delta']),'best_proxy_improvement':min(metrics,key=lambda r:r['proxy_delta']),'low_Color_96k':low}
dump(HERE/'SUMMARY.json',summary)
frozen=json.loads((HERE/'PRE-OUTPUT-FREEZE.json').read_text())
assert all(sha(p)==h for p,h in frozen['files'].items())
dump(HERE/'FINAL-AUDIT.json',{'pre_output_hashes_unchanged':True,'arrays':len(index),'complete_records':len(metrics),'files':{str(p):sha(p) for p in HERE.rglob('*') if p.is_file() and p.name!='FINAL-AUDIT.json' and 'build' not in p.parts and 'audio' not in p.parts}})
print(json.dumps({k:v for k,v in summary.items() if k not in ['low_Color_96k']},indent=2))
