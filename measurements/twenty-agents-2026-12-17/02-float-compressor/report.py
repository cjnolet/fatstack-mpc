from pathlib import Path
import hashlib,json,numpy as np
O=Path(__file__).resolve().parent
r=json.loads((O/'RESULTS.json').read_text())['rows'];records=json.loads((O/'RECORDS.json').read_text());s=json.loads((O/'SUMMARY.json').read_text())
subset=[a for a,b in zip(r,records) if b['H0_case']['parameters']['Color']==0 and all(e['parameters'].get('Color',0)==0 for e in b['H0_case'].get('events',[]))]
d={'records':len(subset),'rms_improved':sum(a['metrics']['H1']['rms_FS']<a['metrics']['H0']['rms_FS'] for a in subset),'rms_regressed':sum(a['rms_regressed'] for a in subset),'peak_regressed':sum(a['peak_regressed'] for a in subset),'passes_1e_6':{l:sum(a['metrics'][l]['pass_1e_6'] for a in subset) for l in ['H0','H1']},'ids':[a['id'] for a in subset]}
(O/'C0-DESCRIPTIVE.json').write_text(json.dumps(d,indent=2)+'\n')
reg=[a for a in r if a['rms_regressed'] or a['peak_regressed']]
maxr=max(r,key=lambda a:a['metrics']['H1']['rms_FS']-a['metrics']['H0']['rms_FS']);maxp=max(r,key=lambda a:a['metrics']['H1']['max_FS']-a['metrics']['H0']['max_FS'])
text=f'''# Isolated compressor Float32 audio realization

Decision: **reject under the frozen strict nonregression gate**. This is one private current-main candidate and a completed bounded computational trial; no product change or promotion.

The candidate changes only the identified-rate awake compressor audio realization: cast the incoming sample to Float32, round the reduction multiply to Float32, then round the raw makeup multiply to Float32. Detector level, envelope, ratio/reduction calculation, controls, filters and limiter are unchanged. The same identifiedHpPair guard as the independently supported H2 path is retained. The main collapsed double expression remains the fallback. Ordinary finite recordings use direct Float32 casts; unlike the H2 helper this trial does not add extreme-range saturation, so it does not establish extreme-input behavior.

The baseline is the actual current-main source SHA-256 `bebedec73e662b133d753cf9fd158788d7734a311f5c66e1614b392fe77102dd`. Both baseline and candidate were compiled privately with clang++ -O3, fast math disabled and contraction off, using the existing desktop parameter bridge. All **114/114 baseline outputs reproduced the current-main goldens word-exactly**. Parameters use the prior H1_case settings already mapped to current-main physical Gain. This is known-data selection, not unseen or actual VST3 validation.

Complete original stereo recordings were scored without gain fitting, alignment, trimming or normalization. All outputs were finite. RMS improved on **64** records and regressed on **32**; peak regressed on **16**; **18** complete recordings stayed word-exact. {len(reg)} records regressed on at least one primary measure. The complete-record 1e-6 FS pass count stayed **46 -> 46**.

The largest RMS increase was {maxr['metrics']['H1']['rms_FS']-maxr['metrics']['H0']['rms_FS']:.12g} FS on `{maxr['id']}`. The largest peak increase was {maxp['metrics']['H1']['max_FS']-maxp['metrics']['H0']['max_FS']:.12g} FS on `{maxp['id']}`. Small regressions remain failures under the frozen gate.

A descriptive Color-zero subset contains {d['records']} records: RMS improved {d['rms_improved']}, regressed {d['rms_regressed']}, and peak regressed {d['peak_regressed']}; passes {d['passes_1e_6']['H0']} -> {d['passes_1e_6']['H1']}. This subset was derived after scoring from declared controls and is not a new acceptance gate.

`FROZEN-BEFORE.json` hashes source, candidate patch, protocol, records, inputs, references and baseline goldens before compilation or outputs. `BUILD.json` records commands and library hashes. `RESULTS.json` retains every record's full raw RMS/max/pass result and output hashes; `SUMMARY.json` retains every regression with baseline and candidate metrics. `audio/H0` and `audio/H1` contain all 228 complete Float32 stereo output arrays. `H0.cpp`, `H1.cpp` and `H1.patch` are the private source artifacts.

Execution note: an initial render invocation had an accidentally short one-second tool timeout and was terminated. The unchanged frozen candidate was rerun to completion, writing all arrays and results. No alternate candidate or fit was tested.

No proprietary inspection, sealed/reserved data, source-tree write, Git mutation, device action, installation, or frozen-artifact modification occurred. The reference matching policy in the H2 source tree was read before preparation.
'''
(O/'REPORT.md').write_text(text)
manifest={}
for p in O.rglob('*'):
 if p.is_file() and p.name!='MANIFEST.json':manifest[str(p.relative_to(O))]=hashlib.sha256(p.read_bytes()).hexdigest()
assert len(list((O/'audio').rglob('*.npy')))==228
(O/'MANIFEST.json').write_text(json.dumps({'files':manifest,'complete_output_arrays':228,'all_baseline_goldens_word_exact':True},indent=2)+'\n')
print(json.dumps(d,indent=2));print('union regressions',len(reg));print('max RMS increase',maxr['metrics']['H1']['rms_FS']-maxr['metrics']['H0']['rms_FS'])
