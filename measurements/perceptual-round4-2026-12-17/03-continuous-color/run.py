from pathlib import Path
import sys,json,hashlib
HERE=Path(__file__).resolve().parent
SHARED=HERE.parent/'shared'
sys.path.insert(0,str(SHARED))
from runner_store import trial,sha,dump
base=(SHARED/'baseline.cpp').read_text()
old='                p[n].eq=interpolate(colorStart,colorEnd,double(frameCount&31u)/32);'
new='                p[n].eq=colorFilter(sampleRate,colorFrequencyState,colorGainState);'
assert base.count(old)==1
candidate=base.replace(old,new)
(HERE/'candidate.cpp').write_text(candidate)
protocol={'experiment':'03 continuous Color coefficients','hypothesis':'Recompute unchanged double RBJ coefficients every sample from existing Float smoothed Hz/gain, replacing previous-target 32-sample coefficient interpolation, reduces transient-shape reference discrepancy.','fixed_candidate':True,'fitting':'none; one candidate; no tuning after output','preserved':'Original DF1 audio kernel, target functions, Float smoothing, all controls/gates/HP/comp/limiter/shortwake; obsolete endpoint bookkeeping retained and cannot influence output.','data':'All 159 known selection/regression records; not unseen validation.','primary':'Full unaligned, unnormalized stereo raw RMS and peak against reference. Old strict results retained for provenance, not automatic perceptual veto.','perceptual':'Use root shared/perceptual.py unchanged when supplied; screening proxy only, no inaudibility claim; no candidate gain/time fit.','prior':'Reviewed all three twenty-worker tables and round2/11 emitted Float coefficient rounding, round1/10 smoothstep, round3/12 polezero ramp; older v4 global32 coefficient arithmetic and v6 float32 accumulated ramp studies retain32 schedule. Deliberate reevaluation of timing topology rather than claim of novel untested graph.','outer_script_sha256':sha(Path(__file__))}
dump(HERE/'PROTOCOL.json',protocol)
dump(HERE/'PRE-OUTPUT-FREEZE.json',{'before_output':True,'files':{str(p):sha(p) for p in [Path(__file__),HERE/'candidate.cpp',HERE/'PROTOCOL.json',SHARED/'runner_store.py']}})
trial(HERE/'trial',candidate,protocol)
