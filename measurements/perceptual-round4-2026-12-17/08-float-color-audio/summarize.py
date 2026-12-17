from pathlib import Path
import json,csv
P=Path(__file__).resolve().parent
raw=json.loads((P/'trial/RESULTS.json').read_text());proxy=json.loads((P/'trial/PERCEPTUAL.json').read_text());records=json.loads((P/'trial/RECORDS.json').read_text())
rows=[]
for a,b,c in zip(raw['rows'],proxy['rows'],records):
 x,y=[a['models'][m]['full'] for m in ['H0','H1']];p,q=[b['models'][m] for m in ['H0','H1']]
 row={'index':a['index'],'id':a['id'],'rate':a['rate'],'parameters':json.dumps(c['case']['parameters']),'rms_H0':x['rms_FS'],'rms_H1':y['rms_FS'],'peak_H0':x['peak_FS'],'peak_H1':y['peak_FS'],'rms_regressed':y['rms_FS']>x['rms_FS'],'peak_regressed':y['peak_FS']>x['peak_FS'],'lost_pass':x['pass_1e_6'] and not y['pass_1e_6'],'loss_H0':p['loss_dB_heuristic'],'loss_H1':q['loss_dB_heuristic']}
 for key in ['erb_abs_dB','envelope_abs_dB','ild_abs_dB']:
  for stat in ['mean','p95']:
   row[key+'_'+stat+'_delta']=q[key][stat]-p[key][stat]
 rows.append(row)
for name,rr in [('ALL-RECORDS.csv',rows),('ALL-REGRESSIONS.csv',[r for r in rows if r['rms_regressed'] or r['peak_regressed'] or r['loss_H1']>r['loss_H0'] or any(r[k]>0 for k in r if k.endswith('_delta'))])]:
 with (P/name).open('w') as f:
  w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rr)
low=[r for r in rows if r['rate']==96000 and json.loads(r['parameters'])['Color']<=.25]
print('LOW96',len(low))
for r in low:print(r['id'],r['parameters'],r['rms_H0'],r['rms_H1'],r['loss_H0'],r['loss_H1'])
print('raw worst',sorted(rows,key=lambda r:r['rms_H1']-r['rms_H0'],reverse=True)[:3])
print('proxy improved/regressed',sum(r['loss_H1']<r['loss_H0'] for r in rows),sum(r['loss_H1']>r['loss_H0'] for r in rows))
print('max proxy p95 increase',max(max(r[k] for k in r if k.endswith('p95_delta')) for r in rows))
