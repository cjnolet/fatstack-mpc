from pathlib import Path
import sys,json,hashlib
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'shared'))
import runner
O=Path(__file__).resolve().parent
base=(ROOT/'shared/baseline.cpp').read_text()
candidate=base
for old,new,count in [
 ('kneeState = .9f','headroomState = .1f',2),
 ('const float targetKnee=.9f+.1f*static_cast<float>(color);','const float targetHeadroom=.1f*(1.f-static_cast<float>(color));',1),
 ('kneeState=smoothFloat(kneeState,targetKnee,controlDecay);','headroomState=smoothFloat(headroomState,targetHeadroom,controlDecay);',1),
 ('p[n].knee=kneeState;','p[n].knee=1.f-headroomState;',1),
]:
 assert candidate.count(old)==count,(old,candidate.count(old))
 candidate=candidate.replace(old,new)
protocol={
 'experiment':'03-knee-headroom',
 'mechanism':'Float headroom h=1-knee, target=.1f*(1.f-float(color)), initial h=.1f. Existing smoothFloat FMA decay and stagnation snap; reconstruct knee=1.f-h. Same real arithmetic law, altered finite trajectory. All limiter audio/shaping, other controls, short/long idle helpers unchanged.',
 'prior_scope':['Round1 15 normalized Color decode changes only public parameter decoding, no knee coordinate change.','Round1 05 limiter boundaries changes audio Float boundaries, preserving double table and knee controls.','Round2 08 rational-knee changes tanh shape only and explicitly preserves knee smoothing.','Earlier sample-accuracy dynamics-v3 established baseline normalized-knee FMA/snap; this is a prospective alternative coordinate, not a new discovery of the baseline.','Searched prior measurement/parallel/round1/round2 code and patches for headroomState, kneeHeadroom, 1.f-knee and headroom smoothing; no exact duplicate found.'],
 'selection':'Shared159 known selection/regression records; complete raw stereo including startup/silence/events/tails. No fitting, trimming, alignment, gain normalization, reserved data or new reference acquisition.',
 'strict_gate':'All159 baseline goldens exact, all finite, every full raw RMS and peak error nonregression; no lost 1e-6FS peak pass, at least one improvement.',
 'engineering_gate':'All159 baseline goldens exact, all finite, no lost 1e-6FS peak pass; every record RMS and peak error increase <=1e-6FS; at least one non-silent record with H0 RMS>1e-5FS improves BOTH RMS and peak >=1%. No assigned exact negative-control subspace: Float subtraction changes rounded .9 at Color0 too; all silent/nonlimiting cases reported descriptively.',
 'no_retuning':True,
 'script_sha256':runner.sha(__file__),
}
runner.dump(O/'PROTOCOL-FROZEN.json',protocol)
(O/'candidate.cpp').write_text(candidate)
runner.dump(O/'OUTER-FROZEN-BEFORE.json',{'before_candidate_execution':True,'files':{str(p):runner.sha(p) for p in [Path(__file__),O/'PROTOCOL-FROZEN.json',O/'candidate.cpp',ROOT/'shared/runner.py']}})
result=runner.trial(O/'trial',candidate,protocol)
rows=result['rows']; failures=[]; meaningful=[]
for r in rows:
 b=r['models']['H0']['full'];c=r['models']['H1']['full']
 d={k:c[k]-b[k] for k in ['rms_FS','peak_FS']}
 r['delta']=d
 if not r['nonregression']:failures.append(r)
 if not r['silence'] and b['rms_FS']>1e-5 and c['rms_FS']<=.99*b['rms_FS'] and c['peak_FS']<=.99*b['peak_FS']:meaningful.append(r['id'])
eng_fail=[r for r in rows if max(r['delta'].values())>1e-6 or (r['models']['H0']['full']['pass_1e_6'] and not r['models']['H1']['full']['pass_1e_6'])]
screen={'strict_pass':result['decision']=='PROMISING_SELECTION_ONLY','engineering_pass':result['all_finite'] and result['baseline_goldens_exact']==159 and not eng_fail and bool(meaningful),'strict_failure_count':len(failures),'engineering_failure_count':len(eng_fail),'meaningful_improvement_ids':meaningful,'maximum_error_increases':{k:max(r['delta'][k] for r in rows) for k in ['rms_FS','peak_FS']},'lost_pass_ids':[r['id'] for r in rows if r['models']['H0']['full']['pass_1e_6'] and not r['models']['H1']['full']['pass_1e_6']]}
runner.dump(O/'GATES.json',screen);runner.dump(O/'ALL-REGRESSIONS.json',failures);runner.dump(O/'ENGINEERING-REGRESSIONS.json',eng_fail)
print(json.dumps(screen),flush=True)
