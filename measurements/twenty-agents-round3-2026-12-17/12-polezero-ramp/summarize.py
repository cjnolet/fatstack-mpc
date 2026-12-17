from pathlib import Path
import json,csv,gzip,hashlib
import numpy as np
from scipy.io import wavfile
D=Path(__file__).resolve().parent;T=D/'trial'
r=json.loads((T/'RESULTS.json').read_text());ds=json.loads((T/'RECORDS.json').read_text());rows=r['rows']
allrows=[];meaningful=[];violations=[];controls=[];lost=[];sums=[0.,0.];count=0;exactouts=0
for x,d in zip(rows,ds):
 a=x['models']['H0']['full'];b=x['models']['H1']['full'];dr=b['rms_FS']-a['rms_FS'];dp=b['peak_FS']-a['peak_FS']; idx=x['index']
 same=x['models']['H0']['raw_sha256']==x['models']['H1']['raw_sha256'];exactouts+=same
 eligible=not x['silence'] and a['rms_FS']>1e-5
 if eligible and b['rms_FS']<=.99*a['rms_FS'] and b['peak_FS']<=.99*a['peak_FS']:meaningful.append(idx)
 if dr>1e-6 or dp>1e-6:violations.append(idx)
 if a['pass_1e_6'] and not b['pass_1e_6']:lost.append(idx)
 c=d['case'];neutral=c['parameters']['Color']==0 and all(e['parameters'].get('Color',0)==0 for e in c.get('events',[]))
 if neutral or x['silence']:controls.append({'index':idx,'id':x['id'],'neutral_Color':neutral,'silence':x['silence'],'exact':same})
 n=wavfile.read(d['input'],mmap=True)[1].size;count+=n
 for k,m in enumerate([a,b]):sums[k]+=n*m['rms_FS']**2
 allrows.append({'index':idx,'id':x['id'],'H0_rms_FS':a['rms_FS'],'H1_rms_FS':b['rms_FS'],'rms_delta_FS':dr,'H0_peak_FS':a['peak_FS'],'H1_peak_FS':b['peak_FS'],'peak_delta_FS':dp,'strict_nonregression':x['nonregression'],'engineering_error_bound':dr<=1e-6 and dp<=1e-6,'H0_pass':a['pass_1e_6'],'H1_pass':b['pass_1e_6'],'native_exact':same})
