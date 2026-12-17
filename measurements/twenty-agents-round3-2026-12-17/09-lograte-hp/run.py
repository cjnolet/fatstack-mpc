from pathlib import Path
import sys,json,gzip,shutil
HERE=Path(__file__).resolve().parent
SHARED=HERE.parent/'shared'
sys.path.insert(0,str(SHARED))
import runner_store as runner
base=(SHARED/'baseline.cpp').read_text()
old='''        highpassTarget[0] = highpass(sampleRate, parameters[0], parameters[1]);'''
new='''        // Equal octave changes of host rate receive equal interpolation weight.
        // Keep existing anchor windows and scalar calibration exactly unchanged.
        const bool logHpAnchor = std::abs(sampleRate-44100.)<.5 || std::abs(sampleRate-48000.)<.5 || std::abs(sampleRate-96000.)<.5;
        if (!logHpAnchor) {
            const double hpFraction = std::clamp((std::log(sampleRate) - std::log(rates[lower])) / (std::log(rates[lower + 1]) - std::log(rates[lower])), 0.0, 1.0);
            for (int i = 0; i < 4; ++i)
                parameters[i] = anchors[lower][i] + hpFraction * (anchors[lower + 1][i] - anchors[lower][i]);
        }
        highpassTarget[0] = highpass(sampleRate, parameters[0], parameters[1]);'''
assert base.count(old)==1
candidate=base.replace(old,new)
(HERE/'candidate.cpp').write_text(candidate)
source=HERE.parent.parent/'fatstack-parallel-round2-20261217/sample-rates/RECORDS.json'
extra=[]
for r in json.loads(source.read_text()):
 extra.append({'id':f"sample-rates/{r['index']:02d}/{r['rate']}/{r['case']}/{r['probe']}",'cohort':'known_sample_rates_anchor' if r['anchor_control'] else 'known_sample_rates_offanchor','rate':r['rate'],'block':r['block'],'input':r['input'],'reference':r['reference'],'case':{'name':r['case'],'parameters':dict(zip(['Output','Fatness','Color','Gain'],r['initial']))}})
protocol={'hypothesis':'Interpolate first four physical HP frequency/Q parameters linearly in log(sampleRate), clamped between same existing anchors; preserve original interpolation in existing +/-0.5Hz anchor windows. Scalar parameters[4] remains original linear-rate law exactly. No fitting.','prior_scope':'Distinct from round1 measured96k inverse/forward bilinear warp and off-anchor scalar, and round2 float-design with unchanged physical interpolation.','selection':'Shared159 + known16 references; no independent validation. Extra16 H0 freshly compiled c655, never older H2.','strict_gate':'All finite, exact159 current H0 and fresh16 H0 goldens; every complete raw RMS and peak nonregression, no lost1e-6FS pass; exact anchor controls.','engineering_screen':'All finite/exact H0/no lost pass; each RMS and peak error increase<=1e-6FS; at least one nonsilent H0 RMS>1e-5FS improves BOTH RMS and peak >=1%; exact anchor controls.','candidate_sha256':runner.sha(HERE/'candidate.cpp'),'run_script_sha256':runner.sha(__file__),'records_source_sha256':runner.sha(source)}
runner.dump(HERE/'PROTOCOL.json',protocol)
runner.dump(HERE/'PRE-OUTPUT-FREEZE.json',{'before_any_native_output':True,'files':{str(p):runner.sha(p) for p in [HERE/'run.py',HERE/'candidate.cpp',HERE/'PROTOCOL.json',source,SHARED/'runner_store.py',SHARED/'baseline.cpp']}})
runner.trial(HERE/'fresh-h0',base,{**protocol,'role':'H0 only; both labels baseline'},extra)
# Runner accepts uncompressed npy golden paths. Preserve compressed native outputs too.
for i,r in enumerate(extra):
 p=HERE/'fresh-h0'/'goldens'/f'{i:03d}.npy';p.parent.mkdir(exist_ok=True)
 with gzip.open(HERE/'fresh-h0'/'audio'/'H0'/f'{i:03d}.npy.gz','rb') as src,p.open('wb') as dest:shutil.copyfileobj(src,dest)
 r['golden']=str(p)
runner.trial(HERE/'trial',candidate,protocol,runner.datasets()+extra)
