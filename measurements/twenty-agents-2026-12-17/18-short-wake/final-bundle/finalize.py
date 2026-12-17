from pathlib import Path
import sys,json,hashlib
import numpy as np
from scipy.io import wavfile
O=Path(__file__).resolve().parent;R=O.parent;sys.path.insert(0,str(R.parent/'shared'));import runner
rows=[]
for cohort in ['existing165','fresh18','broad558']:
 if cohort=='existing165':
  for r in json.loads((O/'trial/RESULTS.json').read_text())['rows']:rows.append({'cohort':cohort,**r})
 else:
  records=json.loads((R/('fresh' if cohort=='fresh18' else 'validation')/'RECORDS.json').read_text())
  for i,r in enumerate(records):
   sr,ref=wavfile.read(r['reference']);y=np.load(O/cohort/f'{i:03d}.npy')
   if cohort=='fresh18':baseline=wavfile.read(R/'fresh/audio/H0'/f'{i:02d}.wav')[1]
   else:baseline=np.load(R/'validation/audio/H0'/f'{i:03d}.npy')
   a,b=runner.metric(baseline,ref),runner.metric(y,ref);rows.append({'cohort':cohort,'index':i,'id':r['id'],'models':{'H0':{'full':a},'H1':{'full':b}},'nonregression':b['peak_FS']<=a['peak_FS'] and b['rms_FS']<=a['rms_FS'] and (not a['pass_1e_6'] or b['pass_1e_6'])})
runner.dump(O/'FULLRAW-RESULTS.json',{'source_sha256':runner.sha(O/'candidate.cpp'),'records':len(rows),'all_nonregression':all(r['nonregression'] for r in rows),'rms_improved':sum(r['models']['H1']['full']['rms_FS']<r['models']['H0']['full']['rms_FS'] for r in rows),'peak_improved':sum(r['models']['H1']['full']['peak_FS']<r['models']['H0']['full']['peak_FS'] for r in rows),'passes':{label:sum(r['models'][label]['full']['pass_1e_6'] for r in rows) for label in ['H0','H1']},'rows':rows})
for file in ['FROZEN-BEFORE.json','COMPILER-CORRECTION-FROZEN.json','CPU-CHECKED-FROZEN.json']:
 for p,h in json.loads((O/file).read_text())['files'].items():assert runner.sha(p)==h,p
cpu=json.loads((O/'cpu/RESULTS.json').read_text());summary={'source_sha256':runner.sha(O/'candidate.cpp'),'decision':'PASS_FIXED_AUDIO_PARITY_AND_LIMITED_NATIVE_TIMING_DIAGNOSTIC','native_complete_recordings_wordexact_to_scalar':741,'construction_bundle_pair_cases':8000,'construction_owncounter_compositions':32000,'cpu_callback_arrays_wordexact_to_scalar':350,'nominal_deadline_passes':sum(r['candidate_deadline_pass'] for r in cpu['summary']),'nominal_deadline_conditions':25,'raw_abi_or_wrapper_or_hardware_guarantee':False,'minimum_sampled_deadline_margin_percent':min(100*(1-r['maximum_ns']['H1']/r['deadline_ns']) for r in cpu['summary']),'no_fourth_variant':True}
runner.dump(O/'SUMMARY.json',summary)
with (R/'REPORT.md').open('a') as f:f.write('''

## Final separately authorized bundle/paired successor

This later bounded followup supersedes the b4 checkpoint's stopping statement without altering either earlier failure set. Final third source c655edd3a7a0c4687ef8408e7b8e6c51e4543b8b76605ec5af94f9e021452be6 is in final-bundle/candidate.cpp. Existing BatchReplay/BundleReplay plus existing hybrid replayPair/certificate were copied verbatim and inlined alongside Integer/Distance. No other audio arithmetic changed. At Gain's actual shortwake it optionally computes a local bundle partial only if compressor independently remains asleep with the same captured prior quiet count. The cached compressor partial is consumed only inside compressor's own actual asleep→awake, nonexpired branch with equal captured counts and consumed<=quiet. Unequal histories use existing paired compressor replay for its own count; no wake discards local partial at chunk end. No cache survives a chunk/target change. No per-rate/prefix switches, tolerance fallback, approximations or caps.

Final source/protocol/helpers/checker/execution-helper snapshots were hash-frozen before successful construction/audio/timing. First construction compile failed because FastApproxMath.h search path was omitted; its log is retained as construction-compile-attempt1.log. A separately prospectively frozen continuation added only the previously frozen header directory to compiler include flags; source and hypothesis unchanged. Compiler-correction manifest preserves that sequence. Original frozen cpu.py needed stronger execution ordering: independent review14 requested all350callback arrays be checked before deadline statistics. cpu_checked.py was separately hash-frozen before any final-successor timing and actually enforces this ordering. Earlier cpu.py remains unchanged. This closes the final-successor helper-snapshot gap; the earlier fresh helper provenance limitation remains stated above.

Construction passed8000random bundle+pair cases and32000own-counter compositions: signedzero/nondefaulttargets, zero/short/longsteps, equal/unequal/zero compressor quiet, absent partial. This tests exact composition and guards; it does not independently instrument every end-to-end discard/later-target lifecycle. Full741recordings(165initial+18fresh+558broad) then matched scalar words exactly BEFORE timing. Every fullraw reference metric was recomputed for final source and retained in final-bundle/FULLRAW-RESULTS.json; all741nonregress,25RMS improvements,12peak improvements,147→148passes at1e-6. Source index mapping for165 is trial/RECORDS.json; final fresh18/broad558 arrays use corresponding earlier fresh/validation RECORDS.json indices; PARITY-BEFORE-TIMING.json records every mapping and word gate. All native arrays retained.

Final directprocess B32 CPU diagnostic passed25/25sampled nominal deadline conditions,7repeats each, with all350callback arrays exact to scalar BEFORE any deadline metrics. Failures remain7/25for scalar709d and3/25for b4; none discarded. Final384k maxima: prefix30720=81500ns,96000=69292ns,288000=77625ns versus83333ns deadline. Minimum observed margin2.2% is slim and establishes no scheduling robustness. No half-headroom gate was declared or claimed. This is native directprocess timing only, not actual SDK ABI/wrapper/MPC hardware safety. All timings/outputs remain in final-bundle/cpu/. The parent delegated separate actual-native-plugin followup to agent17; that work is outside this report. No fourth candidate attempted, no product/Git/device writes, no promotion here.

Reproduce final source/gates using final_bundle.py followed by final_bundle_resume.py in a fresh output directory (the first compile intentionally demonstrates retained missing include path), then final-bundle/prepare_cpu_checked.py and cpu_checked.py. All compiler commands, source/helper hashes, correction/provenance manifests and final summaries retained. Independent source/protocol review is owned by agent14 and linked by coordinator.
''')
print(json.dumps(summary))
