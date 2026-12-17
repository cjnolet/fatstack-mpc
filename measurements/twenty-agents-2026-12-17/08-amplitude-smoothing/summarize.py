from pathlib import Path
import json,csv,hashlib
ROOT=Path(__file__).resolve().parent
P=ROOT/'trial-complete'
r=json.loads((P/'RESULTS.json').read_text()); records=json.loads((P/'RECORDS.json').read_text())
rows=[]
for a,b in zip(r['rows'],records):
 h0=a['models']['H0']['full'];h1=a['models']['H1']['full']
 rows.append({'index':a['index'],'id':a['id'],'cohort':a['cohort'],'rate':a['rate'],'critical18':b['cohort']=='benchmark27' and b['case']['parameters']['Color']>0,'H0_rms_FS':h0['rms_FS'],'H1_rms_FS':h1['rms_FS'],'delta_rms_FS':h1['rms_FS']-h0['rms_FS'],'H0_peak_FS':h0['peak_FS'],'H1_peak_FS':h1['peak_FS'],'delta_peak_FS':h1['peak_FS']-h0['peak_FS'],'H0_pass_1e_6':h0['pass_1e_6'],'H1_pass_1e_6':h1['pass_1e_6'],'nonregression':a['nonregression'],'H0_array':f'audio/H0/{a["index"]:03d}.npy','H1_array':f'audio/H1/{a["index"]:03d}.npy'})
for name,rr in [('FULLRAW.csv',rows),('REGRESSIONS.csv',[a for a in rows if not a['nonregression']]),('CRITICAL18.csv',[a for a in rows if a['critical18']])]:
 with (P/name).open('w') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rr)
def stat(rr):
 return {'count':len(rr),'rms_improved':sum(a['delta_rms_FS']<0 for a in rr),'rms_regressed':sum(a['delta_rms_FS']>0 for a in rr),'peak_regressed':sum(a['delta_peak_FS']>0 for a in rr),'rms_equal':sum(a['delta_rms_FS']==0 for a in rr),'strict_record_regressions':sum(not a['nonregression'] for a in rr),'baseline_passes':sum(a['H0_pass_1e_6'] for a in rr),'candidate_passes':sum(a['H1_pass_1e_6'] for a in rr)}
stats={k:stat(rr) for k,rr in [('all141',rows),('main114',[a for a in rows if a['cohort']=='main114']),('benchmark27',[a for a in rows if a['cohort']=='benchmark27']),('critical18',[a for a in rows if a['critical18']])]}
(P/'COHORT_SUMMARY.json').write_text(json.dumps(stats,indent=2)+'\n')
critical=[a for a in rows if a['critical18']]
head='| Record | H0 RMS FS | H1 RMS FS | H0 max FS | H1 max FS |\n|---|---:|---:|---:|---:|\n'
table=''.join(f'| {a["id"]} | {a["H0_rms_FS"]:.12g} | {a["H1_rms_FS"]:.12g} | {a["H0_peak_FS"]:.12g} | {a["H1_peak_FS"]:.12g} |\n' for a in critical)
report='''# Color power-gain smoother: rejected

The tested candidate fails the frozen fullraw nonregression gate. All 141 stereo recordings were evaluated without fitting, alignment, normalization, trimming or supplemental scoring windows. H0 reproduced all 114 required main-source cached goldens exactly; all outputs were finite. No product, shared source, Git or device changes were made.

## Prior review and the single frozen alternative

The requested Float linear-amplitude smoother is already present in retained `FATSTACK-build/fatstack-mpc/tools/research_color_transient_v6.py`, mode2: reset amplitude1, target Float(pow(10,gain/40)), recovered Float FMA/stagnation smoother and global32 coefficient interpolation. That was a feedthrough-only diagnostic and not a strict current-main fullraw candidate. It is distinct from prior amplitude **target** arithmetic/quantization studies, which retain gain-dB state smoothing. Rather than describe that known coordinate as novel, the coordinator approved one distinct conventional coordinate: linear power gain `P=A²`.

Frozen candidate: reset Float `P=1`; calculate `targetP=float(pow(10.0,double(float(8*color))/20.0))`; update `P=smoothFloat(P,targetP,controlDecay)` on the inherited per-sample clock; coefficient builder consumes Double `sqrt(double(P))` as RBJ amplitude. This tests **coordinate plus Float target precision**, not a claim of exact baseline steady-target words. The same mathematical target does not imply exact Double arithmetic parity. Frequency, recovered decay/FMA/snap, BW1.893, coefficient normalization/interpolation, activation, audio and every other control remain inherited. No constants were fitted. No further candidate was tried.

Source and protocol were frozen in `trial-complete/FROZEN-BEFORE.json` before either private compile or output. `PROTOCOL.json` includes the hypothesis, exact prior source hash and generator script hash. `H0.cpp`, `H1.cpp`, `H1.patch`, copied build sources, strict compiler commands/logs, library hashes, and all input/reference/golden hashes are retained.

A preliminary `trial/` directory contains an interrupted pre-freeze setup: an execution timeout occurred while hashing data, before a freeze, compile or candidate output. It is preserved as evidence. The successful `trial-complete/` uses the same single candidate; no response-informed variant was made.

## Fullraw result

'''
report+='| Cohort | N | RMS improved | RMS regressed | Max regressed | Record gate failures | H0/H1 passes ≤1e-6 FS |\n|---|---:|---:|---:|---:|---:|---:|\n'
for k,v in stats.items():report+=f'| {k} | {v["count"]} | {v["rms_improved"]} | {v["rms_regressed"]} | {v["peak_regressed"]} | {v["strict_record_regressions"]} | {v["baseline_passes"]}/{v["candidate_passes"]} |\n'
report+='''
RMS is the root mean square error over the entire native stereo array; max is the largest absolute error across all frames/channels. Passing means fullraw max ≤1e-6 FS. The gate requires both metrics to be nonincreasing for every record and no lost pass. Selection recordings are not unseen validation. These failures reject promotion and do not establish audible similarity from isolated improvements.

## Critical 18 matched-Gain0 Color25/100 records

'''+head+table+'''
## Complete evidence/index

`trial-complete/RESULTS.json` retains every raw metric, output hash, pass and regression. `FULLRAW.csv` maps every index/id to complete H0/H1 RMS/max/pass and output array path. `REGRESSIONS.csv` retains every failed per-record gate; `CRITICAL18.csv` retains the required matched-Gain0 subset. `RECORDS.json` is the frozen complete input/reference/golden/control schedule mapping. All 282 untrimmed native Float32 stereo arrays remain at `audio/H0/000.npy` … `140.npy` and `audio/H1/000.npy` … `140.npy`. No deployment recommendation.
'''
(ROOT/'REPORT.md').write_text(report)
print(json.dumps(stats,indent=2))
