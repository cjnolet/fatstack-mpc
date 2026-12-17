from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'shared'))
import runner
base=(HERE.parent/'shared/baseline.cpp').read_text()
old='''    double process(double x) {
'''
new='''    // Color only: y1/y2 store residual z=y-x, not output history.
    double processColorResidual(double x) {
        const double z = (c.b0 - 1) * x + (c.b1 - c.a1) * x1
            + (c.b2 - c.a2) * x2 - c.a1 * y1 - c.a2 * y2;
        x2 = x1; x1 = x; y2 = y1; y1 = z;
        return x + z;
    }

    double process(double x) {
'''
assert base.count(old)==1
candidate=base.replace(old,new)
old2='''                        :filters[ch][stage].process(a[ch][n]);'''
new2='''                        :stage==2?filters[ch][stage].processColorResidual(a[ch][n])
                        :filters[ch][stage].process(a[ch][n]);'''
assert candidate.count(old2)==1
candidate=candidate.replace(old2,new2)
runner.trial(HERE/'trial-complete',candidate,{
 'hypothesis':'One general binary64 Color audio residual realization y=x+z; z=(b0-1)x+(b1-a1)x1+(b2-a2)x2-a1*z1-a2*z2.',
 'scope':'Only Color audio realization changes. HP/raw audio/controls, target coefficient law and 32-frame schedule stay source identical. Existing reset clears residuals. No fitted constants or exact-unity branch.',
 'distinction':'Prior DFI/TDF2 concern alternate full-output audio histories and operation graphs; v16 coupled-current concerns Float three-coordinate coefficient accumulation/reconstruction and target K. Here coefficients and their interpolation are unchanged; residual is double audio state only. Agent03 exact-unity branch differs because this recurrence applies for every Color setting.',
 'gate':'Every complete raw stereo RMS and max nonregression, no lost 1e-6 FS passes; all finite; 114 cached current-main H0 anchors bit exact. 141 records selection only.',
 'prior_review':['refinement-v16-2026-12-16/color-mechanism-review/PROPOSAL.md','refinement-v16-2026-12-16/color-mechanism-review/REPORT-CORRECTED.md'],
 'candidate_count':1,
})
