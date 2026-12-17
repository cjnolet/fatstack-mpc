from pathlib import Path
import sys,shutil,json,gzip
import numpy as np
from scipy.io import wavfile
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'shared'))
import runner_gzip as runner
base=(ROOT.parent/'shared'/'baseline.cpp').read_text()
candidate=base.replace('        envelope = 0; thresholdState = 1.f;','        envelope = 0; channelEnvelope[0] = channelEnvelope[1] = 0; thresholdState = 1.f;')
old='                envelope+=(level>envelope?attack:release)*(level-envelope);'
new='''                // Shared attack/release direction, independent channel memory.
                const double followerCoefficient=level>envelope?attack:release;
                for(int ch=0;ch<2;++ch) {
                    const double channelLevel=std::abs(a[ch][n])*linear;
                    channelEnvelope[ch]+=followerCoefficient*(channelLevel-channelEnvelope[ch]);
                }
                envelope=std::max(channelEnvelope[0],channelEnvelope[1]);'''
assert candidate.count(old)==1
candidate=candidate.replace(old,new)
old='    double outputGain = 1, linearGain = 1.1219815517;'
assert candidate.count(old)==1
candidate=candidate.replace(old,'    double channelEnvelope[2]={0,0};\n'+old)
assert candidate!=base
protocol={
'name':'05 common-direction per-channel envelopes, stereo max gain link',
'mechanism':'Choose existing attack or release coefficient by max(absL,absR)*linear > previous max(channelEnvelopeL,channelEnvelopeR); update each channel envelope towards its own abs(channel)*linear using that shared coefficient; then take maximum for unchanged reduction.',
'prior_scope':'Exact originally assigned independent attack/release per-channel envelopes then max was already executed by sample-accuracy-2026-12-15/dynamics-v3/stereo_link_check.py mode1. It uses separately chosen follower coefficients, inverse-limiter reconstructed baseline and short event windows at44100/96000. Modes2/3/4 respectively average followers, average pre-follower, RMS pre-follower. This candidate instead shares coefficient selection globally while retaining two channel memories. No novelty claim for per-channel followers.',
'invariants':'c655 short-initial-silence and long-idle helper text unchanged; all timing constants, makeup, reduction, calibration, gates, limiter, controls unchanged. No fitting, alignment, gain normalization, trimming or output lookup.',
'data':'All159 shared known selection/regression records. Not independent validation.',
'strict_gate':'Finite,159 H0 goldens byte exact, every record full raw RMS and peak nonregression, no lost1e-6 peak pass, some benefit.',
'engineering_screen':'Finite/exact baseline, no lost1e-6 pass, every record RMS and peak error increase <=1e-6FS; at least one nonsilent record with H0 RMS>1e-5FS improves both RMS/peak >=1%; exact H0/H1 negative controls on identical-channel input records.',
'negative_controls':'Identical-channel inputs including silence must retain exact native H0/H1 outputs; same per-channel state/input and arithmetic reproduce scalar envelope.',
'outer_script_sha256':runner.sha(__file__)}
(ROOT/'candidate.cpp').write_text(candidate)
runner.dump(ROOT/'PROTOCOL.json',protocol)
runner.dump(ROOT/'OUTER-FROZEN-BEFORE.json',{'before_candidate_execution':True,'files':{str(p):runner.sha(p) for p in [Path(__file__),ROOT/'candidate.cpp',ROOT/'PROTOCOL.json']}})
out=ROOT/'trial';out.mkdir();shutil.copyfile(__file__,out/'frozen-run.py')
result=runner.trial(out,candidate,protocol)
rows=result['rows'];records=runner.datasets();fail=[];wins=[];negative=[]
for r,rec in zip(rows,records):
 b,c=[r['models'][k]['full'] for k in ['H0','H1']]
 dr=c['rms_FS']-b['rms_FS'];dp=c['peak_FS']-b['peak_FS']
 if dr>0 or dp>0:fail.append({'index':r['index'],'id':r['id'],'rms_delta':dr,'peak_delta':dp,'H0':b,'H1':c})
 if not r['silence'] and b['rms_FS']>1e-5 and c['rms_FS']<=.99*b['rms_FS'] and c['peak_FS']<=.99*b['peak_FS']:wins.append(r['id'])
 x=wavfile.read(rec['input'])[1]
 if np.array_equal(x[:,0],x[:,1]):negative.append({'id':r['id'],'exact':r['models']['H0']['raw_sha256']==r['models']['H1']['raw_sha256']})
no_lost=all(not r['models']['H0']['full']['pass_1e_6'] or r['models']['H1']['full']['pass_1e_6'] for r in rows)
within=all(r['models']['H1']['full'][k]-r['models']['H0']['full'][k]<=1e-6 for r in rows for k in ['rms_FS','peak_FS'])
screen={'finite':result['all_finite'],'baseline_goldens_exact':result['baseline_goldens_exact'],'no_lost_1e6_pass':no_lost,'all_increases_le_1e6':within,'meaningful_wins':wins,'negative_controls':negative,'negative_controls_all_exact':all(x['exact'] for x in negative),'strict_pass':result['decision']=='PROMISING_SELECTION_ONLY','engineering_pass':result['all_finite'] and result['baseline_goldens_exact']==159 and no_lost and within and bool(wins) and all(x['exact'] for x in negative),'max_rms_increase':max([x['rms_delta'] for x in fail]+[0]),'max_peak_increase':max([x['peak_delta'] for x in fail]+[0])}
runner.dump(ROOT/'SCREENS.json',screen);runner.dump(ROOT/'ALL-REGRESSIONS.json',fail)
for p,h in json.loads((ROOT/'OUTER-FROZEN-BEFORE.json').read_text())['files'].items():assert runner.sha(p)==h
print(json.dumps(screen),flush=True)
