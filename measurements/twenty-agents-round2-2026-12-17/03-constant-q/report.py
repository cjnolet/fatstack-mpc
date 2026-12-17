from pathlib import Path
import json,csv,hashlib
import numpy as np
here=Path(__file__).resolve().parent;t=here/'trial'
z=json.loads((t/'RESULTS.json').read_text());records=json.loads((t/'RECORDS.json').read_text());rows=z['rows']
summary=json.loads((t/'SUMMARY.json').read_text())
index=[]
for row,r in zip(rows,records):
 b,c=[row['models'][k]['full'] for k in ['H0','H1']]
 a={k:row[k] for k in ['index','id','cohort','rate','nonregression']}
 for label in ['H0','H1']:
  p=t/'audio'/label/f"{row['index']:03d}.npy";y=np.load(p,allow_pickle=False)
  a.update({label+'_path':str(p),label+'_frames':len(y),label+'_file_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),label+'_rms_FS':row['models'][label]['full']['rms_FS'],label+'_peak_FS':row['models'][label]['full']['peak_FS'],label+'_pass':row['models'][label]['full']['pass_1e_6']})
 a['rms_delta']=c['rms_FS']-b['rms_FS'];a['peak_delta']=c['peak_FS']-b['peak_FS'];index.append(a)
with (t/'METRICS-INDEX.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=index[0]);w.writeheader();w.writerows(index)
reg=[r for r in rows if not r['nonregression']]
bench=[r for r in rows if r['id'].startswith('benchmark/') and ('C25_' in r['id'] or 'C100_' in r['id'])]
qual=[]
for r in bench:
 b,c=[r['models'][k]['full'] for k in ['H0','H1']]
 if c['rms_FS']<=.99*b['rms_FS'] and c['peak_FS']<=.99*b['peak_FS']:qual.append(r['id'])
summary.update({'strict_regressions':len(reg),'lost_passes':[r['id'] for r in rows if r['models']['H0']['full']['pass_1e_6'] and not r['models']['H1']['full']['pass_1e_6']],'qualifying_nonzero_color_benchmarks':qual,'baseline_all159_golden_parity':z['baseline_goldens_exact']==159,'candidate_source_sha256':hashlib.sha256((t/'H1.cpp').read_bytes()).hexdigest()})
(here/'FINAL-SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')
lines=['# Constant analog Q Color law: rejected','',f"One frozen candidate completed all {len(rows)} reused selection/regression records. Every H0 output matches the current c655 golden Float32 words; H0 and H1 are finite. Strict nonregression fails on {len(reg)} records. RMS improves {summary['rms_improved']}, regresses {summary['rms_regressed']}; peak regresses {summary['peak_regressed']}. Complete-record max≤1e-6 FS passes change {summary['baseline_passes']}→{summary['candidate_passes']}. No promotion.",'','The sole general topology change sets `Q=1/(2*sinh(log(2)/2*1.893))` and `alpha=sin(w)/(2*Q)`, removing the digital `w/sin(w)` bandwidth factor while retaining the same low-frequency limit. Amplitude, center-frequency law, coefficient normalization, Double state/audio, global32 coefficient interpolation, limiter, compressor, controls and current wake behavior remain inherited. No parameter fit or second candidate ran.','', 'The v14 Color evidence review explicitly found no dedicated frozen constant-Q versus constant-BW fullgraph trial. Its conditional high-Color projections and earlier free-Q results favor constant octave bandwidth; this result preserves that prior skepticism. This experiment does not identify proprietary internals.','',f"At least 1% improvement in BOTH raw peak and RMS occurred in {len(qual)}/{len(bench)} nonzero-Color matched-Gain0 benchmarks: {qual}.",'','## Complete nonzero-Color benchmark panel','','|Index|ID|H0 RMS FS|H1 RMS FS|H0 peak FS|H1 peak FS|','|---:|---|---:|---:|---:|---:|']
def table(rs):
 return [f"|{r['index']}|{r['id']}|{r['models']['H0']['full']['rms_FS']:.17g}|{r['models']['H1']['full']['rms_FS']:.17g}|{r['models']['H0']['full']['peak_FS']:.17g}|{r['models']['H1']['full']['peak_FS']:.17g}|" for r in rs]
lines+=table(bench)
lines+=['','## Every strict regression','','|Index|ID|H0 RMS FS|H1 RMS FS|H0 peak FS|H1 peak FS|','|---:|---|---:|---:|---:|---:|']+table(reg)
lines+=['','## Evidence and reproduction','','`PREBUILD-FREEZE.json` locks exact source/protocol before private compile or metrics. `trial/FROZEN-BEFORE.json` freezes driver, runner, sources, bridge, SDK headers, records, inputs, references and all159 current goldens before build or candidate output. `trial/BUILD.json` and `trial/build/*/compile.log` retain strict compiler commands and dylib hashes. `trial/RECORDS.json` and `RESULTS.json` index every record and raw metric; `METRICS-INDEX.csv` adds complete array paths, frame counts, file hashes, pass states and metric deltas. All318 complete native stereo Float32 arrays are retained at `trial/audio/H0, H1/NNN.npy`.','', 'A first execution was terminated by an inadvertent one-second tool timeout during dependency hashing, before its freeze/compile/audio. The partial files are preserved under `interrupted-prebuild/`; a rerun there stopped on existing build directories. The final unchanged candidate ran in a clean trial directory with 120s command timeout. No outputs or scores existed from either interrupted attempt.','', 'Reproduce `run.py` with the NumPy/SciPy environment documented in COMMON.md and a fresh trial directory; existing frozen trials deliberately refuse overwrite. All primary scores use every raw stereo sample, with no gain fit, alignment, normalization, trimming or per-case correction. The159 records reuse prior captures; this is selection/regression evidence, not unseen validation or whole-plugin identity. No original data, shared runner, product, Git, device or installation was changed.']
(here/'REPORT.md').write_text('\n'.join(lines)+'\n')
(here/'ARTIFACTS-SHA256.json').write_text(json.dumps({str(p.relative_to(here)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(here.rglob('*')) if p.is_file() and p.name!='ARTIFACTS-SHA256.json'},indent=2)+'\n')
print(json.dumps(summary,indent=2))
