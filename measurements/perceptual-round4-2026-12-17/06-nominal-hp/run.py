from pathlib import Path
import sys,json,hashlib
HERE=Path(__file__).resolve().parent
SHARED=HERE.parent/'shared'
sys.path.insert(0,str(SHARED))
import runner_store as runner
import perceptual
base=(SHARED/'baseline.cpp').read_text()
old='''        highpassTarget[0] = highpass(sampleRate, parameters[0], parameters[1]);
        highpassTarget[1] = highpass(sampleRate, parameters[2], parameters[3]);'''
new='''        highpassTarget[0] = highpass(sampleRate, 20.0, 2.0 / 3.0);
        highpassTarget[1] = highpass(sampleRate, 30.0, 2.0 / 3.0);'''
assert base.count(old)==1
candidate=base.replace(old,new)
old='identifiedHpPair=highpassStartup?1:std::abs(sampleRate-48000.)<.5?2:std::abs(sampleRate-96000.)<.5?3:0;'
assert candidate.count(old)==1
candidate=candidate.replace(old,'identifiedHpPair=0;')
(HERE/'candidate.cpp').write_text(candidate)
protocol={
 'hypothesis':'Fixed common nominal 20/30 Hz Q=2/3 double-coefficient/state HP at every rate may reduce LF history/phase discrepancies despite raw regressions.',
 'candidate':'Only two HP target designs and identifiedHpPair=0 change. Keep existing 44.1k highpassInitial, startup ramp timing, linearGain including calibrated anchors, controls, color, dynamics, wake/idle and all remaining arithmetic unchanged.',
 'prior_work':'Deliberate perceptual reevaluation of an old related nominal family, not a new discovery. Earlier sample-rates nominal Float32 off-anchor hypothesis was rejected on all eight 88.2/192k records. Current candidate uses double HP at all rates and is not asserted identical to that older Float graph. Round1/2/3 experiment tables reviewed.',
 'budget':'Exactly one fixed candidate, no fitting or retuning. Compile current source; do not reuse historical arrays.',
 'data':'All current159 known selection/regression records, no independent validation or fresh capture.',
 'primary':'Every raw stereo sample without alignment, normalization, gain fit or trimming; preserve strict historical raw gate and every loss.',
 'prospective_proxy':'Immutable shared/perceptual.py plus root PERCEPTUAL-PROTOCOL.md. Pooled loss reduction >=.02dB and5%, OR baseline spectral p95>.5dB improved >=.25dB; reject promotion if any spectral/envelope/ILD p95 increases>.25dB. Proxy is not an audibility certificate.',
 'candidate_sha256':hashlib.sha256(candidate.encode()).hexdigest(),
 'outer_script_sha256':runner.sha(__file__),
 'proxy_sha256':runner.sha(SHARED/'perceptual.py'),
 'perceptual_protocol_sha256':runner.sha(HERE.parent/'PERCEPTUAL-PROTOCOL.md'),
 'before_outputs':True,
}
runner.dump(HERE/'OUTER-FREEZE.json',{'files':{str(p):runner.sha(p) for p in [Path(__file__),HERE/'candidate.cpp',SHARED/'perceptual.py',HERE.parent/'PERCEPTUAL-PROTOCOL.md']}})
runner.trial(HERE/'trial',candidate,protocol)
p=perceptual.trial_scores(HERE/'trial')
runner.dump(HERE/'PROXY-SUMMARY.json',{k:v for k,v in p.items() if k!='rows'})
print(json.dumps({k:v for k,v in p.items() if k!='rows'}),flush=True)
for p,h in json.loads((HERE/'OUTER-FREEZE.json').read_text())['files'].items():assert runner.sha(p)==h,p
