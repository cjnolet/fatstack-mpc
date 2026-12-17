from pathlib import Path
import sys, json, hashlib
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'shared'))
from runner_store import trial, sha
base=(HERE.parent/'shared/baseline.cpp').read_text()
candidate=base.replace('return 40.f + 6680.f * fatstackMath::pow(static_cast<float>(color), 3.219f);','return 40.0 + 6680.0 * std::pow(color, 3.219);')
candidate=candidate.replace('colorFrequencyState=smoothFloat(colorFrequencyState,static_cast<float>(targetFrequency),controlDecay);','colorFrequencyState=targetFrequency + double(controlDecay)*(colorFrequencyState-targetFrequency);')
candidate=candidate.replace('colorGainState=smoothFloat(colorGainState,static_cast<float>(targetColorGain),controlDecay);','colorGainState=targetColorGain + double(controlDecay)*(colorGainState-targetColorGain);')
candidate=candidate.replace('float inputGainState = 0, colorFrequencyState = 40, colorGainState = 0, makeupDbState = 1, controlDecay = .99773406982421875f;','double colorFrequencyState = 40, colorGainState = 0;\n    float inputGainState = 0, makeupDbState = 1, controlDecay = .99773406982421875f;')
assert candidate!=base
protocol={
 'experiment':'02-double-color',
 'hypothesis':'Stable standard Double Color trajectory may improve perceptual agreement despite reference word differences.',
 'candidate':'Double 40+6680*std::pow(color,3.219), Double Color frequency/gain states; target+double(controlDecay)*(state-target), no stagnation snap. Inherited Float measured controlDecay promoted exactly.',
 'preserved':'8C gain, BW1.893/RBJ, 32 frame ramp, all other arithmetic and gain/compressor short wake helpers.',
 'prior_coverage':'Conscious perceptual reevaluation of previously covered coarse standard Double math family, not a novel mechanism; prior strict failures remain historical failures. Prior twenty-agent/round2/round3 experiment tables reviewed.',
 'fit':'None: one fixed candidate, no tuning or validation-driven revision.',
 'data':'All known159 selection/regression records, no unseen validation.',
 'selection':'Retain fullraw peak/RMS regressions and compare shared perceptual.py proxies. Old strict gate reported for provenance only; no automatic old raw veto. No objective metric proves inaudibility; human blinded ABX required.',
 'forbidden':'No gain/time fit, alignment, trimming, normalizing, correction table, new reference capture or proprietary inspection.',
 'outer_script_sha256':sha(__file__)
}
trial(HERE/'trial',candidate,protocol)
