from pathlib import Path
import json
p=Path(__file__).resolve().parent
a=json.loads((p/'trial/RESULTS.json').read_text());s=json.loads((p/'trial/PERCEPTUAL.json').read_text())
rows=[]
for r,z in zip(a['rows'],s['rows']):
 b,c=[r['models'][m]['full'] for m in ['H0','H1']]
 x,y=[z['models'][m] for m in ['H0','H1']]
 rows.append({'id':r['id'],'rms_H0':b['rms_FS'],'rms_H1':c['rms_FS'],'peak_H0':b['peak_FS'],'peak_H1':c['peak_FS'],'rms_delta':c['rms_FS']-b['rms_FS'],'peak_delta':c['peak_FS']-b['peak_FS'],'loss_H0':x['loss_dB_heuristic'],'loss_H1':y['loss_dB_heuristic'],'loss_delta':y['loss_dB_heuristic']-x['loss_dB_heuristic']})
(p/'ALL-REGRESSIONS.json').write_text(json.dumps({'all_records':rows,'raw_rms_regressions':[r for r in rows if r['rms_delta']>0],'raw_peak_regressions':[r for r in rows if r['peak_delta']>0],'proxy_loss_regressions':[r for r in rows if r['loss_delta']>0],'proxy_guards':s['proxy_guard_failures']},indent=2)+'\n')
print(json.dumps({'guard_count':len(s['proxy_guard_failures']),'strong_improvements':s['strong_spectral_improvements'],'raw_rms_worst':sorted(rows,key=lambda r:r['rms_delta'],reverse=True)[:3],'raw_rms_best':sorted(rows,key=lambda r:r['rms_delta'])[:3],'loss_worse':sum(r['loss_delta']>0 for r in rows),'active':s['active_records']},indent=2))
