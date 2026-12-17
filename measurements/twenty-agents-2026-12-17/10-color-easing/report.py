from pathlib import Path
import json,csv,hashlib
import numpy as np
H=Path(__file__).resolve().parent
T=H/'trial'
r=json.loads((T/'RESULTS.json').read_text()); rows=r['rows']; records=json.loads((T/'RECORDS.json').read_text())
with (H/'METRICS.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['index','id','cohort','H0_RMS_FS','H1_RMS_FS','H0_max_FS','H1_max_FS','H0_pass','H1_pass','nonregression'])
 for v in rows:
  a,b=[v['models'][k]['full'] for k in ['H0','H1']];w.writerow([v['index'],v['id'],v['cohort'],a['rms_FS'],b['rms_FS'],a['peak_FS'],b['peak_FS'],a['pass_1e_6'],b['pass_1e_6'],v['nonregression']])
index=[];stats={}
for label in ['H0','H1']:
 ss=0.;n=0;mx=0.
 for v in rows:
  p=T/'audio'/label/f"{v['index']:03d}.npy";a=np.load(p,mmap_mode='r');m=v['models'][label]['full'];ss+=m['rms_FS']**2*a.size;n+=a.size;mx=max(mx,m['peak_FS'])
  index.append({'index':v['index'],'record_id':v['id'],'record':records[v['index']],'model':label,'path':str(p.relative_to(H)),'file_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'shape':list(a.shape),'dtype':str(a.dtype),'raw_sha256':v['models'][label]['raw_sha256']})
 stats[label]={'sample_weighted_RMS_FS':float((ss/n)**.5),'max_FS':mx,'pass_1e_6':sum(v['models'][label]['full']['pass_1e_6'] for v in rows),'exact_reference':sum(v['models'][label]['full']['exact'] for v in rows),'scalar_samples':n}
(H/'OUTPUT-INDEX.json').write_text(json.dumps(index,indent=2)+'\n')
(H/'AGGREGATE.json').write_text(json.dumps(stats,indent=2)+'\n')
reg=[v for v in rows if not v['nonregression']]
lines=['# Color coefficient smoothstep trial','', '**Rejected.** One frozen Color-only candidate compiled and evaluated all141 complete stereo records. H0 exactly matches all114 current-main goldens; both models are finite. The strict gate fails on '+str(len(reg))+' records. This is selection evidence, not independent validation or sonic identity.','', 'The candidate replaces the EQ weight t=phase/32 with u=t*t*(3-2*t) at the existing global32 phase. Endpoints, target/smoother updates, first-activation snap, shared interpolate(), HP startup, and audio path remain unchanged. Prior public measurements in model-v2 startup/color-schedule explicitly describe coefficient-linear interpolation; a targeted smoothstep search found no retained exact candidate. The public32 span motivates a falsifiable alternative, not recovery of proprietary internals.','', '| Model | Fullraw sample-weighted stereo RMS FS | Global max FS | 1e-6 passes | Exact reference |','|---|---:|---:|---:|---:|']
for k,v in stats.items(): lines.append(f"| {k} | {v['sample_weighted_RMS_FS']:.17g} | {v['max_FS']:.17g} | {v['pass_1e_6']}/141 | {v['exact_reference']}/141 |")
lines+=['', 'RMS improves24, regresses53, unchanged64. Peak regresses17. Pass counts remain49/141. No promotion or source/device/Git change is justified.','', 'All per-record raw RMS/max/pass results are in METRICS.csv and trial/RESULTS.json; every native output is retained as lossless float32 stereo NPY. OUTPUT-INDEX.json maps all282 arrays to frozen RECORDS, hashes and shapes. Aggregate RMS weights every scalar sample from complete recordings. No fitting, alignment, trimming or normalization is used.','', 'trial/FROZEN-BEFORE.json pins source, patch, protocol, RECORDS, all input/reference/golden artifacts and compiler headers before builds or output. trial/BUILD.json retains exact strict compiler commands and library hashes. run.py reproduces the sole candidate; report.py creates the summary/index. attempt1-interrupted preserves an initial identical freeze stopped by a mistakenly short shell timeout before evaluation. The unchanged candidate was refrozen in fresh trial/ and completed. No variant or parameter selection occurred.','', '## Every strict nonregression failure','', '| Index | ID | H0 RMS | H1 RMS | H0 max | H1 max |','|---:|---|---:|---:|---:|---:|']
for v in reg:
 a,b=[v['models'][k]['full'] for k in ['H0','H1']];lines.append(f"| {v['index']} | {v['id']} | {a['rms_FS']:.17g} | {b['rms_FS']:.17g} | {a['peak_FS']:.17g} | {b['peak_FS']:.17g} |")
(H/'REPORT.md').write_text('\n'.join(lines)+'\n')
print(json.dumps({'aggregate':stats,'regressions':len(reg),'arrays':len(index)}))
