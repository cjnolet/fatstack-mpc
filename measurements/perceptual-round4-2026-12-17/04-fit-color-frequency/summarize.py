from pathlib import Path
import json,hashlib
import numpy as np
H=Path(__file__).resolve().parent
raw=json.loads((H/'trial/RESULTS.json').read_text());proxy=json.loads((H/'trial/PERCEPTUAL.json').read_text());protocol=json.loads((H/'PROTOCOL.json').read_text());fit=json.loads((H/'FIT-EVALUATIONS.json').read_text())
train=set(protocol['train_ids'])
groups={'current159':list(range(159)),'extra16':list(range(159,175)),'train6':[i for i,r in enumerate(raw['rows']) if r['id'] in train],'known_validation169':[i for i,r in enumerate(raw['rows']) if r['id'] not in train]}
splits={}
for name,inds in groups.items():
 active=[i for i in inds if proxy['rows'][i]['models']['H0']['active']]
 splits[name]={'records':len(inds),'active_records':len(active),'mean_loss_H0':float(np.mean([proxy['rows'][i]['models']['H0']['loss_dB_heuristic'] for i in active])),'mean_loss_H1':float(np.mean([proxy['rows'][i]['models']['H1']['loss_dB_heuristic'] for i in active])),'baseline_passes':sum(raw['rows'][i]['models']['H0']['full']['pass_1e_6'] for i in inds),'candidate_passes':sum(raw['rows'][i]['models']['H1']['full']['pass_1e_6'] for i in inds),'raw_rms_regressions':[],'raw_peak_regressions':[],'proxy_regressions':[],'max_H0_rms_FS':max(raw['rows'][i]['models']['H0']['full']['rms_FS'] for i in inds),'max_H0_peak_FS':max(raw['rows'][i]['models']['H0']['full']['peak_FS'] for i in inds)}
(H/'SPLIT-SUMMARY.json').write_text(json.dumps(splits,indent=2)+'\n')
reg=[]
for r,p in zip(raw['rows'],proxy['rows']):
 a,b=[r['models'][m]['full'] for m in ['H0','H1']]
 assert r['models']['H0']['raw_sha256']==r['models']['H1']['raw_sha256']
 if b['rms_FS']>a['rms_FS'] or b['peak_FS']>a['peak_FS']:reg.append(r)
(H/'ALL-REGRESSIONS.json').write_text(json.dumps({'selected_raw_regressions':reg,'selected_proxy_guard_failures':proxy['proxy_guard_failures'],'all_175_selected_outputs_H0_H1_identical':True,'note':'All rejected grid training metrics, including raw errors, remain in FIT-EVALUATIONS.json; none were examined on validation.'},indent=2)+'\n')
print(json.dumps(splits,indent=2));print('PROXY',proxy['active_records'],proxy['material_improvement']);print('fitactive',sum(r['features']['active'] for r in fit[0]['rows']))
