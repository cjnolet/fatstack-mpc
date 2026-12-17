from pathlib import Path
import json
R=Path(__file__).resolve().parent;out=[]
for p in sorted(R.glob('*/**/RESULTS.json')):
 d=json.loads(p.read_text())
 if not isinstance(d,dict) or 'rows' not in d:continue
 rows=d['rows']
 if not rows or 'models' not in rows[0] or 'full' not in rows[0]['models'].get('H0',{}):continue
 bad=[];meaningful=[];lost=[];strict=[]
 for r in rows:
  b,c=[r['models'][m]['full'] for m in ['H0','H1']]
  if c['rms_FS']>b['rms_FS'] or c['peak_FS']>b['peak_FS']:strict.append(r['id'])
  if c['rms_FS']-b['rms_FS']>1e-6 or c['peak_FS']-b['peak_FS']>1e-6:bad.append(r['id'])
  if b['pass_1e_6'] and not c['pass_1e_6']:lost.append(r['id'])
  if not r.get('silence',False) and b['rms_FS']>1e-5 and c['rms_FS']<=.99*b['rms_FS'] and c['peak_FS']<=.99*b['peak_FS']:meaningful.append(r['id'])
 out.append({'result':str(p.relative_to(R)),'records':len(rows),'strict_regressions':len(strict),'engineering_bound_failures':bad,'lost_passes':lost,'meaningful_improvements':meaningful,'engineering_numeric_portion_pass':not bad and not lost and bool(meaningful),'note':'Assigned exact negative controls and actual finite/golden checks additionally required; see native audit and worker report.'})
(R/'AUDIT-SCREENS.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
