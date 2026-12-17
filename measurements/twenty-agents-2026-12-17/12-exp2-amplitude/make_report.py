from pathlib import Path
import json,csv,hashlib
import numpy as np
O=Path(__file__).resolve().parent;T=O/'trial'
r=json.loads((T/'RESULTS.json').read_text());rows=r['rows'];records=json.loads((T/'RECORDS.json').read_text())
fields=['index','id','cohort','rate','H0_array','H1_array','H0_rms_FS','H1_rms_FS','H0_peak_FS','H1_peak_FS','H0_pass','H1_pass','nonregression','candidate_vs_baseline_peak_FS','candidate_vs_baseline_rms_FS']
export=[]; agg={}
for x in rows:
 i=x['index'];b=x['models']['H0']['full'];c=x['models']['H1']['full']; y0=np.load(T/'audio/H0'/f'{i:03}.npy');y1=np.load(T/'audio/H1'/f'{i:03}.npy');d=y1.astype(float)-y0.astype(float)
 export.append(dict(zip(fields,[i,x['id'],x['cohort'],x['rate'],f'audio/H0/{i:03}.npy',f'audio/H1/{i:03}.npy',b['rms_FS'],c['rms_FS'],b['peak_FS'],c['peak_FS'],b['pass_1e_6'],c['pass_1e_6'],x['nonregression'],float(abs(d).max()),float(np.sqrt(np.mean(d*d)))])))
 for cohort in ['all',x['cohort']]:
  a=agg.setdefault(cohort,{'records':0,'samples':0,'H0_sse':0.,'H1_sse':0.,'H0_peak_FS':0.,'H1_peak_FS':0.,'H0_passes':0,'H1_passes':0,'rms_improved':0,'rms_regressed':0,'peak_regressed':0,'nonregression_failures':0,'exact_H0_H1_arrays':0})
  a['records']+=1;a['samples']+=y0.size
  for label,v in [('H0',b),('H1',c)]:
   a[label+'_sse']+=v['rms_FS']**2*y0.size;a[label+'_peak_FS']=max(a[label+'_peak_FS'],v['peak_FS']);a[label+'_passes']+=v['pass_1e_6']
  a['rms_improved']+=c['rms_FS']<b['rms_FS'];a['rms_regressed']+=c['rms_FS']>b['rms_FS'];a['peak_regressed']+=c['peak_FS']>b['peak_FS'];a['nonregression_failures']+=not x['nonregression'];a['exact_H0_H1_arrays']+=y0.tobytes()==y1.tobytes()
for a in agg.values():
 for label in ['H0','H1']:a[label+'_pooled_rms_FS']=(a.pop(label+'_sse')/a['samples'])**.5
for filename,data in [('METRICS-INDEX.csv',export),('ALL-REGRESSIONS.csv',[x for x in export if not x['nonregression']])]:
 with (T/filename).open('w') as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(data)
(T/'AGGREGATES.json').write_text(json.dumps(agg,indent=2)+'\n')
p=['# Double exp2 Color amplitude precision trial','', '**Rejected:** one frozen candidate completed all141 fullraw stereo evaluations. RMS improves8 records and regresses5; peak never regresses. Passes remain49/141 at max≤1e-6 FS. All114 freshly compiled H0 arrays match main golden words exactly; every output is finite. No product changes.','', 'Only `std::pow(10.0, gainDb / 40)` becomes `std::exp2(gainDb * (std::log2(10.0) / 40.0))`. Every operand and result is Double. This exact-real identity changes floating-point expression and library evaluation only; all states, targets, timing, clocks, smoothing, interpolation, activation, and other RBJ nodes are preserved. No grid or follow-up candidate was run.','', 'Before freeze, reviewed the v22 AMPLITUDE-PRIOR-NOTE, the v3 research source/README, and prior round2/twenty-agent patches. The earlier v3 amplitude3 expression uses public `fatstackMath::exp2(float(db)*.08304820237218406f)`, a distinct Float approximation. Searches of earlier measurement md/py/patch/json artifacts did not find this exact standard Double formulation. It is not the earlier Float amplitude quantization or power-coordinate smoothing experiment.','', 'These are reused selection/regression records:114 current-main anchors and27 physically matched Gain0 benchmark records, including Color0/25/100 at44.1/48/96kHz. No claim of unseen validation or audible improvement follows from tiny numerical differences. No fitted gain, alignment, normalization, trimming, correction table or proprietary inspection was used.','', '|Cohort|H0 pooled RMS FS|H1 pooled RMS FS|H0 max FS|H1 max FS|RMS better/worse|Pass H0/H1|Exact H0/H1 arrays|','|---|---:|---:|---:|---:|---:|---:|---:|']
for k,a in agg.items():p.append(f"|{k}|{a['H0_pooled_rms_FS']:.17g}|{a['H1_pooled_rms_FS']:.17g}|{a['H0_peak_FS']:.17g}|{a['H1_peak_FS']:.17g}|{a['rms_improved']}/{a['rms_regressed']}|{a['H0_passes']}/{a['H1_passes']}|{a['exact_H0_H1_arrays']}|")
p+=['','Pooled RMS weights every stereo sample equally. The strict per-record gate rejects any regression regardless of aggregate direction. Complete per-record metrics/pass/exact fields are in `trial/RESULTS.json`; `trial/METRICS-INDEX.csv` adds H0/H1 array paths and candidate-versus-baseline deltas for every zero-based RECORDS index.','', 'All regressions (no omissions):','', '|Index|ID|H0 RMS FS|H1 RMS FS|H0 max FS|H1 max FS|','|---:|---|---:|---:|---:|---:|']
for x in export:
 if not x['nonregression']:p.append(f"|{x['index']}|{x['id']}|{x['H0_rms_FS']:.17g}|{x['H1_rms_FS']:.17g}|{x['H0_peak_FS']:.17g}|{x['H1_peak_FS']:.17g}|")
p+=['','Reproduce using the Python environment in COMMON.md and `run.py` with a fresh `trial` destination. The shared runner is hashed in `trial/FROZEN-BEFORE.json`. The copied `trial/driver-frozen.py`, exact H0/H1 source and patch, protocol, RECORDS, all input/reference/golden files, bridge/public header and SDK headers were SHA256 frozen before compilation or output. `trial/BUILD.json` retains exact strict compiler commands and library hashes; build logs and private dylibs remain available. `trial/audio/H0` and `H1` contain all282 complete native Float32 stereo arrays. `ARTIFACTS-SHA256.json` hashes the completed packet; prefreeze files were rechecked after execution by the runner. No Git, shared-source, product, device or installation changes occurred.']
(O/'REPORT.md').write_text('\n'.join(p)+'\n')
files={str(p.relative_to(O)):hashlib.sha256(p.read_bytes()).hexdigest() for p in O.rglob('*') if p.is_file() and p.name!='ARTIFACTS-SHA256.json'}
(O/'ARTIFACTS-SHA256.json').write_text(json.dumps(files,indent=2)+'\n')
print(json.dumps(agg,indent=2))
