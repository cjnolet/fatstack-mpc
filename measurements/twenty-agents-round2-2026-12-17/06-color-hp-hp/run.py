from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'shared'))
import runner
source=(HERE.parent/'shared'/'baseline.cpp').read_text()
old='''            for(int stage=0;stage<3;++stage) {
                const bool awake=idleGates[stage].begin(a[0],a[1],count);'''
new='''            // Role indices remain HP1=0, HP2=1, Color=2; only traversal changes.
            constexpr int filterOrder[3]={2,0,1};
            for(int orderIndex=0;orderIndex<3;++orderIndex) {
                const int stage=filterOrder[orderIndex];
                const bool awake=idleGates[stage].begin(a[0],a[1],count);'''
assert source.count(old)==1
candidate=source.replace(old,new)
protocol={
 'name':'Color -> HP1 -> HP2 filter traversal with fixed indexed roles',
 'hypothesis':'Changing physical cascade order can change float rounding and independent stage activity/wake behavior despite mathematical LTI commutation.',
 'frozen_change':'Replace only filter traversal with role order [2,0,1]. Indexed filters, gates, hp coefficients, startup phases, controls, and all shortwake helpers remain assigned to the same roles.',
 'prior_scope_review':'Prior20 table reviewed: HP rate warp, Color numerical realizations, and shortwake recovery; none tests this cascade traversal. Agent05 separately tests HP1 -> Color -> HP2.',
 'records':'all shared159 reused selection/regression records; no independent unseen claim',
 'acceptance':'all finite; all159 H0 goldens bit exact; every raw full RMS and peak nonregression; no lost 1e-6 FS pass; any regression rejects',
 'tuning':'One fixed candidate, no fitting, no alignment/normalization/trimming; no post-output revision.'
}
runner.trial(HERE/'trial',candidate,protocol)
