from pathlib import Path
import sys,json,hashlib,csv
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'shared'))
import runner_store as runner
base=(ROOT.parent/'shared/baseline.cpp').read_text()
candidate=base.replace('envelope = 0; thresholdState = 1.f;','envelope = 0; previousDetectorLevel = 0; thresholdState = 1.f;').replace('envelope+=(level>envelope?attack:release)*(level-envelope);','const double detectorLevel=.5*(previousDetectorLevel+level);\n                previousDetectorLevel=level;\n                envelope+=(detectorLevel>envelope?attack:release)*(detectorLevel-envelope);').replace('release = .001, envelope = 0;','release = .001, envelope = 0, previousDetectorLevel = 0;')
assert candidate!=base and candidate.count('previousDetectorLevel')==4
prior=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v10-2026-12-15/startup-planning')
protocol={'experiment':'13-detector-delay','hypothesis':'Two-tap arithmetic mean of current and previous linked peak detector levels drives unchanged attack/release follower; half-sample FIR detector scheduling.','candidate_count':1,'initial_state':0,'state_semantics':'Previous linked double level reset to zero on reset; updated every processed frame regardless of compressor gate; persists across callbacks and gates; invalid/missing I/O retains existing early-return behavior. No audio delay or added latency.','unchanged':'All controls, threshold, reduction, audio indexing, makeup, short wake and long idle helpers unchanged; 17 parameters and wrapper32 latency unchanged.','prior_review':{str(prior/n):runner.sha(prior/n) for n in ['RELEASE-CLOCK-REPORT.md','envelope_clock.py']},'prior_scope':'Prior v10 scalar previous-envelope clock is algebraically identical to originally assigned previous-level one-sample detector recurrence for fixed attack/release and zero initial state. That rejected constraint graph is not rerun as novel. This distinct bounded two-tap averaging graph uses both current and previous levels and tests half-sample detector integration with full actual native outputs.','selection':'All shared159 known records; complete raw stereo, startup/idle/automation/tails. No independent validation or fitting.','strict_gate':'Every-record RMS/peak nonregression; finite; all159 H0 goldens exact; no lost1e-6 peak pass; at least one RMS improvement.','engineering_gate':'Finite/exact baseline; no lost1e-6 pass; every RMS and peak error increase <=1e-6 FS; at least one nonsilent H0 RMS>1e-5 record improves BOTH RMS and peak >=1%; exact digital-silence controls.','outer_script_sha256':runner.sha(__file__),'candidate_sha256':hashlib.sha256(candidate.encode()).hexdigest(),'no_tuning':True}
r=runner.trial(ROOT/'trial',candidate,protocol)
rows=r['rows']; failures=[]; meaningful=[]; controls=[]
with (ROOT/'trial/METRICS-INDEX.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['index','id','H0_audio','H1_audio','rms_H0','rms_H1','peak_H0','peak_H1','strict_failure'])
 for x in rows:
  b,c=[x['models'][k]['full'] for k in ['H0','H1']]
  w.writerow([x['index'],x['id'],f"audio/H0/{x['index']:03d}.npy.gz",f"audio/H1/{x['index']:03d}.npy.gz",b['rms_FS'],c['rms_FS'],b['peak_FS'],c['peak_FS'],not x['nonregression']])
  if not x['nonregression']:failures.append(x)
  if not x['silence'] and b['rms_FS']>1e-5 and c['rms_FS']<=.99*b['rms_FS'] and c['peak_FS']<=.99*b['peak_FS']:meaningful.append(x['index'])
  if x['silence']:controls.append({'index':x['index'],'exact_H0_H1':x['models']['H0']['raw_sha256']==x['models']['H1']['raw_sha256']})
runner.dump(ROOT/'trial/ALL-REGRESSIONS.json',failures)
engineering=all(x['models']['H1']['full'][k]-x['models']['H0']['full'][k]<=1e-6 for x in rows for k in ['rms_FS','peak_FS']) and all(not x['models']['H0']['full']['pass_1e_6'] or x['models']['H1']['full']['pass_1e_6'] for x in rows) and bool(meaningful) and all(x['exact_H0_H1'] for x in controls)
runner.dump(ROOT/'trial/ENGINEERING-SCREEN.json',{'pass':engineering,'meaningful_indices':meaningful,'silence_controls':controls,'strict_failures':len(failures),'max_rms_increase_FS':max(x['models']['H1']['full']['rms_FS']-x['models']['H0']['full']['rms_FS'] for x in rows),'max_peak_increase_FS':max(x['models']['H1']['full']['peak_FS']-x['models']['H0']['full']['peak_FS'] for x in rows)})
print('ENGINEERING',engineering,'FAILURES',len(failures),flush=True)
