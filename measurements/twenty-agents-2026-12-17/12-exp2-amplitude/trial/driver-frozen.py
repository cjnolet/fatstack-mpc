from pathlib import Path
import sys, shutil
O=Path(__file__).resolve().parent
S=O.parent/'shared';sys.path.insert(0,str(S))
import runner
base=(S/'baseline.cpp').read_text()
assert runner.sha(S/'baseline.cpp')=='bebedec73e662b133d753cf9fd158788d7734a311f5c66e1614b392fe77102dd'
old='const double amplitude = std::pow(10.0, gainDb / 40);'
new='const double amplitude = std::exp2(gainDb * (std::log2(10.0) / 40.0));'
assert base.count(old)==1
out=O/'trial';out.mkdir(exist_ok=True);shutil.copyfile(__file__,out/'driver-frozen.py')
protocol={'hypothesis':'Only replace Color RBJ amplitude pow(10.0,gainDb/40) with std::exp2(gainDb*(std::log2(10.0)/40.0)); all operands/results Double. Exact-real identity precision/order study.', 'preserved':'All Color state, targets, smoothing, coefficient interpolation, clock, activation, other RBJ nodes and other processing remain unchanged.', 'prior_review':'Reviewed v22 color-initialization-prior-review/AMPLITUDE-PRIOR-NOTE.md and tools/research_sample_linear_v3.py lines 34-39 and linear-v3 README. Earlier amplitude3 uses fatstackMath::exp2(float(db)*.08304820237218406f), a Float public approximation, not this standard Double expression. Searched prior measurement md/py/patch/json for exp2 gainDb/log2(10.0)/amplitude exp2 and found no exact Double variant. Reviewed round2 and twenty-agent patches: no exact Double exp2 candidate. Float amplitude quantization and power-coordinate smoothing are explicitly distinct.', 'selection':'All shared141 records;114 current-main goldens and27 physically matched Gain0 benchmark records, no original Gain+36 records; reused selection/regression data, not unseen validation.', 'primary':'Complete raw stereo Float32 native output, raw max/RMS/pass1e-6. No fitting/alignment/normalization/trim/correction tables.', 'gate':'Exact114 H0 cache parity; finite all outputs; any full raw peak/RMS regression or lost pass rejects promotion.', 'scope':'Private source/build/audio only; no product/Git/device/installation changes; one candidate, no grid.'}
runner.trial(out,base.replace(old,new),protocol)
