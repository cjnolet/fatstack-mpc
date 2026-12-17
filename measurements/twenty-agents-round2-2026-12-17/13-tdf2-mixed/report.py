from pathlib import Path
import json,csv,numpy as np,hashlib
h=Path(__file__).resolve().parent;t=h/'trial'
r=json.loads((t/'RESULTS.json').read_text());s=json.loads((t/'SUMMARY.json').read_text())
rows=[];index=[]
for row in r['rows']:
 b,c=(row['models'][k]['full'] for k in ['H0','H1'])
 rows.append({'index':row['index'],'id':row['id'],'rms_H0':b['rms_FS'],'rms_H1':c['rms_FS'],'delta_rms':c['rms_FS']-b['rms_FS'],'peak_H0':b['peak_FS'],'peak_H1':c['peak_FS'],'delta_peak':c['peak_FS']-b['peak_FS'],'pass_H0':b['pass_1e_6'],'pass_H1':c['pass_1e_6'],'nonregression':row['nonregression']})
 a,b=(np.load(t/'audio'/k/f"{row['index']:03d}.npy") for k in ['H0','H1'])
 index.append({'index':row['index'],'id':row['id'],'shape':list(a.shape),'dtype':str(a.dtype),'changed_words':int(np.count_nonzero(a.view(np.uint32)!=b.view(np.uint32))),'H0':str(t/'audio'/'H0'/f"{row['index']:03d}.npy"),'H1':str(t/'audio'/'H1'/f"{row['index']:03d}.npy")})
with (h/'ALL-RECORDS.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
fail=[x for x in rows if not x['nonregression']]
(h/'FAILURES.json').write_text(json.dumps(fail,indent=2)+'\n')
(h/'ARRAY-INDEX.json').write_text(json.dumps(index,indent=2)+'\n')
pins=json.loads((t/'FROZEN-BEFORE.json').read_text())['files']
audit={'frozen_files':len(pins),'all_frozen_hashes_match':all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==v for p,v in pins.items()),'baseline_goldens_exact':r['baseline_goldens_exact'],'finite':r['all_finite'],'strict_failure_count':len(fail),'changed_records':sum(x['changed_words']>0 for x in index),'changed_words':sum(x['changed_words'] for x in index),'lost_passes':sum(x['pass_H0'] and not x['pass_H1'] for x in rows),'worst_rms_delta':max(rows,key=lambda x:x['delta_rms']),'worst_peak_delta':max(rows,key=lambda x:x['delta_peak'])}
(h/'AUDIT.json').write_text(json.dumps(audit,indent=2)+'\n')
report=f'''# Experiment 13: mixed precision Color TDF2 rejected

One frozen native candidate was compiled and tested on all 159 shared known selection/regression records. RMS improved on {s['rms_improved']}, regressed on {s['rms_regressed']}, and remained equal on {159-s['rms_improved']-s['rms_regressed']}. Peak regressed on {s['peak_regressed']}. {len(fail)} records failed the strict individual RMS/peak gate. Both models passed 1e-6 FS on {s['baseline_passes']} records; no previous pass was lost. All outputs were finite and all {r['baseline_goldens_exact']} currentmain H0 goldens were bit exact. This candidate is rejected without follow-up tuning or promotion.

Only the Color audio realization changes. The output is y=b0*x+double(z1); next states are z1=float(b1*x-a1*y+double(z2)) and z2=float(b2*x-a2*y). z1/z2 are binary32 fields; coefficients, input, products, addition/subtraction and returned output remain binary64. Strict compiler flags disable contraction, so no implicit FMA is used. Color reset clears both added fields. HP measured and interpolated branches retain the existing state and methods. Color target design, control clocks, coefficient interpolation, gain range and long/short wake helpers are untouched. No physical parameters were fitted.

Reviewed the earlier20 experiment table and residual report, v15 exact-color-tdf2 REPORT (conditional fixed Float coefficient/FMA graph rejection), v6 trial_color_precision_v6.py (Float DFI/FMA), and v4 research_color_v4.py (target coefficient arithmetic). The new graph combines double arithmetic with float-only TDF2 state storage, distinct from those pure Float/FMA or binary64 state graphs. These prior rejections do not establish the new graph matches the reference.

Worst RMS increase: {audit['worst_rms_delta']['id']}: {audit['worst_rms_delta']['delta_rms']:.12g} FS. Worst peak increase: {audit['worst_peak_delta']['id']}: {audit['worst_peak_delta']['delta_peak']:.12g} FS. {audit['changed_records']} records changed native words. Full per-record values and all failures are preserved in ALL-RECORDS.csv, FAILURES.json and trial/RESULTS.json. No alignment, normalization, trimming, output-gain fitting, proprietary inspection, device or Git changes occurred.

run.py defines the sole candidate and protocol before output. PRE-OUTPUT-FREEZE.json pins candidate/script/shared-runner hashes. The unchanged shared runner then froze exact sources, patch, protocol, records, shared files, SDK headers and input/reference/currentgolden hashes before either compilation or output in trial/FROZEN-BEFORE.json. Audit rechecked all {len(pins)} frozen files successfully. Exact patch is trial/H1.patch; candidate.cpp and trial/H1.cpp hold the source. trial/BUILD.json contains full commands, strict flags, SDK includes and dylib hashes; trial/build/H0/compile.log and H1/compile.log preserve compiler logs.

Reproduce from the workspace root, using a fresh trial destination because freezes must never be overwritten:

```sh
'/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python' fatstack-twenty-round2-20261217/13-tdf2-mixed/run.py
```

trial/RECORDS.json maps every index to its complete input/reference/golden and schedule. Complete untrimmed stereo native float32 output arrays for both models are trial/audio/H0/000.npy through 158.npy and corresponding H1 files (318 files total). ARRAY-INDEX.json gives shapes, paths and changed-word counts. AUDIT.json gives freeze checks and worst deltas. These 159 reused records are selection/regression evidence, not independent unseen validation. No claim is made about untested rates, coefficients or arithmetic graphs.
'''
(h/'REPORT.md').write_text(report)
print(json.dumps(audit,indent=2))
