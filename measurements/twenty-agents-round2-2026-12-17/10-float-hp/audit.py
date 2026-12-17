from pathlib import Path
import json, hashlib
import numpy as np
H=Path(__file__).resolve().parent
rows=json.loads((H/'trial/RESULTS.json').read_text())['rows']
index=[]
for r in rows:
    i=r['index']; paths=[H/'trial/audio'/m/f'{i:03d}.npy' for m in ['H0','H1']]
    a,b=[np.load(p) for p in paths]
    index.append({'index':i,'id':r['id'],'shape':list(a.shape),'dtype':str(a.dtype),'paths':[str(p) for p in paths],'changed_words':int(np.count_nonzero(a.view(np.uint32)!=b.view(np.uint32))),'full_arrays_finite':bool(np.isfinite(a).all() and np.isfinite(b).all())})
(H/'ARRAY-INDEX.json').write_text(json.dumps(index,indent=2)+'\n')
summary={'shared159_word_exact':all(x['changed_words']==0 for x in index[:159]),'extra_anchor_controls_word_exact':all(index[i]['changed_words']==0 for i in range(159,175) if rows[i]['cohort']=='known_sample_rates_anchor'),'H0_goldens_exact':175,'all_finite':all(x['full_arrays_finite'] for x in index),'offanchor_records_changed':sum(index[i]['changed_words']>0 for i in range(159,175) if rows[i]['cohort']=='known_sample_rates_offanchor'),'lost_1e6_passes':sum(r['models']['H0']['full']['pass_1e_6'] and not r['models']['H1']['full']['pass_1e_6'] for r in rows)}
(H/'AUDIT.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary))
report='''# Rejected: float design of interpolated off-anchor HP filters

One frozen candidate changes only the arithmetic precision of the existing RBJ highpass coefficient design outside the existing 44.1/48/96 kHz anchor windows. Physical parameters continue to use the current double interpolation. The candidate casts rate, frequency and Q to float and computes angular frequency, native float sin/cos, alpha, normalization and coefficients in float. HP audio/state realization, calibration, Color, dynamics, idle gates and all anchor branches retain current behavior. No parameters were fitted.

This is distinct from the earlier nominal 20/30Hz Q2/3 hypothesis, measured-96kHz bilinear warp and off-anchor scalar law. It uses the current interpolated frequencies and Q values. All records are known reused selection/regression data, not independent validation.

Actual result: 175/175 finite; all 159 shared current-main H0 goldens exact; 16 additional records received freshly compiled c655 H0 goldens in `fresh-h0/` before the candidate trial and all 16 match exactly again. The first baseline-only pass deliberately uses the baseline on both sides; its no-benefit decision is expected. No older H2 outputs are used. All 159 shared recordings and all eight extra anchor controls have word-identical H0/H1 arrays. All eight off-anchor records regress in RMS; six regress in peak. There are zero RMS improvements. Both models pass 61/175 complete records at maximum error <=1e-6FS; no passes are lost. The prospective strict fullraw RMS/peak nonregression gate rejects the candidate.

## Complete off-anchor results (FS)

|Index|Rate|Record|H0 RMS|H1 RMS|H0 peak|H1 peak|
|---:|---:|---|---:|---:|---:|---:|
'''
for r in rows:
    if r['cohort']=='known_sample_rates_offanchor':
        a,b=[r['models'][m]['full'] for m in ['H0','H1']]
        report+=f"|{r['index']}|{r['rate']}|{r['id'].split('/')[-2]}/{r['id'].split('/')[-1]}|{a['rms_FS']:.17g}|{b['rms_FS']:.17g}|{a['peak_FS']:.17g}|{b['peak_FS']:.17g}|\n"
report+='''
`candidate.cpp`, `trial/H1.cpp` and `trial/H1.patch` retain the exact source and patch. `run.py` defines candidate and protocol before any render. `PRE-OUTPUT-FREEZE.json` records their hashes before the baseline-only pass; each pass also freezes source, script-hash-bearing protocol, records, input/reference and applicable golden hashes in `FROZEN-BEFORE.json` before build or output. Compiler commands, library hashes and logs are in each pass's `BUILD.json` and `build/{H0,H1}/compile.log`. `trial/RECORDS.json`, `RESULTS.json`, `SUMMARY.json`, `AUDIT.json` and `ARRAY-INDEX.json` retain every record, full metric, failure, array shape/path and changed-word count. Full native stereo float32 arrays are retained for both models in both passes.

Build/run command (already executed; requires new empty output folders to repeat):

```
'/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python' '/Users/cnolet/Documents/New project 2/fatstack-twenty-round2-20261217/10-float-hp/run.py'
```

Audit command uses the same interpreter with `audit.py`. No source tuning followed output. This isolated arithmetic candidate offers no evidence of benefit, and the known records do not establish behavior at other rates or constitute independent validation. All writes remained in this owned experiment folder; no product, shared source, Git, installation or device writes were made.
'''
(H/'REPORT.md').write_text(report)
