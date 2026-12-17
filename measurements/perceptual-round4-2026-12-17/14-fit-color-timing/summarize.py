from pathlib import Path
import json
import numpy as np
H=Path(__file__).resolve().parent
def read(p):return json.loads((H/p).read_text())
def dump(p,v):(H/p).write_text(json.dumps(v,indent=2)+'\n')
raw=read('trial/RESULTS.json');proxy=read('trial/PERCEPTUAL.json');fits=read('FIT-EVALUATIONS.json');trainids={r['id'] for r in read('TRAIN.json')}
reg={'selected_raw_failures':[r for r in raw['rows'] if not r['nonregression']],'selected_proxy_guard_failures':proxy['proxy_guard_failures'],'selected_any_proxy_regressions':[],'all_unselected_training_losses':[]}
for r in proxy['rows']:
 b,c=[r['models'][m] for m in ['H0','H1']]
 if any(c[k]['p95']>b[k]['p95'] or c[k]['mean']>b[k]['mean'] for k in ['erb_abs_dB','envelope_abs_dB','ild_abs_dB']):reg['selected_any_proxy_regressions'].append(r)
for f in fits[1:]:
 changes=[]
 for b,c in zip(fits[0]['rows'],f['rows']):
  if any(c['features'][k]>b['features'][k] for k in ['raw_peak_FS','raw_rms_FS','loss_dB_heuristic']):changes.append({'id':c['id'],'baseline':b['features'],'candidate':c['features']})
 reg['all_unselected_training_losses'].append({'mF':f['mF'],'mG':f['mG'],'mean_loss_increase':f['loss']-fits[0]['loss'],'any_raw_or_proxy_loss_rows':changes})
dump('ALL-REGRESSIONS.json',reg)
splits={}
for name,ids in [('train',trainids),('known_validation',{r['id'] for r in read('KNOWN-VALIDATION.json')}),('all',{r['id'] for r in raw['rows']})]:
 rows=[r for r in proxy['rows'] if r['id'] in ids];active=[r for r in rows if r['models']['H0']['active']]
 splits[name]={'records':len(rows),'active':len(active),'H0_mean_loss':float(np.mean([r['models']['H0']['loss_dB_heuristic'] for r in active])),'H1_mean_loss':float(np.mean([r['models']['H1']['loss_dB_heuristic'] for r in active]))}
dump('SPLIT-SUMMARY.json',splits)
print(json.dumps(splits,indent=2))
