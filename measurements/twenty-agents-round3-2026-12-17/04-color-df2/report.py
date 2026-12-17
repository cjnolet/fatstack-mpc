from pathlib import Path
import json,hashlib
P=Path(__file__).resolve().parent
r=json.loads((P/'trial/RESULTS.json').read_text());s=json.loads((P/'SCREENS.json').read_text());summary=json.loads((P/'trial/SUMMARY.json').read_text())
index=[]
for row in r['rows']:
 for k in ('H0','H1'):
  p=P/'trial/audio'/k/f"{row['index']:03d}.npy.gz"
  index.append({'index':row['index'],'id':row['id'],'model':k,'path':str(p),'gzip_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'raw_sha256':row['models'][k]['raw_sha256']})
(P/'OUTPUT-INDEX.json').write_text(json.dumps(index,indent=2)+'\n')
lines=['# Experiment04: fused canonical Color DFII rejected','',
'The actual single candidate uses canonical direct form II with double coefficients, states and audio and four explicit binary64 FMAs: `first=fma(-a1,w1,x); w=fma(-a2,w2,first); y=b0*w; y=fma(b1,w1,y); y=fma(b2,w2,y); w2=w1; w1=w`. HP processing is unchanged. Existing reset clears the two new Color delays. Color targets, ramps, clocks, gate/replay helpers, controls, wrapper and UI are unchanged. No fitting, normalization, alignment, trimming, lookup corrections or new reference acquisition occurred.','',
'## Prior scope and pre-freeze decision','',
'The assigned separately rounded canonical DFII double graph was already executed in `FATSTACK-build/fatstack-mpc/measurements/sample-accuracy-2026-12-14/color-schedule/README.md` and `tools/research_sample_color_schedule.py`, mode2. It worsened dynamic noise/tone RMS in that study. Before candidate freeze, the coordinator was notified and the candidate changed to explicit FMA feedback/feedforward. The earlier round1 double Color FMA candidate was DFI; round2 mixed TDFII stored float states; the v15 exact TDFII study used fixed Float coefficients/FMA under conditional identification assumptions. This is a bounded arithmetic-and-topology variant, not a novel canonical topology. Both previous round experiment tables and reference policy were reviewed.','',
'## Actual complete shared159 results','',
'All159 baseline goldens reproduce bit exactly; both compiled models produce finite output throughout. Known selection/regression data only, including startup, idle, automation and tails; no unseen validation claim. Strict gate FAIL and prospective engineering screen FAIL. No source change followed candidate output.','',
'| Metric | Result |','|---|---:|',
f"| Full-record RMS better / worse | {summary['rms_improved']} / {summary['rms_regressed']} |",
f"| Full-record peak worse | {summary['peak_regressed']} |",
f"| Existing 1e-6FS peak passes H0 / H1 | {summary['baseline_passes']} / {summary['candidate_passes']} |",
f"| Lost passes | {len(s['lost_passes'])} |",
f"| Maximum RMS-error increase FS | {s['max_rms_increase_FS']:.17g} |",
f"| Maximum peak-error increase FS | {s['max_peak_increase_FS']:.17g} |",
f"| Nonsilent qualifying improvements (both RMS/peak >=1%, H0 RMS>1e-5) | {len(s['qualifying_improvements'])} |",
f"| Color0 negative controls exact / total | {sum(x['exact'] for x in s['negative_controls'])} / {len(s['negative_controls'])} |",'',
'The engineering screen independently fails its 1e-6FS per-record increase bounds and required meaningful improvement. Strict failure is preserved. Passing compatibility/goldens alone would not establish reference matching or release readiness.','',
'## Reproduction and retained evidence','',
'Run `"/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python" run.py` from a fresh copied experiment directory because frozen trials cannot be overwritten. `run.py` imports immutable `../shared/runner_gzip.py`; the original runner is untouched. `PRE-OUTPUT-FREEZE.json` hashes the outer run script, candidate and gzip runner and records the prospective protocol before execution. `trial/FROZEN-BEFORE.json` pins sources, full patch, protocol, records, helpers, SDK headers, runner and input/reference/goldens before native builds/output. `trial/BUILD.json` and both compile logs retain actual successful strict Clang commands and dylib hashes. Compiler flags disable fast math, implicit contraction and reassociation; only written `std::fma` calls fuse.','',
'`candidate.cpp`, `trial/H0.cpp`, `trial/H1.cpp`, `trial/H1.patch`, `trial/PROTOCOL.json`, `trial/RECORDS.json`, `trial/RESULTS.json` and `trial/SUMMARY.json` retain the exact tested source and metrics. `SCREENS.json` retains every regression, every negative control and both screen decisions. `OUTPUT-INDEX.json` maps all318 full native stereo float32 arrays in `trial/audio/{H0,H1}/000..158.npy.gz` to record IDs, compressed SHA256 and raw output SHA256. Read losslessly with `gzip.open` then `numpy.load`. All failures and full outputs are retained. No Git, original/shared source, device, installation or release mutation occurred.','',
'## Every record with an RMS or peak regression','',
'| Index | ID | RMS increase FS | Peak increase FS |','|---|---|---:|---:|']
for x in s['regressions']:lines.append(f"| {x['index']} | {x['id']} | {x['rms_increase_FS']:.17g} | {x['peak_increase_FS']:.17g} |")
(P/'REPORT.md').write_text('\n'.join(lines)+'\n')
print(json.dumps({'negative_exact':sum(x['exact'] for x in s['negative_controls']),'negative_total':len(s['negative_controls']),'output_arrays':len(index),'regression_records':len(s['regressions'])}))
