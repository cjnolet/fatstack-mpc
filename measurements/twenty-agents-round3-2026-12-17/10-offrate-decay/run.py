from pathlib import Path
import sys,json
HERE=Path(__file__).resolve().parent
SHARED=HERE.parent/'shared'
sys.path.insert(0,str(SHARED))
import runner_store as runner
base=(SHARED/'baseline.cpp').read_text()
old='        controlDecay = static_cast<float>(std::exp(-1 / (.010 * sampleRate)));'
new='        controlDecay = fatstackMath::exp2(static_cast<float>((-1.0 / (.010 * sampleRate)) * 1.44269504088896340736));'
assert base.count(old)==1
candidate=base.replace(old,new)
(HERE/'candidate.cpp').write_text(candidate)
source=HERE.parent.parent/'fatstack-parallel-round2-20261217/sample-rates/RECORDS.json'
records=runner.datasets()
for r in json.loads(source.read_text()):
 records.append({'id':f"sample-rates/{r['index']:02d}/{r['rate']}/{r['case']}/{r['probe']}",'cohort':'known_sample_rates_anchor' if r['anchor_control'] else 'known_sample_rates_offanchor','rate':r['rate'],'block':r['block'],'input':r['input'],'reference':r['reference'],'case':{'name':r['case'],'parameters':dict(zip(['Output','Fatness','Color','Gain'],r['initial']))}})
protocol={'hypothesis':'Replace only nominal off-anchor controlDecay std::exp with existing public fastapprox exp2(Float). Exact expression fatstackMath::exp2(static_cast<float>((-1.0 / (.010 * sampleRate)) * 1.44269504088896340736)); binary64 exponent then one cast to float; log2(e) nearest double literal. Original44100/48000/96000 +/-0.5Hz overrides follow unchanged. All scalar/audio math, short wake and long idle unchanged. No fitting.','prior_scope':'Round1 offrate-public-scalar changed linearGain reduction scalar; this changes only off-anchor control smoothing decay and preserves that scalar. Distinct from HP warp/design and reduction variants.','selection':'Shared159 + known16 references; no independent validation. Extra16 baseline generated freshly from c655 H0 in this native trial; no old H2 goldens used.','strict_gate':'All finite, exact159 current H0; every complete raw RMS and peak nonregression, no lost1e-6FS pass; exact H0/H1 anchor controls.','engineering_screen':'All finite/exact H0/no lost pass; each RMS and peak error increase<=1e-6FS; at least one nonsilent H0 RMS>1e-5FS improves BOTH RMS and peak >=1%; exact anchor controls.','candidate_sha256':runner.sha(HERE/'candidate.cpp'),'run_script_sha256':runner.sha(__file__),'records_source_sha256':runner.sha(source)}
runner.dump(HERE/'PROTOCOL.json',protocol)
runner.dump(HERE/'PRE-OUTPUT-FREEZE.json',{'before_any_native_output':True,'files':{str(p):runner.sha(p) for p in [HERE/'run.py',HERE/'candidate.cpp',HERE/'PROTOCOL.json',source,SHARED/'runner_store.py',SHARED/'baseline.cpp',SHARED/'FastApproxMath.h']}})
runner.trial(HERE/'trial',candidate,protocol,records)
