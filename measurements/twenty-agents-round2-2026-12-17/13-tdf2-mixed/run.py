from pathlib import Path
import sys,hashlib,json
HERE=Path(__file__).resolve().parent
SHARED=HERE.parent/'shared'
sys.path.insert(0,str(SHARED))
import runner
base=(SHARED/'baseline.cpp').read_text()
s=base.replace('    void reset() { x1 = x2 = y1 = y2 = 0; }','    float colorZ1 = 0, colorZ2 = 0;\n    void reset() { x1 = x2 = y1 = y2 = 0; colorZ1 = colorZ2 = 0; }')
needle='    double process(double x) {\n'
method='''    // Mixed Color TDF2: round only the two stored audio states.
    double processColorMixed(double x) {
        const double y = c.b0 * x + static_cast<double>(colorZ1);
        const double nextZ1 = c.b1 * x - c.a1 * y + static_cast<double>(colorZ2);
        const double nextZ2 = c.b2 * x - c.a2 * y;
        colorZ1 = static_cast<float>(nextZ1);
        colorZ2 = static_cast<float>(nextZ2);
        return y;
    }

'''
assert s.count(needle)==1
s=s.replace(needle,method+needle)
needle=':filters[ch][stage].process(a[ch][n]);'
assert s.count(needle)==1
s=s.replace(needle,':stage==2?filters[ch][stage].processColorMixed(a[ch][n])\n                        :filters[ch][stage].process(a[ch][n]);')
(HERE/'candidate.cpp').write_text(s)
protocol={'hypothesis':'Color mixed TDF2 with float stored z1/z2 only; double coefficients/input/products/output; no FMA. HP direct form roles and all parameter/control/idle helpers preserved.', 'selection':'all shared159 currentmain known regression records, not independent unseen validation','acceptance':'all finite; every current H0 golden bit exact; no individual complete fullraw RMS or peak regression and no lost 1e-6FS pass','fitting':'none; one fixed candidate; no post-output adjustment','prior_review':['earlier20 EXPERIMENT-TABLE.md','earlier20 07-color-residual REPORT.md','v15 exact-color-tdf2 REPORT.md (fixed Float coefficients/FMA graph; conditional rejection)','v6 trial_color_precision_v6.py (Float DFI/FMA)','v4 research_color_v4.py (coefficient generation)'],'distinction':'Mixed precision TDF2 rounds only stored Color states. Prior pure Float TDF2/FMA and double residual/DFI graphs differ.','run_script_sha256':runner.sha(__file__)}
runner.dump(HERE/'PRE-OUTPUT-FREEZE.json',{'candidate_sha256':runner.sha(HERE/'candidate.cpp'),'run_script_sha256':runner.sha(__file__),'shared_runner_sha256':runner.sha(SHARED/'runner.py'),'protocol':protocol})
runner.trial(HERE/'trial',s,protocol)
