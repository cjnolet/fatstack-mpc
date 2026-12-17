from pathlib import Path
import sys, shutil
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'shared'))
import runner

base=(ROOT.parent/'shared'/'baseline.cpp').read_text()
candidate=base
old='        release = 1 - double(float(std::exp(-1 / (.0329 * 44100))));'
assert candidate.count(old)==1
candidate=candidate.replace(old,old+'\n        attack = 1 - (1 - attack) * (1 - attack);\n        release = 1 - (1 - release) * (1 - release);')
old='                envelope+=(level>envelope?attack:release)*(level-envelope);\n                const double ratio=envelope/(p[n].threshold*detectorNormalization);'
new='                const double powerLevel=level*level;\n                envelope+=(powerLevel>envelope?attack:release)*(powerLevel-envelope);\n                const double ratio=std::sqrt(std::max(envelope,0.0))/(p[n].threshold*detectorNormalization);'
assert candidate.count(old)==1
candidate=candidate.replace(old,new)
protocol={
 'name':'18-power-envelope: zero-input amplitude-decay-preserving squared detector',
 'candidate':'Stereo-linked max absolute detector times unchanged linear calibration, squared before one double attack/release envelope; sqrt(max(envelope,0)) before unchanged threshold normalization and reduction.',
 'coefficient_rule':'For both original coefficients c, c_power=1-(1-c)^2. This preserves zero-input amplitude decay: sqrt((1-c_power)*E)=(1-c)*sqrt(E), ignoring rounding. It does not preserve the whole attack trajectory or nonzero-input release trajectory.',
 'prior_review':'v5 research_dynamics_v5.py domain1 already implements a true power envelope (not merely a power scalar). Its attack/release are independently fitted: .004190050354292624/.0010071141350657435. This fixed analytic mapping uses neither fitted value, and runs the complete current native graph, so is a distinct precise candidate within an already-disfavored topology. No novelty claim for power envelopes.',
 'prior_paths':['FATSTACK-build/fatstack-mpc/tools/research_dynamics_v5.py','FATSTACK-build/fatstack-mpc/measurements/refinement-v5-2026-12-15/dynamics/README.md','FATSTACK-build/fatstack-mpc/measurements/refinement-v5-2026-12-15/dynamics/model-lock.json'],
 'invariants':'Same stereo peak link, calibration, dynamics law, state/idle behavior, shortwake helpers, float boundaries, control schedules, threshold, normalization, audio graph and other coefficients.',
 'fit':'None. One candidate prospectively fixed before rendering; no tuning or alternative selected after output.',
 'data':'All shared159 known selection/regression records, never independent unseen validation.',
 'gate':'All finite, exact current H0 goldens, every complete raw peak/RMS nonregression, no lost 1e-6 pass. Preserve all failures.',
 'script_sha256':runner.sha(__file__),
}
out=ROOT/'trial'
out.mkdir()
shutil.copyfile(__file__,out/'frozen-run.py')
runner.trial(out,candidate,protocol)
