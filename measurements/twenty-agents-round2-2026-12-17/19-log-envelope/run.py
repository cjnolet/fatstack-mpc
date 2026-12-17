from pathlib import Path
import sys, hashlib
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'shared'))
import runner
base=(ROOT.parent/'shared/baseline.cpp').read_text()
old='''                envelope+=(level>envelope?attack:release)*(level-envelope);
                const double ratio=envelope/(p[n].threshold*detectorNormalization);'''
new='''                const double logLevel=std::log(std::max(level,1e-30));
                envelope+=(logLevel>envelope?attack:release)*(logLevel-envelope);
                const double ratio=std::exp(envelope)/(p[n].threshold*detectorNormalization);'''
assert base.count(old)==1
candidate=base.replace(old,new)
assert candidate.count('envelope = 0; thresholdState')==1
candidate=candidate.replace('envelope = 0; thresholdState','envelope = std::log(1e-30); thresholdState')
assert candidate.count('release = .001, envelope = 0;')==1
candidate=candidate.replace('release = .001, envelope = 0;','release = .001, envelope = std::log(1e-30);')
protocol={
 'experiment':'19-log-envelope',
 'hypothesis':'A log-domain temporal linked-peak envelope with existing attack/release, rather than the linear-amplitude temporal follower.',
 'formula':'floor=1e-30 FS; Elog[initial]=ln(floor); Llog[n]=ln(max(level[n],floor)); Elog[n]+= (Llog[n]>Elog[n]?attack:release)*(Llog[n]-Elog[n]); ratio=exp(Elog[n])/(threshold[n]*detectorNormalization)',
 'floor_declared_before_output':1e-30,
 'preserve':'Original stereo maximum, fixed time coefficients, threshold/control smoothing, short-wake helpers, idle logic, detectorNormalization, public reduction pow, makeup and all other DSP.',
 'prior_review':['Previous20 EXPERIMENT-TABLE contains no temporal log envelope test.', 'v11 compressor-law PRIOR-AUDIT documents v5 log2(level/threshold) BEFORE smoothing with exp2(-.9*state), rejected mean quiet RMS 2.864e-4 versus production 5.708e-8. This is a related bounded variant, NOT a novel log-domain topology: natural log absolute level with fixed floor initialization and unchanged downstream threshold/reduction.', 'v10 standard-log and v11 separate-log operate AFTER the linear temporal follower; unlike this temporal-state change. v11 separate-log report retains 0/642 active F0 memberships for all its graphs.'],
 'fitting':'None. No floor sweep, fitted correction, source revision after output or time-constant adjustment.',
 'data_role':'All shared159 records reused selection/regression data, not independent unseen validation.',
 'acceptance':'All finite, all159 current H0 goldens exact, every complete raw RMS and peak nonregression, no lost 1e-6 FS passes. Preserve all failures.',
 'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
}
runner.trial(ROOT/'trial',candidate,protocol)
