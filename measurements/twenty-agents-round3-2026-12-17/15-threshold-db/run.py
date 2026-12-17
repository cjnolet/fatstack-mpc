from pathlib import Path
import sys,json,hashlib
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'shared'))
import runner_store as r
base=(ROOT.parent/'shared/baseline.cpp').read_text()
candidate=base
changes={
 'envelope = 0; thresholdState = 1.f;':'envelope = 0; thresholdState = 1.f; thresholdDbState = 0.f;',
 'const float targetThreshold=static_cast<float>(db(-34*fatness));':'const float targetThreshold=static_cast<float>(db(-34*fatness));\n        const float targetThresholdDb=static_cast<float>(-34*fatness);',
 'if(compExpired) {makeupDbState=targetMakeupDb;thresholdState=targetThreshold;}':'if(compExpired) {makeupDbState=targetMakeupDb;thresholdState=targetThreshold;thresholdDbState=targetThresholdDb;}',
 'makeupDbState=pair.first;thresholdState=pair.second;':'makeupDbState=pair.first;thresholdState=pair.second;\n                    thresholdDbState=replayShortWake(0.f,targetThresholdDb,controlDecay,compQuiet);',
 'thresholdState=smoothFloat(thresholdState,targetThreshold,controlDecay);':'thresholdState=smoothFloat(thresholdState,targetThreshold,controlDecay);\n                thresholdDbState=smoothFloat(thresholdDbState,targetThresholdDb,controlDecay);',
 'p[n].threshold=thresholdState;':'p[n].threshold=thresholdDbState==0.f?1.f:fatstackMath::decibels(thresholdDbState);',
 'float thresholdState = 1;':'float thresholdState = 1;\n    float thresholdDbState = 0;'
}
for old,new in changes.items():
 assert candidate.count(old)==1,old
 candidate=candidate.replace(old,new)
assert candidate!=base
protocol={'mechanism':'Threshold smoothing in decibels: targetDb=float(-34*fatness), Float-FMA smoothFloat from reset0; emitted threshold is current public decibels(stateDb), with exact 1.f when stateDb==0. Original linear threshold still executes only to leave makeup replay unchanged. New coordinate replays exact smoothFloat seed0 for own compQuiet on short wake, and snaps to dB target on own expired wake before normal sample stepping. No normalization moved across envelope.',
 'fit':'None; one fixed candidate, no tuning.',
 'prior_scope':'Round1 normalized Fatness decode changes parameter decoding; round2 normalized detector changes detector before envelope. Old sample startup threshold_predict mode1 smooths Fatness, converts with standard pow then ALSO smooths linear threshold; v8 dynamics-isolation compares standard/public target laws times four LINEAR smoother graphs. Related prior work, not this isolated dB-threshold state and public decode with unchanged makeup/envelope.',
 'data':'Known shared159 selection/regression; no fresh reference acquisitions or independent validation.',
 'strict':'Every full raw stereo RMS and peak error must not increase; all finite; all159 H0 goldens exact; no lost1e-6 peak pass; at least one RMS improvement.',
 'engineering':'All finite and H0 exact; no lost1e-6 pass; every RMS/peak error increase <=1e-6FS; at least one nonsilent record with H0 RMS>1e-5FS improves BOTH RMS and peak by >=1%.',
 'negative_controls':'All silence and all records with initial Fatness0 and every event Fatness absent or0 must remain byte exact H0/H1.',
 'preserved':'17 parameters, IDs/ranges/UI/presets/default1x/wrapper32 latency; makeup, knee, envelope, stereo linking, fixed timing, all original gates/replay helpers and other math unchanged.'}
(ROOT/'CANDIDATE.cpp').write_text(candidate)
(ROOT/'PROTOCOL.json').write_text(json.dumps(protocol,indent=2)+'\n')
files=[Path(__file__).resolve(),ROOT/'CANDIDATE.cpp',ROOT/'PROTOCOL.json']
(ROOT/'OUTER-FROZEN-BEFORE.json').write_text(json.dumps({'before_candidate_execution':True,'files':{str(p):r.sha(p) for p in files}},indent=2)+'\n')
result=r.trial(ROOT/'trial',candidate,protocol)
rows=result['rows']
fail=[];eng=[];meaningful=[];controls=[]
for row in rows:
 b,c=[row['models'][k]['full'] for k in ('H0','H1')]
 d={key:c[key]-b[key] for key in ('rms_FS','peak_FS')}
 if not row['nonregression']:fail.append({'index':row['index'],'id':row['id'],'H0':b,'H1':c,'increase':d})
 if max(d.values())>1e-6 or b['pass_1e_6'] and not c['pass_1e_6']:eng.append({'index':row['index'],'id':row['id'],'increase':d})
 if not row['silence'] and b['rms_FS']>1e-5 and c['rms_FS']<=.99*b['rms_FS'] and c['peak_FS']<=.99*b['peak_FS']:meaningful.append(row['id'])
 case=r.datasets()[row['index']]['case']
 is_f0=case['parameters']['Fatness']==0 and all(e['parameters'].get('Fatness',0)==0 for e in case.get('events',[]))
 if (row['silence'] or is_f0) and row['models']['H0']['raw_sha256']!=row['models']['H1']['raw_sha256']:controls.append(row['id'])
screen={'strict_pass':not fail and any(row['models']['H1']['full']['rms_FS']<row['models']['H0']['full']['rms_FS'] for row in rows),'engineering_pass':not eng and bool(meaningful) and not controls,'all_finite':result['all_finite'],'baseline_goldens_exact':result['baseline_goldens_exact'],'strict_failed_records':len(fail),'engineering_failed_records':len(eng),'meaningful_both_1pct':meaningful,'silence_control_failures':controls,'max_rms_increase':max(v['models']['H1']['full']['rms_FS']-v['models']['H0']['full']['rms_FS'] for v in rows),'max_peak_increase':max(v['models']['H1']['full']['peak_FS']-v['models']['H0']['full']['peak_FS'] for v in rows)}
r.dump(ROOT/'SCREENS.json',screen);r.dump(ROOT/'ALL-STRICT-FAILURES.json',fail);r.dump(ROOT/'ALL-ENGINEERING-FAILURES.json',eng)
for p,h in json.loads((ROOT/'OUTER-FROZEN-BEFORE.json').read_text())['files'].items():assert r.sha(p)==h
print(json.dumps(screen),flush=True)