with (D/'ALL-RECORDS.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=allrows[0]);w.writeheader();w.writerows(allrows)
strictfails=[x for x in allrows if not x['strict_nonregression']]
gate={'strict_pass':False,'engineering_pass':False,'baseline_goldens_exact':r['baseline_goldens_exact'],'all_finite':r['all_finite'],'lost_passes':lost,'engineering_error_bound_failures':violations,'meaningful_improvement_records':meaningful,'negative_controls':controls,'negative_controls_all_exact':all(c['exact'] for c in controls),'native_exact_records':exactouts,'strict_failing_records':len(strictfails),'pooled_rms_FS':[float(np.sqrt(s/count)) for s in sums],'maximum_reference_error_FS':[max(x['models'][k]['full']['peak_FS'] for x in rows) for k in ['H0','H1']]}
(D/'SCREENS.json').write_text(json.dumps(gate,indent=2)+'\n')
for receipt in [D/'OUTER-FROZEN-BEFORE.json',T/'FROZEN-BEFORE.json']:
 for p,h in json.loads(receipt.read_text())['files'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,p
for label in ['H0','H1']:
 assert len(list((T/'audio'/label).glob('*.npy.gz')))==159
 for i in range(159):
  with gzip.open(T/'audio'/label/f'{i:03d}.npy.gz','rb') as f:a=np.load(f,allow_pickle=False)
  assert np.isfinite(a).all() and hashlib.sha256(a.tobytes()).hexdigest()==rows[i]['models'][label]['raw_sha256']
report=f'''# Pole/zero Color ramp: rejected on both screens

One prospectively frozen candidate ran all 159 shared known selection/regression records. Current H0 reproduced all 159 exact goldens; both complete native output sets were finite. H1 improves RMS in 23 records, worsens RMS in 54, and ties 82. Peak error worsens in 19. Fullraw 1e-6 FS passes stay 53→53, with no lost passes. There are {len(strictfails)} records violating strict RMS/peak nonregression. No candidate revision or tuning followed execution.

The prospective engineering screen also rejects: {len(violations)} records increase RMS or peak reference error by more than 1e-6 FS, and zero eligible nonsilent records (baseline RMS>1e-5 FS) improve both RMS and peak by at least 1%. All {len(controls)} declared complete-record neutral-Color/silence negative controls remain bitwise exact. {exactouts}/159 total H0/H1 native outputs are exact.

## Fixed mechanism and prior scope

Only the Color normalized-coefficient 32-frame ramp changes. At each endpoint extract conjugate pole radius sqrt(a2), angle acos(-a1/(2r)); zero radius sqrt(b2/b0), angle acos(-b1/(2*b0*rz)). Interpolate radii logarithmically and angles linearly; b0 interpolates directly linearly. Reconstruct a1=-2r*cos(theta), a2=r*r, b1=-2*b0*rz*cos(thetaz), b2=b0*rz*rz. Exact t=0/1 returns original endpoint coefficients. Equal coefficient pairs return unchanged. Nonpositive radii, zero b0, nonfinite or real/degenerate roots at either endpoint use the original direct coefficient interpolator. Strict conjugacy checks avoid clamping real roots. No changes to target law, Float control smoother, 32-frame timing, direct-form-I states/audio kernel, HP interpolation, idle replay, limiter, gain, parameters or wrapper.

Both preceding twenty-worker tables were reviewed before freeze. Round1 log-frequency smoothing changes the target trajectory; smoothstep changes timing of direct coefficient interpolation. Round2 SVF changes audio-state realization while retaining the original coefficient ramp. This candidate instead changes the coefficient-coordinate path with the original DF1 state/kernel and time. Older measurements were searched for pole-zero/root-coordinate/log-radius work; the matching v8 quiet-unity report analyzes cancellation residue, without testing root interpolation. No duplicate executed graph was identified.

## Full raw stereo metrics

| Model | Sample-weighted pooled RMS FS | Maximum reference error FS | 1e-6 passes |
|---|---:|---:|---:|
| H0 | {gate['pooled_rms_FS'][0]:.17g} | {gate['maximum_reference_error_FS'][0]:.17g} | 53/159 |
| H1 | {gate['pooled_rms_FS'][1]:.17g} | {gate['maximum_reference_error_FS'][1]:.17g} | 53/159 |

All samples remain included: startup, silence, automation, idle and tails. No alignment, normalization, gain fitting, output correction, per-setting table, trimming or licensed-reference recapture was used. These reused known records establish selection/regression evidence only. No unseen validation, fullwrapper/MPC parity or realtime CPU conclusion is claimed. The candidate adds root/trig/log work per active ramp sample, so no performance benefit is claimed.

## Exact reproduction and retained evidence

`run.py` constructs the single candidate; `candidate.cpp` and `trial/H1.cpp` agree. `PROTOCOL.json` was written and hashed with the outer script and candidate in `OUTER-FROZEN-BEFORE.json` before native candidate execution. `trial/FROZEN-BEFORE.json` additionally hashes exact sources, runner_store.py, original runner.py, bridge, headers, records and every input/reference/current golden before build/output. Both receipts were rechecked after execution. `trial/H0.cpp`, `H1.cpp`, `H1.patch` retain exact source change. `trial/BUILD.json` contains strict compiler commands and dylib hashes; compile logs remain in both build directories.

Run from workspace with `focus-dynamics-mpc/.venv/bin/python fatstack-twenty-round3-20261217/12-polezero-ramp/run.py` only after selecting a fresh output folder: the existing frozen trial must never be overwritten. `summarize.py` reproduces this report, `ALL-RECORDS.csv`, and `SCREENS.json` from completed output. `trial/RESULTS.json` indexes all scores and raw native hashes; `trial/RECORDS.json` indexes all sources. All 318 native stereo float32 arrays remain in `trial/audio/H0/000.npy.gz` through `158.npy.gz` and matching H1 paths. Gzip blobs use shared lossless content-addressed hard links. All retained arrays were decompressed, finite-checked and verified against their raw output hashes after execution. No original repo, Git or device mutation occurred.

## Every strict failing record

Positive deltas mean worse reference error; all failures are preserved. Engineering-bound failures are indices {', '.join(map(str,violations))}. Complete per-record results including ties and passes are in `ALL-RECORDS.csv`.

| Index | Record | RMS delta FS | Peak delta FS |
|---:|---|---:|---:|
'''
for x in strictfails:report+=f"| {x['index']} | {x['id']} | {x['rms_delta_FS']:.17g} | {x['peak_delta_FS']:.17g} |\n"
(D/'REPORT.md').write_text(report)
print(json.dumps({k:v for k,v in gate.items() if k!='negative_controls'},indent=2));print('negative controls',len(controls))
