from pathlib import Path
import sys,json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'shared'))
import runner_store as runner
import perceptual

base=(HERE.parent/'shared/baseline.cpp').read_text()
old='''        const double position = argument * (tableSize / 8.0);
        const auto index = static_cast<size_t>(position);
        const double fraction = position - double(index);
        const double shaped = tanhValues[index] + fraction * (tanhValues[index + 1] - tanhValues[index]);'''
assert base.count(old)==1
c=base.replace(old,'        const double shaped = std::tanh(argument);')
prior=HERE.parent.parent/'FATSTACK-build/fatstack-mpc/measurements/refinement-v8-2026-12-15/limiter-transcendental'
protocol={
 'mechanism':'Replace only 4096-interval double tanh lookup interpolation in the existing normalized soft limiter with std::tanh(argument). Preserve argument>=8 saturation, start/span/ceiling, linear branch, sign, Float knee state, all controls, other arithmetic and shortwake helpers. Unused table retained to avoid other source changes.',
 'deliberate_reevaluation':'Previously rejected analytical double std::tanh limiter, same fixed mechanism. Prior 1056-record trial failed per-corpus/rate mean-RMS gates at v7 44.1/48kHz; old failure stands. No novelty claim.',
 'prior_review':'Earlier twenty-agent tables, round2 rational knee report and round3 Hermite limiter report/table reviewed. Analytical-tanh prior README and source reviewed. Related Float table/boundary and changed-knee experiments are not this change.',
 'hypothesis':'Lookup interpolation has negligible practical hearing significance; evaluate under frozen new proxy. Tiny 1e-8FS numerical gains alone are not useful evidence of improvement.',
 'records':'All159 known selection/regression records; require all159 H0 golden words exact and all318 outputs finite.',
 'fitting':False,'parameter_search_budget':0,'alignment_gain_normalization_trimming':False,
 'prospective_proxy':'Frozen shared/perceptual.py and PERCEPTUAL-PROTOCOL.md; material improvement and p95 guards exactly as shared code. No promotion unless material and guard-pass.',
 'limitations':'Exploratory proxy only, not proof of inaudibility. No listening invented. No product adoption/fresh references/wrapper/MPC/CPU tests warranted without material improvement.'}
runner.dump(HERE/'PROTOCOL.json',protocol)
(HERE/'candidate.cpp').write_text(c)
files=[Path(__file__),HERE/'PROTOCOL.json',HERE/'candidate.cpp',HERE.parent/'COMMON.md',HERE.parent/'PERCEPTUAL-PROTOCOL.md',HERE.parent/'shared/perceptual.py',HERE.parent/'shared/runner_store.py',prior/'README.md',prior/'H1.cpp']
runner.dump(HERE/'OUTER-FROZEN-BEFORE.json',{'before_native_outputs':True,'files':{str(p):runner.sha(p) for p in files}})
r=runner.trial(HERE/'trial',c,protocol)
p=perceptual.trial_scores(HERE/'trial')
runner.dump(HERE/'RAW-REGRESSIONS.json',[row for row in r['rows'] if not row['nonregression']])
proxyreg=[]
for row in p['rows']:
 b,z=[row['models'][m] for m in ['H0','H1']]
 deltas={k:z[k]['p95']-b[k]['p95'] for k in ['erb_abs_dB','envelope_abs_dB','ild_abs_dB']}
 if any(v>0 for v in deltas.values()) or z['loss_dB_heuristic']>b['loss_dB_heuristic']:
  proxyreg.append(dict(row,p95_deltas=deltas,loss_delta=z['loss_dB_heuristic']-b['loss_dB_heuristic']))
runner.dump(HERE/'PROXY-REGRESSIONS.json',proxyreg)
runner.dump(HERE/'FAILURES.json',{'raw_strict_failure_ids':[x['id'] for x in r['rows'] if not x['nonregression']],'lost_pass_ids':[x['id'] for x in r['rows'] if x['models']['H0']['full']['pass_1e_6'] and not x['models']['H1']['full']['pass_1e_6']],'proxy_guard_failures':p['proxy_guard_failures'],'promotion':p['status']})
controls=[{'id':x['id'],'exact_H0_H1':x['models']['H0']['raw_sha256']==x['models']['H1']['raw_sha256']} for x in r['rows'] if x['silence']]
runner.dump(HERE/'NEGATIVE-CONTROLS.json',controls)
assert all(runner.sha(f)==h for f,h in json.loads((HERE/'OUTER-FROZEN-BEFORE.json').read_text())['files'].items())
runner.dump(HERE/'VERIFIED-FREEZES.json',{'outer':True,'inner':True})
print(json.dumps({k:v for k,v in p.items() if k!='rows'}),flush=True)
