from pathlib import Path
import json,csv
p=Path(__file__).resolve().parent
rows=json.loads((p/'RESULTS.json').read_text())['rows'];summary=json.loads((p/'SUMMARY.json').read_text())
groups=[]
for cohort in sorted({r['cohort'] for r in rows}):
 for rate in sorted({r['rate'] for r in rows if r['cohort']==cohort}):
  rs=[r for r in rows if r['cohort']==cohort and r['rate']==rate]
  groups.append({'cohort':cohort,'rate':rate,'n':len(rs),'models':{l:{'mean_rms':sum(r['metrics'][l]['rms_FS'] for r in rs)/len(rs),'max':max(r['metrics'][l]['max_FS'] for r in rs),'passes':sum(r['metrics'][l]['pass_1e_6'] for r in rs)} for l in ['H0','H1']}})
(p/'COHORTS.json').write_text(json.dumps(groups,indent=2)+'\n')
with (p/'PER-RECORD.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['index','id','rate','H0_RMS','H1_RMS','H0_max','H1_max','H0_pass','H1_pass'])
 for r in rows:w.writerow([r['index'],r['id'],r['rate']]+[r['metrics'][l][k] for k in ['rms_FS','max_FS','pass_1e_6'] for l in ['H0','H1']])
t='''# Agent03: exact-unity Color kernel rejected by strict gate

One frozen candidate ports only later H2's `Biquad::processUnityAware` helper and Color dispatch at measured rates (`stage==2 && identifiedHpPair`) to exact current-main source bebedec73e662b133d753cf9fd158788d7734a311f5c66e1614b392fe77102dd. It preserves the identity subspace when coefficients and paired input/output histories match exactly; all other cases retain the inherited double kernel. Equations, coefficient scheduling, audio rounding, detector, Gain range and stage wake behavior are unchanged. No product, Git, device or reference was modified.

`FROZEN-BEFORE.json` pins the exact candidate, runner, controls, references, inputs and baseline caches before compilation or candidate audio. Native builds use the inherited clang O3, no-fast-math, no contraction recipe. All114 newly rendered H0 recordings reproduce prior minimal-wake/H1 cached audio word for word. Both outputs are finite. Full stereo NPY outputs are under audio/H0 and audio/H1; no gain fitting, alignment, normalization or trimming occurs.

The114 known selection records comprise broad84, static neutral Color/Fatness Gain18, neutral prefixes8 and factorial automation4. The factorial controls include Color return-to-zero at frames353055 and477827. This is reused known selection, not unseen reference validation. There is no claim of whole-plugin or wrapper validation.

Result: 39/114 complete records change; 75 stay word-exact to main. RMS improves14, regresses22, and stays equal78. Every per-record maximum remains unchanged. Full raw 1e-6 passes remain46/114; whole-record reference equality remains0/114. Mean record RMS changes0.0013314814737356443 →0.0013314814737309907 FS; worst raw maximum remains0.20731866359710693 FS. The strict per-record RMS nonregression gate fails despite tiny magnitudes. Do not promote this isolated patch under that gate.

Prior exact-unity reports were inspected at refinement-v8/unity-subspace/REPORT.md and unseen-unity-v028/REPORT.md. Those studies used a different scalar graph and explicitly tolerated small RMS increases in their aggregate gate. This experiment intentionally does not import that graph or relabel its stricter gate after seeing outputs. The mathematical identity helper does not close the existing large Color/dynamics errors here.

All raw metrics and regressions appear in RESULTS.json, SUMMARY.json and PER-RECORD.csv. Cohort/rate metrics follow; silence is included in these record counts (the broad cohort includes silence).

| Cohort | Rate | N | H0 RMS mean | H1 RMS mean | H0/H1 worst max | Pass H0/H1 |
|---|---:|---:|---:|---:|---:|---:|
'''
for g in groups:
 a,b=g['models']['H0'],g['models']['H1'];t+=f"| {g['cohort']} | {g['rate']} | {g['n']} | {a['mean_rms']:.17g} | {b['mean_rms']:.17g} | {a['max']:.17g}/{b['max']:.17g} | {a['passes']}/{b['passes']} |\n"
t+='\nEvery strict regression is retained below. Peak delta is zero for each.\n\n| Record | Rate | H0 RMS FS | H1 RMS FS | RMS increase FS |\n|---|---:|---:|---:|---:|\n'
for r in summary['all_regressions']:
 a,b=r['metrics']['H0']['rms_FS'],r['metrics']['H1']['rms_FS'];t+=f"| {r['id']} | {r['rate']} | {a:.17g} | {b:.17g} | {b-a:.17g} |\n"
(p/'REPORT.md').write_text(t)
