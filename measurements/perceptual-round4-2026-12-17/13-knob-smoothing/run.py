from pathlib import Path
import sys,json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'shared'))
import runner_store as runner
import perceptual

base=(HERE.parent/'shared/baseline.cpp').read_text()
prior=HERE.parent.parent/'fatstack-twenty-round3-20261217/02-color-knob-smoothing'
c=base.replace('colorFrequencyState = 40;', 'colorFrequencyState = 40; colorKnobState = 0;')
c=c.replace('float inputGainState = 0, colorFrequencyState = 40,', 'float colorKnobState = 0;\n    float inputGainState = 0, colorFrequencyState = 40,')
old='colorFrequencyState=smoothFloat(colorFrequencyState,static_cast<float>(targetFrequency),controlDecay);'
new='colorKnobState=smoothFloat(colorKnobState,static_cast<float>(color),controlDecay);\n                colorFrequencyState=static_cast<float>(colorFrequency(colorKnobState));'
assert c.count(old)==1
c=c.replace(old,new)
assert c==(prior/'candidate.cpp').read_text(), 'Fixed graph must reproduce earlier candidate exactly'
protocol={
 'mechanism':'Zero-initialized Float normalized Color state; original smoothFloat FMA, stagnation snap and controlDecay. Map state through unchanged colorFrequency to Float Hz. Independent original 8*Color dB gain target/smoother unchanged. Existing coefficient ramp/clock, activation/shortwake, all other DSP unchanged.',
 'deliberate_reevaluation':'Exact round3/02 candidate, previously rejected: RMS improves7/regresses70; peak regresses56;72 strict failures. Earlier rejection preserved. Not novel.',
 'prior_review':'Read round1/round2/round3 experiment tables and round3/02 REPORT, script and exact patch. Power-coordinate, log-frequency and normalized-knob investigations precede this trial.',
 'records':'159 known selection/regression records; all159 c655 H0 golden words required exact and finite.',
 'fitting':False,'alignment_gain_normalization_trimming':False,'parameter_search_budget':0,
 'prospective_proxy':'Unmodified shared/perceptual.py and PERCEPTUAL-PROTOCOL.md frozen before native output; equal active-record loss, material improvement and all p95 guards evaluated exactly by shared code.',
 'limitations':'Proxy screen only; no inaudibility claim, fresh-reference validation, wrapper/MPC/CPU checks or product adoption.'}
runner.dump(HERE/'PROTOCOL.json',protocol)
(HERE/'candidate.cpp').write_text(c)
files=[Path(__file__),HERE/'PROTOCOL.json',HERE/'candidate.cpp',HERE.parent/'COMMON.md',HERE.parent/'PERCEPTUAL-PROTOCOL.md',HERE.parent/'shared/perceptual.py',HERE.parent/'shared/runner_store.py',prior/'candidate.cpp',prior/'REPORT.md']
runner.dump(HERE/'OUTER-FROZEN-BEFORE.json',{'before_native_outputs':True,'files':{str(p):runner.sha(p) for p in files}})
r=runner.trial(HERE/'trial',c,protocol)
p=perceptual.trial_scores(HERE/'trial')
reg=[row for row in r['rows'] if not row['nonregression']]
runner.dump(HERE/'RAW-REGRESSIONS.json',reg)
proxyreg=[]
for row in p['rows']:
 b,z=[row['models'][m] for m in ['H0','H1']]
 deltas={k:z[k]['p95']-b[k]['p95'] for k in ['erb_abs_dB','envelope_abs_dB','ild_abs_dB']}
 if any(v>0 for v in deltas.values()) or z['loss_dB_heuristic']>b['loss_dB_heuristic']:
  proxyreg.append(dict(row,p95_deltas=deltas,loss_delta=z['loss_dB_heuristic']-b['loss_dB_heuristic']))
runner.dump(HERE/'PROXY-REGRESSIONS.json',proxyreg)
neg=[]
for row,record in zip(r['rows'],runner.datasets()):
 case=record['case']
 if case['parameters']['Color']==0 and all(e['parameters'].get('Color',0)==0 for e in case.get('events',[])):
  neg.append({'id':row['id'],'exact':row['models']['H0']['raw_sha256']==row['models']['H1']['raw_sha256']})
runner.dump(HERE/'NEGATIVE-CONTROLS.json',neg)
assert all(runner.sha(f)==h for f,h in json.loads((HERE/'OUTER-FROZEN-BEFORE.json').read_text())['files'].items())
runner.dump(HERE/'VERIFIED-FREEZES.json',{'outer':True,'inner':True,'exact_prior_candidate':True})
print(json.dumps({k:v for k,v in p.items() if k!='rows'}),flush=True)
