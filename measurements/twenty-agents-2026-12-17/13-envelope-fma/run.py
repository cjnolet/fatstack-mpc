from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'shared'))
import runner

base=(HERE.parent/'shared'/'baseline.cpp').read_text()
old='envelope+=(level>envelope?attack:release)*(level-envelope);'
new='envelope=std::fma(level>envelope?attack:release,level-envelope,envelope);'
assert base.count(old)==1
protocol={
 'hypothesis':'Isolated current-main Double envelope explicit fused recurrence backport; a precision/portability experiment, not Float envelope or time-constant retuning.',
 'single_change':{'old':old,'new':new},
 'unchanged':'Double envelope, level, attack and release; same branch comparison, coefficients, ratio, pow and audio graph.',
 'context':'Later independent H2 source contains this syntax, but no other H2 source is substituted.',
 'dataset':'All shared 141 selection records, including 114 exact current-main H0 golden checks.',
 'primary':'Every complete stereo recording; raw RMS/max <= H0 separately, no lost 1e-6 peak pass, finite all arrays. Any regression rejects promotion.',
 'compiler':'Shared runner explicit strict clang flags inhibit implicit contraction; std::fma requests a fused multiply-add despite -ffp-contract=off. Host native compile is not evidence of identical target MPC code generation.',
 'prohibited':'No alignment, trimming, normalization, gain fitting, averaging to hide regression, or held-out use.',
 'script_sha256':runner.sha(__file__),
}
runner.trial(HERE/'trial',base.replace(old,new),protocol)
