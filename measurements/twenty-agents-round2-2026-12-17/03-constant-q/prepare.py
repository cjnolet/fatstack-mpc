from pathlib import Path
import hashlib,json,difflib
here=Path(__file__).resolve().parent
src=Path('/Users/cnolet/.codex/worktrees/fatstack-twenty-short-wake/fatstack-mpc/plugins/Fatstack/src/Fatstack.cpp')
base=src.read_text()
old='    const double alpha = sine * std::sinh((std::log(2.0) / 2) * 1.893 * w / sine);'
new='    const double q = 1 / (2 * std::sinh((std::log(2.0) / 2) * 1.893));\n    const double alpha = sine / (2 * q);'
assert base.count(old)==1
candidate=base.replace(old,new).replace('// Measured constant-bandwidth peak; formulas follow the RBJ EQ cookbook.','// Research: constant analog Q with identical low-frequency BW limit.')
(here/'H0.cpp').write_text(base);(here/'H1.cpp').write_text(candidate)
(here/'H1.patch').write_text(''.join(difflib.unified_diff(base.splitlines(True),candidate.splitlines(True),fromfile='H0.cpp',tofile='H1.cpp')))
protocol={'hypothesis':'One general constant-Q RBJ peaking EQ law, retaining current low-frequency limit','equations':['Q=1/(2*sinh(log(2)/2*1.893))','alpha=sin(w)/(2*Q)'],'unchanged':'amplitude, frequency, normalization, state, coefficient interpolation, global32 phase, audio, all other controls','no_fit':True,'baseline_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'expected_source_sha256':'c655edd3a7a0c4687ef8408e7b8e6c51e4543b8b76605ec5af94f9e021452be6','candidate_sha256':hashlib.sha256(candidate.encode()).hexdigest(),'dataset':'All159 current c655 shared records: original141 selection plus fresh18 prior validated short-wake recordings. Reused data, no unseen-validation claim.','gate':'All finite; H0 exact current golden words for every indexed available golden; every complete raw stereo peak and RMS nonregression; no lost 1e-6 pass; require >=1% both RMS and peak improvement in at least one Color-nonzero matched Gain0 benchmark. Any regression rejects.','prohibited':['gain fit','alignment','trim','per-case correction','private source inspection','product/shared/Git/device writes'],'prior_review':['reference matching policy','old20 Color reports 03,04,06,07,08,09,10,11,12,15','v14/color-evidence-review/REPORT.md','v14/color-evidence-review/FINAL-RECEIPT.json'],'prior_findings':'v14 bounded review explicitly found no dedicated frozen constantQ-vs-BW fullgraph trial. Free-Q and conditional high-Color projections favor constant-octave BW, so this alternative is plausibly falsifiable but evidence weighs against it. No exact candidate rejection discovered.'}
assert protocol['baseline_sha256']==protocol['expected_source_sha256']
(here/'PROTOCOL-FROZEN.json').write_text(json.dumps(protocol,indent=2)+'\n')
(here/'PREBUILD-FREEZE.json').write_text(json.dumps({'before_private_compile_or_metrics':True,'files':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [here/'H0.cpp',here/'H1.cpp',here/'H1.patch',here/'PROTOCOL-FROZEN.json',here/'prepare.py']}},indent=2)+'\n')
print(json.dumps(protocol,indent=2))
