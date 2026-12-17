from pathlib import Path
import sys,json,gzip,hashlib
import numpy as np
from scipy.io import wavfile
O=Path(__file__).resolve().parent;sys.path.insert(0,str(O.parent.parent/'shared'));import runner_store as R
for f in ['FROZEN-BEFORE.json','PREDICTIONS-BEFORE-REFERENCE.json']:
 for p,h in json.loads((O/f).read_text())['files'].items():assert R.sha(p)==h,p
for run in json.loads((O/'REFERENCE-PROVENANCE.json').read_text()):
 for p,h in run['files'].items():assert R.sha(p)==h,p
res=json.loads((O/'RESULTS.json').read_text());records=json.loads((O/'RECORDS.json').read_text());rows=res['rows'];s=res['summary'];maxinc=[0.,0.];engfail=[];lost=[]
for r,row in zip(records,rows):
 ref=wavfile.read(r['reference'])[1]
 for label in ['H0','H1']:
  with gzip.open(O/'native'/label/f"{r['index']:03d}.npy.gz",'rb') as f:y=np.load(f,allow_pickle=False)
  assert np.isfinite(y).all() and R.metric(y,ref)==row['models'][label]
 b,c=[row['models'][k] for k in ['H0','H1']];di=c['rms_FS']-b['rms_FS'];dp=c['peak_FS']-b['peak_FS'];maxinc=[max(maxinc[0],di),max(maxinc[1],dp)]
 if not row['engineering_increases_ok']:engfail.append(row['index'])
 if row['lost_pass']:lost.append(row['index'])
R.dump(O/'AUDIT.json',{'all_source_and_predictions_freezes_reverified':True,'all_reference_provenance_hashes_reverified':True,'all70_arrays_reloaded_finite_and_rescored':True,'lost_pass_indices':lost,'engineering_increase_failure_indices':engfail,'max_rms_error_increase_FS':maxinc[0],'max_peak_error_increase_FS':maxinc[1]})
lines=['# Fixed log-rate HP candidate: fresh validation fails both screens','',
'The exact previously selected source was tested on35 genuinely new licensed-reference recordings without fitting or tuning. Both the strict nonregression gate and round3 engineering screen fail. Ten records improve RMS; fifteen regress RMS and peak. All ten48/96kHz anchor controls are word-identical. Baseline/candidate peak<=1e-6FS passes remain2/35; zero lost passes. All70 native arrays and35 reference arrays are finite. Fresh source compilation reproduces the original selected H0/H1 compiled implementations word-exact on every new input.','',
f'Maximum RMS reference-error increase is {maxinc[0]:.17g}FS; maximum peak increase is {maxinc[1]:.17g}FS. Engineering increase failures are indices{engfail}. Meaningful improvement indices are{s["meaningful_indices"]}; these isolated improvements do not override the failures. No tuning followed fresh output.','',
'One new deterministic stereo probe per rate uses seed202612170903+rate: independent channel phases, seven low-to-high tone frequencies, seeded noise, asymmetric decaying transients, a quiet amplitude region,13.7ms initial digital silence, and a zero tail after1.03s. Length is int(1.15*rate)+139frames. Rates46/64/72/88.2/92kHz test interpolation, and48/96kHz are negative controls. Each rate tests static F0C0,F50C0,F0C25,F50C25, plus a C0 case with three Fatness/Gain events at non-block boundaries. Block128; public host/native bridge split events at the exact frame. All primary comparisons retain full raw stereo with no normalization, fitting, alignment or trimming.','',
'`FROZEN-BEFORE.json` hashes this run\'s sources, input WAVs, protocol, plans and outer script before any predictions or reference acquisition. `PREDICTIONS-BEFORE-REFERENCE.json` hashes all70 native H0/H1 predictions and compiled binaries before the first reference call. The unmodified fixed candidate source equals `../trial/H1.cpp`; baseline equals current c655. Native predictions were freshly compiled and compared against original selection binaries before references. Sources/protocol were never changed after seeing output.','',
'Licensed reference acquisition used only public offlinehost audio/parameters. `REFERENCE-PROVENANCE.json` retains each exact command, return code and output hashes. Every manifest confirms warmup_cycles=0 and latency_compensation=false. All source/prediction/reference hashes were reverified, and saved arrays were independently reloaded and rescored (`AUDIT.json`).','',
'|Index|Rate/case|H0 RMS FS|H1 RMS FS|H0 peak FS|H1 peak FS|Strict nonregression|','|---:|---|---:|---:|---:|---:|---|']
for r in rows:
 b,c=[r['models'][k] for k in ['H0','H1']];lines.append(f'|{r["index"]}|{r["id"]}|{b["rms_FS"]:.12g}|{c["rms_FS"]:.12g}|{b["peak_FS"]:.12g}|{c["peak_FS"]:.12g}|{r["strict_nonregression"]}|')
lines.extend(['','`RESULTS.json` retains every record, complete raw metrics and gate predicates. `ALL-FAILURES.json` preserves every failing row. `ARRAY-INDEX.json` maps full H0/H1 gzip numpy arrays and raw hashes; original fresh input and reference WAVs are retained. `BUILD.json` and build logs preserve strict compile commands/binary hashes. `PROTOCOL.json` declares both gates prospectively.','',
'Reproduce only in a new owned folder with the recorded environment\'s Python and `run.py`; the existing frozen validation must not be overwritten. `report.py` verifies saved evidence and regenerates this report.','',
'The earlier175 known selection results remain valid as selection evidence, but their passing screens do not generalize to these fresh rates/signals. This fresh failure rejects general promotion of the fixed law. No wrapper/MPC/CPU checks or release actions were attempted. All evidence remains, and no product/shared/Git/device/installation sources were changed. The request to add experiment10 predictions arrived after reference acquisition completed; no experiment10 output was retroactively labeled independent validation.'])
(O/'REPORT.md').write_text('\n'.join(lines)+'\n')
print(json.dumps({'summary':s,'audit':json.loads((O/'AUDIT.json').read_text())}))
