from pathlib import Path
import sys,json,hashlib
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'shared'))
import runner_store as r
base=(ROOT.parent/'shared/baseline.cpp').read_text()
candidate=base
replacements=[
('        makeupDbState = 1;', '        makeupDbState = 1; makeupAmpState = fatstackMath::decibels(1.f);'),
('        const float targetMakeupDb=1.f+39.f*static_cast<float>(fatness);', '        const float targetMakeupDb=1.f+39.f*static_cast<float>(fatness);\n        const float targetMakeupAmp=fatstackMath::decibels(targetMakeupDb);'),
('            if(compWasAsleep && compAwake) {', '            if(compWasAsleep && compAwake) {\n                makeupAmpState=compExpired ? targetMakeupAmp : replayShortWake(fatstackMath::decibels(1.f),targetMakeupAmp,controlDecay,compQuiet);'),
('                makeupDbState=smoothFloat(makeupDbState,targetMakeupDb,controlDecay);', '                makeupDbState=smoothFloat(makeupDbState,targetMakeupDb,controlDecay);\n                makeupAmpState=smoothFloat(makeupAmpState,targetMakeupAmp,controlDecay);'),
('                p[n].rawMakeup=fatstackMath::decibels(makeupDbState);', '                p[n].rawMakeup=makeupAmpState;'),
('makeupDbState = 1, controlDecay', 'makeupDbState = 1, makeupAmpState = fatstackMath::decibels(1.f), controlDecay')]
for old,new in replacements:
 assert candidate.count(old)==1,old
 candidate=candidate.replace(old,new)
assert candidate!=base
protocol={'mechanism':'Compressor makeup Float state in linear amplitude: seed fastdecibels(1.f), target fastdecibels(1.f+39.f*fatness), same smoothFloat FMA/stagnation recurrence and decay. rawMakeup=ampstate, fatGain=ampstate/double(fastdecibels(1.f)). Own compressor compQuiet/compExpired governs wake: expired snap target, short wake exact replayShortWake(seed,target,decay,compQuiet). Original dB makeup state and bundled helpers retained unchanged to preserve threshold replay exactly; original per-sample update clock preserved.',
'fit':'None; one fixed candidate, no tuning.',
'prior_scope':'Round1/2 tables reviewed. Round1/08 tested Color power gain after identifying a prior Color amplitude smoother; neither concerns compressor makeup. Older research_sample_threshold.py and research_sample_gain.py retain absolute-dB makeup recurrence; research_dynamics_v5.py uses settled fastdecibels makeup. No exact makeup linear-amplitude recurrence found in reviewed prior sources. This explicitly tests a new coordinate under unchanged timing and target words.',
'data':'Known shared159 selection/regression only; no fresh reference acquisition or independent validation.',
'strict':'Every full raw stereo RMS and peak error must not increase; all finite; all 159 H0 goldens exact; no lost 1e-6 peak pass; at least one RMS improvement.',
'engineering':'All finite and H0 exact; no lost 1e-6 pass; every RMS/peak error increase <=1e-6FS; at least one nonsilent record with H0 RMS>1e-5FS improves BOTH RMS and peak by >=1%; exact F0 controls preserved.',
'negative_controls':'All records with initial Fatness==0 and all event Fatness values remaining zero must be byte-identical H0/H1; silence also exact.',
'preserved':'17 parameters, IDs/ranges/UI/presets/default1x/wrapper32 latency; threshold and all old replay helpers, compressor gates, fixed44100 timing, stereo detector, limiter, input gain, HP, Color unchanged.'}
(ROOT/'CANDIDATE.cpp').write_text(candidate)
(ROOT/'PROTOCOL.json').write_text(json.dumps(protocol,indent=2)+'\n')
files=[Path(__file__).resolve(),ROOT/'CANDIDATE.cpp',ROOT/'PROTOCOL.json']
(ROOT/'OUTER-FROZEN-BEFORE.json').write_text(json.dumps({'before_candidate_execution':True,'files':{str(p):r.sha(p) for p in files}},indent=2)+'\n')
result=r.trial(ROOT/'trial',candidate,protocol)
rows=result['rows']
records=r.datasets()
f0=[]
for i,rec in enumerate(records):
 f=rec['case']['parameters']['Fatness']; zero=f==0
 for event in rec['case'].get('events',[]):
  f=event['parameters'].get('Fatness',f);zero=zero and f==0
 if zero:f0.append(i)
fail=[];eng=[];meaningful=[];controls=[]
for row in rows:
 b,c=[row['models'][k]['full'] for k in ('H0','H1')]
 d={key:c[key]-b[key] for key in ('rms_FS','peak_FS')}
 if not row['nonregression']:fail.append({'index':row['index'],'id':row['id'],'H0':b,'H1':c,'increase':d})
 if max(d.values())>1e-6 or b['pass_1e_6'] and not c['pass_1e_6']:eng.append({'index':row['index'],'id':row['id'],'increase':d})
 if not row['silence'] and b['rms_FS']>1e-5 and c['rms_FS']<=.99*b['rms_FS'] and c['peak_FS']<=.99*b['peak_FS']:meaningful.append(row['id'])
 if (row['silence'] or row['index'] in f0) and row['models']['H0']['raw_sha256']!=row['models']['H1']['raw_sha256']:controls.append(row['id'])
screen={'strict_pass':result['all_finite'] and result['baseline_goldens_exact']==159 and not controls and not fail and any(row['models']['H1']['full']['rms_FS']<row['models']['H0']['full']['rms_FS'] for row in rows),'engineering_pass':result['all_finite'] and result['baseline_goldens_exact']==159 and not eng and bool(meaningful) and not controls,'all_finite':result['all_finite'],'baseline_goldens_exact':result['baseline_goldens_exact'],'strict_failed_records':len(fail),'engineering_failed_records':len(eng),'meaningful_both_1pct':meaningful,'exact_control_failures':controls,'F0_control_records':len(f0),'max_rms_increase':max(v['models']['H1']['full']['rms_FS']-v['models']['H0']['full']['rms_FS'] for v in rows),'max_peak_increase':max(v['models']['H1']['full']['peak_FS']-v['models']['H0']['full']['peak_FS'] for v in rows)}
r.dump(ROOT/'SCREENS.json',screen);r.dump(ROOT/'ALL-STRICT-FAILURES.json',fail);r.dump(ROOT/'ALL-ENGINEERING-FAILURES.json',eng)
for p,h in json.loads((ROOT/'OUTER-FROZEN-BEFORE.json').read_text())['files'].items():assert r.sha(p)==h
print(json.dumps(screen),flush=True)
