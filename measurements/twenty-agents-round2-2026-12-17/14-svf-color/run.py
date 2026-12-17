from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'shared'))
import runner
base=(HERE.parent/'shared/baseline.cpp').read_text()
old='''    double process(double x) {
'''
new='''    // Color-only trapezoidal state-variable realization, binary64 states.
    double processColorSvf(double x) {
        const double plus = 1 + c.a1 + c.a2;
        const double minus = 1 - c.a1 + c.a2;
        const double g = std::sqrt(plus / minus);
        const double k = 2 * (1 - c.a2) / std::sqrt(plus * minus);
        const double svA1 = 1 / (1 + g * (g + k));
        const double svA2 = g * svA1;
        const double svA3 = g * svA2;
        const double v3 = x - y2;
        const double v1 = svA1 * y1 + svA2 * v3;
        const double v2 = y2 + svA2 * y1 + svA3 * v3;
        y1 = 2 * v1 - y1;
        y2 = 2 * v2 - y2;
        const double m1 = (c.b0 - 1) / svA2;
        return x + m1 * v1;
    }

    double process(double x) {
'''
assert base.count(old)==1
candidate=base.replace(old,new)
old='''                        :filters[ch][stage].process(a[ch][n]);'''
new='''                        :(stage==2 ? filters[ch][stage].processColorSvf(a[ch][n])
                                   : filters[ch][stage].process(a[ch][n]));'''
assert candidate.count(old)==1
candidate=candidate.replace(old,new)
protocol={
 'name':'Double TPT/SVF Color from instantaneous existing normalized ramps',
 'candidate_count':1,'dataset':'all shared159 known SELECTION/regression records',
 'strict_gate':'All fullraw RMS/peak nonregression, no lost1e-6pass, finite, every H0 golden exact',
 'frozen_before_outputs':True,
 'change':'Only Color audio realization: y1/y2 are double integrator states, derive g,k,svA1/2/3 and bell residual m1 from existing instantaneous c; HP and all targets/clocks/smoothers/idle helpers unchanged.',
 'no_fitting':'No fitted corrections or modified parameters; one precise candidate.',
 'prior_review':['prior20/07-color-residual/REPORT.md','v15/exact-color-tdf2/REPORT.md','prior20/EXPERIMENT-TABLE.md'],
 'limits':'Fixed-coefficient real-arithmetic transfer equivalence requires b1=a1,b2=1+a2-b0; independent coefficient rounding is projected. Finite arithmetic differs. Time-varying TPT fixed-state realization is not claimed algebraically equivalent to time-varying DFI.',
}
runner.trial(HERE/'trial',candidate,protocol)
