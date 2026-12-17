from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'shared'))
import runner
base=(ROOT.parent/'shared/baseline.cpp').read_text()
old='    const double alpha = sine * std::sinh((std::log(2.0) / 2) * 1.893 * w / sine);'
new='''    // Isolated public fastapprox sinh realization; BSD-3-Clause notice in FastApproxMath.h.
    const double sinhArgument = (std::log(2.0) / 2) * 1.893 * w / sine;
    const float exponent = static_cast<float>(sinhArgument / std::log(2.0));
    const float positive = fatstackMath::exp2(exponent);
    const float negative = fatstackMath::exp2(-exponent);
    const float sinhApproximation = (positive - negative) * .5f;
    const double alpha = sine * static_cast<double>(sinhApproximation);'''
assert base.count(old)==1
candidate=base.replace(old,new)
protocol={
 'hypothesis':'One isolated public fastapprox Float exp2 realization of Color alpha sinh; existing main BW1.893 retained.',
 'formula':'x=Double((log(2)/2)*1.893*w/sin(w)); p=Float(x/log(2)); ep=fastapprox_exp2(p); em=fastapprox_exp2(-p); s=Float((ep-em)*0.5f); alpha=Double(s)*Double sin(w)',
 'scope':'Only exponent boundary, public exp2 approximation, Float subtraction/half and promotion change. Double sin/cos, amplitude, denominator, coefficients, state, clock and physical controls retained. Not all-Float coefficients.',
 'license':'Paul Mineiro fastapprox revision259f553d6f8463e4cb4ad5d0275bf2960ae98e41 BSD-3-Clause, full notice retained in frozen FastApproxMath.h; public constants unchanged.',
 'prior_review':'V6 EXHAUSTIVE-SINH-BOUNDS/DECLARATION exclude standard/public fastsinh/fastersinh under BW1.9 conditional C1 coefficient enclosure. This isolated main BW1.893 audio selection test does not undo that result, identify proprietary sinh, or use conditional coefficient values for fitting.',
 'selection':'One candidate; all141 records are existing selection data, not unseen validation. No fitting/alignment/trim/output-gain corrections.',
 'gate':'Each complete raw stereo RMS and peak must not regress; no lost 1e-6 pass; finite arrays; H0 exactly reproduce114 main golden caches. Any regression rejects.',
 'artifacts':'Native audio/H0/NNN.npy and audio/H1/NNN.npy indexed in RECORDS.json; RESULTS.json each raw RMS/max, SUMMARY.json counts. Source/protocol/input/ref/golden/header hashes frozen before build or output.',
}
runner.trial(ROOT/'trial',candidate,protocol)
