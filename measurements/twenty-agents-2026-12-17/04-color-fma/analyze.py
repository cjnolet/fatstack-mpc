from pathlib import Path
import hashlib,json,subprocess
import numpy as np
from scipy.io import wavfile
O=Path(__file__).resolve().parent
rows=json.loads((O/'RESULTS.json').read_text())['rows'];rec=json.loads((O/'RECORDS.json').read_text());summ=json.loads((O/'SUMMARY.json').read_text())
extra=[]
for r,q in zip(rows,rec):
 _,ref=wavfile.read(q['reference']);channels={}
 for label in ['H0','H1']:
  y=np.load(O/'audio'/label/f"{r['index']:03d}.npy");e=y.astype(np.float64)-ref.astype(np.float64)
  channels[label]={str(c):{'rms_FS':float(np.sqrt(np.mean(e[:,c]**2))),'max_FS':float(np.max(abs(e[:,c]))),'pass_1e_6':bool(np.max(abs(e[:,c]))<=1e-6)} for c in range(2)}
 extra.append({'index':r['index'],'id':r['id'],'channels':channels})
(O/'STEREO-METRICS.json').write_text(json.dumps(extra,indent=2)+'\n')
bench=[r for r,q in zip(rows,rec) if r['cohort']=='benchmark27' and q['case']['parameters']['Color']>0]
meaningful=[r['id'] for r in bench if all(r['metrics']['H1'][k]<=.99*r['metrics']['H0'][k] for k in ['rms_FS','max_FS'])]
maxdelta=max(r['candidate_vs_baseline']['max_FS'] for r in rows)
passes={l:sum(r['metrics'][l]['pass_1e_6'] for r in rows) for l in ['H0','H1']}
text='''# Isolated Double Biquad FMA order — rejected

Tested current main `bebedec73e662b133d753cf9fd158788d7734a311f5c66e1614b392fe77102dd` with exactly one change: initial rounded Double `b1*x1`, followed by Double `std::fma(b0,x,y)`, `std::fma(b2,x2,y)`, `std::fma(-a1,y1,y)`, and `std::fma(-a2,y2,y)` in `Biquad::process`. `processMeasured` (the measured Float HP kernel), coefficient and state precision, coefficients/targets/clocks and the remaining graph are untouched. This is an isolated operation-order backport; it is neither a whole-H2 port nor a Float-state graph.

Read `COMMON.md` and the independent source reference-matching policy before execution. The prior whole-H2 scope is not repeated: this packet isolates only the requested Double chain. Prior Float endpoint/trig/clock hypotheses are unchanged. All work is confined to this folder; no product, Git, device, installation or shared-file writes were performed.

`FROZEN-BEFORE.json` freezes this runner, both sources, exact patch, protocol,141 RECORDS, all inputs/references and114 current main golden arrays before compilation or candidate output. `BUILD.json` records both actual compiler commands and library hashes; both builds succeeded. Explicit FMA is compiled under `-O3 -fno-fast-math -ffp-contract=off -fno-associative-math`. The shared normalized/plain desktop bridge is unchanged. `run.py prepare`, `run.py build`, `run.py run` are the exact execution stages; Python was `/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python`.

## Outcome

All141 complete raw stereo records are finite. Baseline H0 reproduces all114 current-main golden arrays word-exact. The27 extra benchmark records use matched Gain0 controls. All are known selection data, not unseen validation. No gain fitting, alignment, normalization or primary trimming was used.

'''
text+=f"The chain changes {summ['changed_records']}/141 complete output arrays; {summ['rms_improved']} RMS values improve, {summ['rms_regressed']} regress, and47 are unchanged at reported RMS precision. No complete-record peak changes or 1e-6 pass losses occur. Pass counts remain {passes['H0']}/141 for both sources. Maximum candidate/baseline sample difference is {maxdelta:.17g} FS. No nonzero Color benchmark improves both raw RMS and peak by1%; qualifying records: {meaningful}. This is weak numerical movement, not evidence of audible similarity. Reject under the frozen strict nonregression gate.\n\n"
text+='## Complete raw aggregate metrics\n\nEvery row includes complete recordings, including silence. Stereo-combined RMS is over both channels and every frame; peak is over both channels. Full per-record RMS/max/pass and baseline-difference metrics are in `RESULTS.json`; channel-specific RMS/max/pass are in `STEREO-METRICS.json`.\n\n| Cohort | Hz | N | H0 mean RMS FS | H1 mean RMS FS | H0/H1 worst peak FS | H0/H1 pass |\n|---|---:|---:|---:|---:|---:|---:|\n'
for g in summ['summary']:
 a=g['models']['H0'];b=g['models']['H1'];text+=f"| {g['cohort']} | {g['rate']} | {g['records']} | {a['mean_rms_FS']:.17g} | {b['mean_rms_FS']:.17g} | {a['worst_max_FS']:.17g}/{b['worst_max_FS']:.17g} | {a['passes_1e_6']}/{b['passes_1e_6']} |\n"
text+='\n## Every regression\n\nAll36 regressions are RMS-only, including neutral Color controls. No correction was attempted after seeing results.\n\n| Index | Frozen RECORDS ID | H0 RMS FS | H1 RMS FS | H1 minus H0 RMS FS |\n|---:|---|---:|---:|---:|\n'
for r in rows:
 if r['rms_regression'] or r['peak_regression'] or r['pass_loss']:
  a=r['metrics']['H0']['rms_FS'];b=r['metrics']['H1']['rms_FS'];text+=f"| {r['index']} | {r['id']} | {a:.17g} | {b:.17g} | {b-a:.17g} |\n"
text+='''
## Evidence map and limitations

- `H0.cpp`, `H1.cpp`, `H1.patch`: exact baseline, candidate and patch.
- `PROTOCOL.json`, `FROZEN-BEFORE.json`: pre-output protocol and all frozen hashes.
- `BUILD.json`, `build/H0/compile.log`, `build/H1/compile.log`: actual native build commands/results.
- `RECORDS.json`: complete immutable source/control/input/reference/golden mapping.
- `RESULTS.json`, `STEREO-METRICS.json`, `SUMMARY.json`: all complete raw metrics, regressions, passes and cache containment.
- `AUDIO-INDEX.json`: all282 native float32 arrays, `audio/H0/000.npy` through `140.npy` and corresponding H1, mapped by zero-based RECORDS index. These are complete untrimmed stereo outputs.
- `FINAL-MANIFEST.json`: all final artifact hashes.

No actual VST3, compiled product wrapper, CPU/deadline, fresh black-box audio or unseen validation was performed. The numerical result is conditional on the frozen source/bridge/compiler. Rejection is sufficient to stop this candidate; no production recommendation follows.
'''
(O/'REPORT.md').write_text(text)
manifest={str(p.relative_to(O)):hashlib.sha256(p.read_bytes()).hexdigest() for p in O.rglob('*') if p.is_file() and p.name!='FINAL-MANIFEST.json'}
(O/'FINAL-MANIFEST.json').write_text(json.dumps({'files':manifest,'count':len(manifest)},indent=2)+'\n')
print({'max_H1_H0_FS':maxdelta,'passes':passes,'meaningful_benchmark':meaningful,'artifacts':len(manifest)})
