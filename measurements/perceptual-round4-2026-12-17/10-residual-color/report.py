from pathlib import Path
import json,csv,sys,hashlib
import numpy as np
HERE=Path(__file__).resolve().parent;T=HERE/'trial'
sys.path.insert(0,str(HERE.parent/'shared'))
import perceptual
r=json.loads((T/'RESULTS.json').read_text());p=json.loads((T/'PERCEPTUAL.json').read_text())
rows=[]
for raw,proxy in zip(r['rows'],p['rows']):
 row={'index':raw['index'],'id':raw['id'],'raw_nonregression':raw['nonregression']}
 for label in ['H0','H1']:
  for k,v in raw['models'][label]['full'].items():row[label+'_'+k]=v
  for k,v in proxy['models'][label].items():
   if isinstance(v,dict):
    for sk,sv in v.items():row[label+'_'+k+'_'+sk]=sv
   else:row[label+'_'+k]=v
 for k in ['rms_FS','peak_FS']:row['delta_'+k]=row['H1_'+k]-row['H0_'+k]
 for k in ['erb_abs_dB','envelope_abs_dB','ild_abs_dB']:
  row['delta_'+k+'_p95']=row['H1_'+k+'_p95']-row['H0_'+k+'_p95']
 row['delta_loss_dB_heuristic']=row['H1_loss_dB_heuristic']-row['H0_loss_dB_heuristic']
 rows.append(row)
with (HERE/'ALL-RECORDS.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
fails=[x for x in rows if not x['raw_nonregression']]
pooled={}
for label in ['H0','H1']:
 total=0;energy=0.;peak=0.
 for raw in r['rows']:
  arr=perceptual.load_array(T/'audio'/label/f"{raw['index']:03d}.npy.gz");n=arr.size
  m=raw['models'][label]['full'];total+=n;energy+=n*m['rms_FS']**2;peak=max(peak,m['peak_FS'])
 pooled[label]={'rms':float(np.sqrt(energy/total)),'peak':peak}
summary={'pooled':pooled,'largest_raw_rms_regression':max(rows,key=lambda x:x['delta_rms_FS']), 'largest_absolute_proxy_loss_change':max(abs(x['delta_loss_dB_heuristic']) for x in rows),'proxy_loss_regressed':sum(x['delta_loss_dB_heuristic']>0 for x in rows),'proxy_loss_improved':sum(x['delta_loss_dB_heuristic']<0 for x in rows),'raw_failed_ids':[x['id'] for x in fails]}
(HERE/'DETAIL-SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')
text=f'''# Residual Color reevaluation: no promotion

One fixed candidate compiled and rendered all159 current known selection records. All159 H0 goldens reproduced exactly; H0/H1 complete outputs were finite. H1 improves raw RMS on46 records, regresses57, ties56; peak regressions0. Both pass53/159 at fullraw peak ≤1e-6FS. Historical strict decision remains `REJECT_OR_NO_BENEFIT`.

Shared prospective proxy: `NO_PROXY_PROMOTION`. Equal-record active loss changes from {p['baseline_mean_loss_dB']:.17g} to {p['candidate_mean_loss_dB']:.17g}dB (141 active records). There is no material improvement, strong spectral improvement, or >.25dB p95 guard failure. Tiny numerical movement offers no demonstrated perceptual benefit. No listening or inaudibility claim is made.

| Model | Fullraw sample-weighted RMS FS | Fullraw max FS |
|---|---:|---:|
| H0 | {pooled['H0']['rms']:.17g} | {pooled['H0']['peak']:.17g} |
| H1 | {pooled['H1']['rms']:.17g} | {pooled['H1']['peak']:.17g} |

## Exact mechanism and historical context

Deliberate reevaluation of round1/07 residual Color, previously rejected with50 RMS regressions/141. All three prior experiment tables and that report were reviewed; previous failures remain. Color alone now computes binary64 residual `(b0-1)*x+(b1-a1)*dry1+(b2-a2)*dry2-a1*r1-a2*r2` and returns `x+residual`. Dry and residual histories are separate binary64 fields, zeroed at reset. No coefficient, interpolation, gain/comp short-wake helper, other stage, UI, ID, range, preset, 1x or32-frame schedule is changed. No unity branch, correction table, fitting or retuning.

Substituting `y=x+r` shows the specified recurrence is algebraically equivalent to direct DF1 even with time-varying coefficients when both histories are retained. Finite arithmetic and its state rounding differ. A claim that this particular general residual recurrence inherently changes the exact time-varying transfer would be incorrect.

## Evidence and limits

`run.py` is the sole candidate constructor. `OUTER-FROZEN-BEFORE.json` pins its source, shared source, proxy and protocol before outputs; `trial/FROZEN-BEFORE.json` pins exact H0/H1 source/patch, protocol, records, input/reference/golden/build dependencies before compilation. Strict native compiler commands and library hashes are in `trial/BUILD.json`; both compile logs remain. Frozen files were verified by the runner after rendering. Shared proxy SHA256: `{p['method_sha256']}`.

`trial/RESULTS.json` retains every raw metric, hash and strict failure; `trial/PERCEPTUAL.json` retains all shared feature means/p95/max/count, inactive-energy and residual/reference descriptors, every proxy loss and guard result. `ALL-RECORDS.csv` combines all metrics and signed deltas; `DETAIL-SUMMARY.json` records pooled and worst changes. All318 complete raw stereo arrays are retained as compressed `trial/audio/H0|H1/000.npy.gz` through `158.npy.gz`, hardlinked to content-addressed blobs. `trial/RECORDS.json` maps indices to exact sources. No alignment, normalization, trimming or perrecord gain fit enters scores.

No candidate promotion, fresh validation, wrapper/MPC/device/CPU validation or ABX was performed because the selection proxy supplies no material benefit. This objective screen is heuristic and cannot certify inaudibility.

## Every raw strict regression

All57 failures are RMS-only; peak and1e-6 pass counts do not regress. Full proxy regressions of every size are retained in the CSV/JSON.

| Index | Record | H0 RMS FS | H1 RMS FS | Delta FS |
|---:|---|---:|---:|---:|
'''
for x in fails:text+=f"| {x['index']} | {x['id']} | {x['H0_rms_FS']:.17g} | {x['H1_rms_FS']:.17g} | {x['delta_rms_FS']:.17g} |\n"
(HERE/'REPORT.md').write_text(text)
files=[p for p in HERE.rglob('*') if p.is_file() and p.name!='FINAL-FILES-SHA256.json']
(HERE/'FINAL-FILES-SHA256.json').write_text(json.dumps({str(p.relative_to(HERE)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},indent=2)+'\n')
print(json.dumps({k:v for k,v in summary.items() if k not in ['largest_raw_rms_regression','raw_failed_ids']}))
