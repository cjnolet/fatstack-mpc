from pathlib import Path
import sys,hashlib
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'shared'))
import runner
base=(ROOT.parent/'shared/baseline.cpp').read_text()
old='                envelope+=(level>envelope?attack:release)*(level-envelope);'
new='                if(compAwake) envelope+=(level>envelope?attack:release)*(level-envelope);'
assert base.count(old)==1
candidate=base.replace(old,new)
protocol={
 'experiment':'16-envelope-sleep',
 'hypothesis':'Compressor detector envelope freezes while compressor stage sleeps; active envelope arithmetic is unchanged.',
 'patch':'Prefix the sole detector envelope recurrence with if(compAwake).',
 'lifecycle_review':'prepare sets envelope=0; IdleGate begins asleep; begin wakes an entire at-most-64-frame chunk on hot input; end sleeps after one second of quiet input/output. Freeze uses that unchanged chunk compAwake value. No wake-time envelope reset or replay exists or is added.',
 'preserve':'All active arithmetic, attack/release, detector level, reduction, control clocks, makeup/threshold updates, gate behavior, gain and compressor shortwake replay helpers, long-idle behavior except sleeping envelope recurrence, HP and Color stages.',
 'prior_scope':'Prior 13-envelope-fma changed active recurrence arithmetic to explicit std::fma and found all141 outputs equal; this tests sleep lifecycle, not precision. Prior 16-attack-float and17-release-expm1 altered coefficients; neither change is used.',
 'data_role':'All shared159 are reused selection/regression data, not independent unseen validation.',
 'acceptance':'Finite; all159 current H0 goldens exact; every complete raw RMS and peak nonregression; no lost1e-6FS pass. No tuning after output.',
 'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
}
runner.trial(ROOT/'trial',candidate,protocol)
