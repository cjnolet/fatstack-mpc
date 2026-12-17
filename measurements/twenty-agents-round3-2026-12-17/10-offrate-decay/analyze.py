from pathlib import Path
import json,hashlib
H=Path(__file__).resolve().parent
r=json.loads((H/'trial/RESULTS.json').read_text());rows=r['rows']
def b(x):return x['models']['H0']['full']
def c(x):return x['models']['H1']['full']
for x in rows:
 x['rms_increase_FS']=c(x)['rms_FS']-b(x)['rms_FS'];x['peak_increase_FS']=c(x)['peak_FS']-b(x)['peak_FS']
anchor=[x for x in rows if min(abs(x['rate']-v) for v in [44100,48000,96000])<.5]
changed=[x for x in rows if x['models']['H0']['raw_sha256']!=x['models']['H1']['raw_sha256']]
fail=[x for x in rows if not x['nonregression']]
meaningful=[x for x in rows if not x['silence'] and b(x)['rms_FS']>1e-5 and c(x)['rms_FS']<=.99*b(x)['rms_FS'] and c(x)['peak_FS']<=.99*b(x)['peak_FS']]
s={'records':len(rows),'baseline_goldens_exact':r['baseline_goldens_exact'],'finite':r['all_finite'],'strict_pass':not fail and bool(changed),'strict_failures':len(fail),'anchor_records':len(anchor),'anchor_bitexact':all(x['models']['H0']['raw_sha256']==x['models']['H1']['raw_sha256'] for x in anchor),'changed_records':len(changed),'meaningful_records':len(meaningful),'max_rms_increase_FS':max(x['rms_increase_FS'] for x in rows),'max_peak_increase_FS':max(x['peak_increase_FS'] for x in rows),'lost_passes':sum(b(x)['pass_1e_6'] and not c(x)['pass_1e_6'] for x in rows)}
s['engineering_pass']=s['finite'] and s['baseline_goldens_exact']==159 and s['anchor_bitexact'] and s['lost_passes']==0 and s['max_rms_increase_FS']<=1e-6 and s['max_peak_increase_FS']<=1e-6 and bool(meaningful)
for name,data in [('SCREENS.json',s),('ALL-REGRESSIONS.json',fail),('CHANGED-RECORDS.json',changed),('MEANINGFUL.json',meaningful)]:
 (H/name).write_text(json.dumps(data,indent=2)+'\n')
print(json.dumps(s,indent=2))
for x in changed:print(x['id'],x['rate'],b(x),c(x))
