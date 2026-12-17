from pathlib import Path
import sys
O=Path(__file__).resolve().parent
sys.path.insert(0,str(O.parent/'shared'))
import runner
base=(O.parent/'shared/baseline.cpp').read_text()
old='        const double fatness=std::clamp(value(1)*.01,0.0,1.0);'
new='''        const float normalizedF = getNormalised(1);
        const double fatness=std::isfinite(normalizedF)
            ? std::clamp(static_cast<double>(normalizedF),0.0,1.0) : 0.0;'''
assert base.count(old)==1
protocol={
 'hypothesis':'Decode Fatness directly from finite/clamped SDK getNormalised(1), bypassing only final SDK float percent toPlain then double *.01.',
 'candidate_count':1,
 'unchanged':'Makeup/threshold formulas and arithmetic, coefficient graph, smoothing, clocks, audio, ranges, input adapter, Gain and Color.',
 'normalization':'JSON host normalized request first becomes float32; desktop adapter computes float fma(100,n,0), SDK set normalizes /100 in float. getNormalised is this stored float, not original JSON double or necessarily original host float.',
 'reference_assumption':'Reference WAVs use their retained original public normalized controls/history. Reference internal normalization is unknown; no claim it uses our SDK roundtrip. Candidate examines stored SDK-normalized target, without changing incoming adapter.',
 'selection':'Shared141 retained known data; not unseen validation.',
 'gate':'Every record full stereo peak/RMS must not increase and no 1e-6 pass lost; finite; exact114 current-main H0 golden outputs.',
 'prior_work':'Read current reference matching policy, prior 01 Gain mapping report and v9 gain-audit report, plus SDK mapping and shared bridge. Prior Gain FMA/inverse/range fixes are not imported; this isolates Fatness final decode.',
 'prohibited':'No fitting, alignment, trimming, per-value corrections, shared source/product/Git/device changes.',
}
runner.trial(O,base.replace(old,new),protocol)
