from pathlib import Path
import json,csv,hashlib
p=Path(__file__).resolve().parent;t=p/'trial'
r=json.loads((t/'RESULTS.json').read_text());s=json.loads((t/'SUMMARY.json').read_text());b=json.loads((t/'BUILD.json').read_text())
rows=r['rows'];fail=[v for v in rows if not v['nonregression']]
fields=['index','id','cohort','H0_rms','H1_rms','rms_delta','H0_peak','H1_peak','peak_delta','H0_pass','H1_pass','nonregression']
with (p/'ALL-RESULTS.csv').open('w') as f:
 w=csv.writer(f);w.writerow(fields)
 for v in rows:
  x=v['models']['H0']['full'];y=v['models']['H1']['full'];w.writerow([v['index'],v['id'],v['cohort'],x['rms_FS'],y['rms_FS'],y['rms_FS']-x['rms_FS'],x['peak_FS'],y['peak_FS'],y['peak_FS']-x['peak_FS'],x['pass_1e_6'],y['pass_1e_6'],v['nonregression']])
(p/'FAILURES.json').write_text(json.dumps(fail,indent=2)+'\n')
lost=sum(v['models']['H0']['full']['pass_1e_6'] and not v['models']['H1']['full']['pass_1e_6'] for v in rows)
text=f'''# Experiment 07: Gain after HP pair, before Color

REJECTED. The one fixed candidate changes audio order from HP1 → HP2 → Color → Input Gain to HP1 → HP2 → Input Gain → Color. Across all159 reused selection/regression records, RMS improves on{s['rms_improved']}, regresses on{s['rms_regressed']}, and is unchanged on{159-s['rms_improved']-s['rms_regressed']}. Peak regresses on{s['peak_regressed']}; {len(fail)} records fail the strict per-record gate. No promotion or follow-up tuning.

All159 current-main H0 golden outputs are byte-exact. All H0/H1 samples are finite. Baseline/candidate 1e-6FS pass counts are{s['baseline_passes']}/{s['candidate_passes']}; lost passes={lost}. Complete original stereo frames, startup, silence, events and tails are scored without alignment, normalization, trimming or fitted gain. This is known selection/regression evidence, not independent validation or proof of physical topology.

## Exact scope and prior review

Reviewed `../COMMON.md`, previous20 `EXPERIMENT-TABLE.md`, and the previous exact-Color `PRIOR-REVIEW.md` describing conditional C0 HP gain-placement alternatives. This candidate is specifically distinct from gain before all filters: HP1/HP2 still consume the original pre-Gain input. Only Color audio processing is moved across the existing Gain block. HP role0/1, Color role2, Gain role3, compressor role4 and limiter role5 remain fixed. Color uses the identical ordinary stage2 coefficient/process branch. The unchanged HP loop stops at2 instead of3, and that Color branch runs after Gain.

The Gain gate now observes post-HP/pre-Color input and the Color gate observes post-Gain input, as required by this placement. Gate thresholds/algorithms, begin/end calls per role, float smoothers, per-sample control update counts, Color coefficients, HP phase updates, bundle/integer/short-wake helpers and compressor replay calls remain unchanged. Gain range stays ±24dB. No parameters fitted or additional cases selected after outputs.

## Reproduction and provenance

Run from workspace root:

```
'/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python' fatstack-twenty-round2-20261217/07-gain-position/run.py > fatstack-twenty-round2-20261217/07-gain-position/run.log 2>&1
```

`run.py` derives the one candidate with asserted exact replacements; its hash is pinned in `trial/PROTOCOL.json`. `trial/H1.patch` is the complete patch. `trial/FROZEN-BEFORE.json` pins exact H0/H1 source, protocol, records, bridge, helper, SDK headers, shared runner, and all input/reference/current-golden files before native build or candidate output. It is rechecked by shared runner after rendering. The actual command lines and dylib hashes are in `trial/BUILD.json`; compiler stdout/stderr is retained in `trial/build/H0/compile.log` and H1 equivalent. Native complete outputs: `trial/audio/H0/000.npy`…`158.npy` and H1 equivalent (318 files).

The first invocation accidentally used a1-second process timeout and was terminated during native build before any audio directory/output. Its frozen artifacts are retained as `interrupted-timeout-before-audio/` and its empty log as `interrupted-timeout.log`. The same exact source/protocol/run.py was then rerun in the new empty `trial/` with a120-second timeout and completed successfully. No candidate modification occurred between attempts.

H0 compile command:
```
{' '.join(b['H0']['command'])}
```
H1 uses the corresponding `build/H1` paths. Strict `-O3 -fno-fast-math -ffp-contract=off -fno-associative-math` native dylibs are used.

Full scores and hashes: `trial/RESULTS.json`; exact source records: `trial/RECORDS.json`; compact complete scores: `ALL-RESULTS.csv`; all failed records unabridged: `FAILURES.json`. No earlier failure was removed or reinterpreted.

## Every strict failure

|Index|Record|H0 RMS FS|H1 RMS FS|H0 peak FS|H1 peak FS|
|---:|---|---:|---:|---:|---:|
'''
for v in fail:
 x=v['models']['H0']['full'];y=v['models']['H1']['full'];text+=f"|{v['index']}|{v['id']}|{x['rms_FS']:.12g}|{y['rms_FS']:.12g}|{x['peak_FS']:.12g}|{y['peak_FS']:.12g}|\n"
(p/'REPORT.md').write_text(text)
files=[v for v in p.rglob('*') if v.is_file() and v.name!='FINAL-MANIFEST.json']
(p/'FINAL-MANIFEST.json').write_text(json.dumps({str(v.relative_to(p)):hashlib.sha256(v.read_bytes()).hexdigest() for v in files},indent=2)+'\n')
print(json.dumps({'failed_records':len(fail),'lost_passes':lost,'outputs':len(list((t/'audio').rglob('*.npy'))),'all_h0_goldens':r['baseline_goldens_exact']}))
