from pathlib import Path
import sys,json,hashlib
HERE=Path(__file__).resolve().parent
SHARED=HERE.parent/'shared'
sys.path.insert(0,str(SHARED))
import runner_store,perceptual
base=(SHARED/'baseline.cpp').read_text()
old='    void reset() { x1 = x2 = y1 = y2 = 0; }'
new='''    double dry1 = 0, dry2 = 0, residual1 = 0, residual2 = 0;
    void reset() { x1 = x2 = y1 = y2 = 0; dry1 = dry2 = residual1 = residual2 = 0; }

    double processColorResidual(double x) {
        const double residual = (c.b0 - 1) * x + (c.b1 - c.a1) * dry1
            + (c.b2 - c.a2) * dry2 - c.a1 * residual1 - c.a2 * residual2;
        dry2 = dry1; dry1 = x;
        residual2 = residual1; residual1 = residual;
        return x + residual;
    }'''
assert base.count(old)==1
candidate=base.replace(old,new)
old=':filters[ch][stage].process(a[ch][n]);'
new=':stage==2?filters[ch][stage].processColorResidual(a[ch][n]):filters[ch][stage].process(a[ch][n]);'
assert candidate.count(old)==1
candidate=candidate.replace(old,new)
protocol={
 'experiment':'10-residual-color',
 'hypothesis':'Deliberate perceptual reevaluation of prior round1/07 residual Color, not a novel untested graph. General binary64 residual DF1 with separate dry and residual histories. Constant transfer is algebraically equivalent; prescribed time-varying coefficients remain unchanged.',
 'candidate_count':1,'fit':'None; no per-setting unity correction, gain fit, alignment, normalization, trimming, or retuning.',
 'preserved':'All coefficients/targets/interpolation, HP, gain, compressor, limiter, gate timing, 17 IDs/UI/ranges/presets, 1x and wrapper32frames unchanged.',
 'selection':'All159 known current records; not independent validation.',
 'primary':'Fullraw native RMS/peak and exact H0 golden reproduction via strict runner_store.',
 'proxy':'Immutable shared/perceptual.py; shared frozen screening resolutions; no audibility certificate.',
 'history':'Prior round1/07 rejected with 50 RMS regressions among141; preserved historically. Read all3 earlier experiment tables and prior residual report.',
 'method_sha256':runner_store.sha(SHARED/'perceptual.py')}
runner_store.dump(HERE/'OUTER-FROZEN-BEFORE.json',{'before_candidate_outputs':True,'files':{str(p):runner_store.sha(p) for p in [Path(__file__),SHARED/'perceptual.py',SHARED/'runner_store.py',SHARED/'baseline.cpp',HERE.parent/'COMMON.md',HERE.parent/'PERCEPTUAL-PROTOCOL.md']},'candidate_sha256':hashlib.sha256(candidate.encode()).hexdigest(),'protocol':protocol})
runner_store.trial(HERE/'trial',candidate,protocol)
p=perceptual.trial_scores(HERE/'trial')
print(json.dumps({k:v for k,v in p.items() if k!='rows'}),flush=True)
