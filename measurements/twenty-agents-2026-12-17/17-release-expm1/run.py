from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'shared'))
import runner
base=(HERE.parent/'shared'/'baseline.cpp').read_text()
old='release = 1 - double(float(std::exp(-1 / (.0329 * 44100))));'
new='release = -std::expm1(-1 / (.0329 * 44100));'
assert base.count(old)==1
protocol={
'hypothesis':'Conventional continuous-Double nominal release realization: remove stored-Float decay quantization using -std::expm1(-1/(.0329*44100)).',
'change':{'before':old,'after':new},
'invariants':['nominal .0329 s constant','fixed 44100 clock at every sample rate','attack','envelope storage/update','branch','ratio','public pow','audio multiplication'],
'dataset':'All shared 141 matched records, including exact main114 H0 goldens; known selection data, not unseen validation.',
'gate':'Finite full stereo raw arrays; exact H0 golden parity114; any RMS or peak regression or lost 1e-6 pass rejects promotion. No gain fitting, alignment, trimming, normalization, parameter fitting or rate-scaling.',
'prior_review':'V10 startup-planning RELEASE-CLOCK-REPORT.md rejects coordinate-factor, initial-state, float-envelope and previous-envelope laws under conditional upstream/public-power assumptions. This is a current-main release coefficient precision test; neither prior work nor this experiment identifies proprietary release arithmetic.',
'prior_report_sha256':runner.sha(HERE.parent.parent/'FATSTACK-build/fatstack-mpc/measurements/refinement-v10-2026-12-15/startup-planning/RELEASE-CLOCK-REPORT.md'),
'one_candidate':True}
runner.trial(HERE/'trial',base.replace(old,new),protocol)
