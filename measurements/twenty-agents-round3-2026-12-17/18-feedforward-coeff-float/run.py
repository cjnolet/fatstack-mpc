from pathlib import Path
import sys,json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'shared'))
import runner_store as r
base=(r.HERE/'baseline.cpp').read_text()
point='                p[n].eq=interpolate(colorStart,colorEnd,double(frameCount&31u)/32);'
assert base.count(point)==1
candidate=base.replace(point,point+''.join('\n                p[n].eq.'+k+'=static_cast<float>(p[n].eq.'+k+');' for k in ['b0','b1','b2']))
protocol={
 'experiment':'18-feedforward-coeff-float',
 'mechanism':'Only emitted instantaneous Color numerator b0,b1,b2 cast to Float after existing Double interpolation and promoted back to Double coefficient storage. a1,a2 remain Double. Target math, interpolation endpoints, interpolation operation, DF1 state/audio, all clocks/helpers and all other DSP untouched.',
 'hypothesis':'Diagnostic isolation of numerator cancellation precision, complementary to denominator-only scope; no private implementation claim.',
 'candidate_count':1,'fit':False,
 'prior_scope':'Reviewed both earlier20 experiment tables, round2/11 report and exact run.py (all five emitted coefficients Float), round2/12 mixed DF1 script (Float delays/audio with Double coefficients/accumulation), round2/20 joint scope, older SOURCE-trial_color_ramp_v6.py (Float target construction, accumulated Float ramp, Float DFI/FMA, first wake and zero-gain target jointly). Numerator-only emitted coefficient rounding is a bounded isolation of existing precision hypothesis, not a newly discovered general graph. Round3/17 denominator-only scope known from assignment; no17 outputs inspected and no retuning.',
 'data':'All shared159 known selection/regression records, current c655 H0 goldens; no fresh reference acquisition or unseen validation.',
 'strict_gate':'All finite, all159 H0 goldens exact, every complete raw stereo RMS/peak nonregression and no lost1e-6FS peak pass, at least one RMS improvement.',
 'engineering_gate':'All finite, all159 H0 exact, no lost1e-6FS pass; each full RMS and peak increase <=1e-6FS; at least one nonsilent H0 RMS>1e-5FS record improves BOTH RMS and peak >=1%. Preserve exact silence controls.',
 'negative_controls':'All input-silence records must remain H0/H1 sample-byte exact. No blanket Color0 exactness asserted: numerator-only rounding can break cancellation against unchanged Double denominators.',
 'preserved':'17 parameters/IDs/ranges/UI/presets/default1x/wrapper32frame latency, short-initial-silence and long-idle helpers, target math, a1/a2, DF1 state/audio, other stages. No fitting, correction tables, trimming, alignment or normalization.'}
(HERE/'CANDIDATE.cpp').write_text(candidate)
r.dump(HERE/'PROTOCOL.json',protocol)
files=[Path(__file__).resolve(),HERE/'CANDIDATE.cpp',HERE/'PROTOCOL.json']
r.dump(HERE/'OUTER-FROZEN-BEFORE.json',{'before_candidate_execution':True,'files':{str(p):r.sha(p) for p in files}})
result=r.trial(HERE/'trial',candidate,protocol)
strict=[];engineering=[];meaningful=[];controls=[];lost=[]
rows=result['rows']
for row in rows:
 b,c=[row['models'][k]['full'] for k in ['H0','H1']]
 delta={k:c[k]-b[k] for k in ['rms_FS','peak_FS']}
 evidence={'index':row['index'],'id':row['id'],'H0':b,'H1':c,'increase':delta}
 if not row['nonregression']:strict.append(evidence)
 if max(delta.values())>1e-6 or b['pass_1e_6'] and not c['pass_1e_6']:engineering.append(evidence)
 if b['pass_1e_6'] and not c['pass_1e_6']:lost.append(row['id'])
 if not row['silence'] and b['rms_FS']>1e-5 and c['rms_FS']<=.99*b['rms_FS'] and c['peak_FS']<=.99*b['peak_FS']:meaningful.append(evidence)
 if row['silence'] and row['models']['H0']['raw_sha256']!=row['models']['H1']['raw_sha256']:controls.append(row['id'])
valid=result['all_finite'] and result['baseline_goldens_exact']==159
screen={'strict_pass':valid and not strict and not controls and any(row['models']['H1']['full']['rms_FS']<row['models']['H0']['full']['rms_FS'] for row in rows),
 'engineering_pass':valid and not engineering and bool(meaningful) and not controls,
 'all_finite':result['all_finite'],'baseline_goldens_exact':result['baseline_goldens_exact'],
 'strict_failed_records':len(strict),'engineering_failed_records':len(engineering),'meaningful_both_1pct_count':len(meaningful),'meaningful_both_1pct_ids':[v['id'] for v in meaningful],
 'lost_1e_6_passes':lost,'silence_control_count':sum(row['silence'] for row in rows),'exact_control_failures':controls,
 'max_rms_increase':max(row['models']['H1']['full']['rms_FS']-row['models']['H0']['full']['rms_FS'] for row in rows),
 'max_peak_increase':max(row['models']['H1']['full']['peak_FS']-row['models']['H0']['full']['peak_FS'] for row in rows)}
r.dump(HERE/'SCREENS.json',screen)
r.dump(HERE/'ALL-STRICT-FAILURES.json',strict)
r.dump(HERE/'ALL-ENGINEERING-FAILURES.json',engineering)
r.dump(HERE/'MEANINGFUL-IMPROVEMENTS.json',meaningful)
for p,h in json.loads((HERE/'OUTER-FROZEN-BEFORE.json').read_text())['files'].items():assert r.sha(p)==h
print(json.dumps(screen),flush=True)
