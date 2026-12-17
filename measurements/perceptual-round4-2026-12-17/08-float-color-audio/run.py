from pathlib import Path
import sys,json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'shared'))
from runner_store import trial,sha
from perceptual import trial_scores
base=(HERE.parent/'shared/baseline.cpp').read_text()
old='b[ch][n]=!awake?a[ch][n]:(stage<2 && identifiedHpPair)'
assert base.count(old)==1
candidate=base.replace(old,'b[ch][n]=!awake?a[ch][n]:((stage<2 && identifiedHpPair) || stage==2)')
protocol={
 'experiment':'08-float-color-audio',
 'hypothesis':'Float coefficient/audio residue may reduce existing low-Color 96k discrepancy despite many raw word differences.',
 'candidate':'Only awake Color stage uses existing Biquad::processMeasured(float input), rounding coefficients/history/MAC to Float with its explicit chained DF1/FMA. Original Double Color target/control/interpolation unchanged.',
 'preserved':'HP dispatch and measured pair behavior, control/target/clocks, gain/compressor/shortwake helpers, all17 IDs/UI/ranges/presets, 1x and 32-frame wrapper. No special per-setting unity correction.',
 'prior_coverage':'Deliberate perceptual reevaluation of oldV15/allFloat Color DF1/FMA family, not a novel untested mechanism. V15 fallback-only Float audio failed eight of nine broad gates across930 known conditions, per refinement-v18 composition-prior-review/REVIEW.md. V6 float state path and round2 instant-float were also tested; historical raw failures remain failures.',
 'fit':'None; one fixed candidate, no tuning or validation-driven revision.',
 'data':'All159 known selection/regression records; no unseen validation.',
 'selection':'Shared frozen perceptual proxy screening criteria; retain every raw/proxy regression. Old strict raw gate is provenance, new goal is perceptual agreement, not raw exactness. No metric proves inaudibility; human blinded ABX required.',
 'forbidden':'No gain/time fit, alignment, trimming, normalization, per-setting corrections, reference capture or proprietary inspection.',
 'outer_script_sha256':sha(__file__),
 'perceptual_sha256':sha(HERE.parent/'shared/perceptual.py'),
 'common_sha256':sha(HERE.parent/'COMMON.md'),
 'perceptual_protocol_sha256':sha(HERE.parent/'PERCEPTUAL-PROTOCOL.md')}
trial(HERE/'trial',candidate,protocol)
r=trial_scores(HERE/'trial')
print(json.dumps({k:v for k,v in r.items() if k!='rows'}),flush=True)
