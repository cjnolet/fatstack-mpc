from pathlib import Path
import sys
O=Path(__file__).resolve().parent
sys.path.insert(0,str(O.parent/'shared'))
import runner
base=(O.parent/'shared/baseline.cpp').read_text()
old='        const double color=std::clamp(value(2)*.01,0.0,1.0);'
new='''        const float normalizedColor = getNormalised(2);
        const double color=std::isfinite(normalizedColor)
            ? std::clamp(static_cast<double>(normalizedColor),0.0,1.0) : 0.0;'''
assert base.count(old)==1
protocol={
 'hypothesis':'Decode Color directly from finite/clamped SDK getNormalised(2), bypassing SDK float percent toPlain then double *.01.',
 'candidate_count':1,
 'unchanged':'Color gain/frequency/knee equations and arithmetic; Fatness/Gain decode, parameter ranges, filters/audio, smoothing and 32-phase clock, input adapter.',
 'finite_fallback':'Color default is zero, so nonfinite normalized values decode to zero.',
 'selection':'Shared141 retained known data; not unseen validation.',
 'gate':'Every record full stereo peak/RMS must not increase and no 1e-6 pass lost; finite; exact114 current-main H0 golden outputs.',
 'distinctness':'Direct Color normalized target decode only; neither Fatness decode, Float trig nor endpoint quantization.',
 'prohibited':'No fitting, alignment, trimming, tables, shared source/product/Git/device changes.',
}
runner.trial(O,base.replace(old,new),protocol)
