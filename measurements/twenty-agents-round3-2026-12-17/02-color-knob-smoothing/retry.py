from pathlib import Path
import sys,json,hashlib
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'shared'))
import runner
base=(HERE.parent/'shared/baseline.cpp').read_text()
c=base.replace('colorFrequencyState = 40;', 'colorFrequencyState = 40; colorKnobState = 0;')
c=c.replace('float inputGainState = 0, colorFrequencyState = 40,', 'float colorKnobState = 0;\n    float inputGainState = 0, colorFrequencyState = 40,')
old='colorFrequencyState=smoothFloat(colorFrequencyState,static_cast<float>(targetFrequency),controlDecay);'
new='colorKnobState=smoothFloat(colorKnobState,static_cast<float>(color),controlDecay);\n                colorFrequencyState=static_cast<float>(colorFrequency(colorKnobState));'
assert c.count(old)==1
c=c.replace(old,new)
protocol={'mechanism':'Float normalized Color state starts zero, advances with unchanged Float FMA/stagnation-snap controlDecay, then unchanged colorFrequency maps to Float Hz. Gain remains its original independent dB smoother. All helpers, activation, scheduling, limiter and DSP unchanged.',
 'prior_scope':'Prior round1 log-frequency and power-amplitude control coordinates differ. Inspected research_sample_linear_v3.py smooths mapped Hz and gain; research_idle_gate_v5.py smooths mapped Hz/gain. Older normalized-knob smoothing may overlap conceptually; current exact graph retains c655 activation/shortwake helpers and independent gain law. No claim of new coordinate discovery.',
 'selection_only':True,'records':'shared159 exact c655 goldens','strict_gate':'all full raw RMS/peak nonregression, finite, exact159 H0, no lost1e-6 peak pass',
 'engineering_gate':{'finite_exact_baseline':True,'no_lost_1e_6_pass':True,'maximum_each_rms_peak_increase_FS':1e-6,'meaningful':'at least one nonsilent H0 RMS>1e-5 improves both RMS and peak >=1%','negative_controls':'All Color initial/event targets zero must remain H0/H1 byte exact'},
 'fitting_alignment_normalization_trimming':False}
runner.dump(HERE/'PROTOCOL.json',protocol)
(HERE/'candidate.cpp').write_text(c)
runner.dump(HERE/'RETRY-OUTER-FROZEN-BEFORE.json',{'before_execution':True,'files':{str(p):runner.sha(p) for p in [Path(__file__),HERE/'PROTOCOL.json',HERE/'candidate.cpp']}})
r=runner.trial(HERE/'trial-retry',c,protocol)
records=runner.datasets();rows=r['rows'];reg=[];meaningful=[];neg=[]
for row,record in zip(rows,records):
 b,h=[row['models'][x]['full'] for x in ['H0','H1']]
 row['delta_rms_FS']=h['rms_FS']-b['rms_FS'];row['delta_peak_FS']=h['peak_FS']-b['peak_FS']
 if not row['nonregression']:reg.append(row)
 if not row['silence'] and b['rms_FS']>1e-5 and h['rms_FS']<=.99*b['rms_FS'] and h['peak_FS']<=.99*b['peak_FS']:meaningful.append(row['index'])
 case=record['case'];zero=case['parameters']['Color']==0 and all(e['parameters'].get('Color',0)==0 for e in case.get('events',[]))
 if zero:neg.append({'index':row['index'],'exact':row['models']['H0']['raw_sha256']==row['models']['H1']['raw_sha256']})
g={'finite':r['all_finite'],'exact_H0_goldens':r['baseline_goldens_exact']==159,'no_lost_pass':all(not row['models']['H0']['full']['pass_1e_6'] or row['models']['H1']['full']['pass_1e_6'] for row in rows),'bounded_all_deltas':all(max(row['delta_rms_FS'],row['delta_peak_FS'])<=1e-6 for row in rows),'meaningful_indices':meaningful,'negative_controls':neg,'strict_pass':all(row['nonregression'] for row in rows)}
g['engineering_pass']=all(g[k] for k in ['finite','exact_H0_goldens','no_lost_pass','bounded_all_deltas']) and bool(meaningful) and all(n['exact'] for n in neg)
runner.dump(HERE/'GATES.json',g);runner.dump(HERE/'REGRESSIONS.json',reg)
runner.dump(HERE/'INDEXED-RESULTS.json',rows)
assert all(runner.sha(p)==h for p,h in json.loads((HERE/'RETRY-OUTER-FROZEN-BEFORE.json').read_text())['files'].items())
print(json.dumps(g),flush=True)
