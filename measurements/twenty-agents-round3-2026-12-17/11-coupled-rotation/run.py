from pathlib import Path
import sys,json,hashlib
import numpy as np
from scipy.signal import lfilter
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'shared'))
import runner_store as runner

def fixed_check():
    rng=np.random.default_rng(1103);x=rng.normal(0,.1,4096)
    cases=[(.8,-.3,.15,-1.2,.55),(1.2,.15,-.1,-.4,.7),(.6,.2,.3,.4,.5)]
    rows=[]
    for b0,b1,b2,a1,a2 in cases:
        alpha=-a1/2;beta=np.sqrt(a2-alpha*alpha);u=v=0.;out=[]
        cu=b1-b0*a1+(b2-b0*a2)*alpha/a2;cv=(b2-b0*a2)*beta/a2
        for z in x:
            out.append(b0*z+cu*u+cv*v)
            u,v=alpha*u-beta*v+z,beta*u+alpha*v-alpha/beta*z
        ref=lfilter([b0,b1,b2],[1,a1,a2],x);err=float(np.max(np.abs(ref-out)))
        assert err<1e-12,err
        rows.append({'coefficients':[b0,b1,b2,a1,a2],'max_abs_FS':err,'samples':len(x)})
    runner.dump(D/'ALGEBRA-CHECK.json',{'generic_fixed_biquads':rows,'scope':'zero initial states; fixed coefficients only; deterministic seed1103; no reference or candidate trial outputs'})
fixed_check()
base=(D.parent/'shared/baseline.cpp').read_text()
old='    void reset() { x1 = x2 = y1 = y2 = 0; }'
new='''    double rotationU = 0, rotationV = 0;
    void reset() { x1 = x2 = y1 = y2 = rotationU = rotationV = 0; }
    double processRotation(double x) {
        const double alpha = -c.a1 * .5;
        const double betaSquared = c.a2 - alpha * alpha;
        // Identity needs no rotating state; near-real poles make alpha/beta ill-conditioned.
        if ((c.b0 == 1 && c.b1 == c.a1 && c.b2 == c.a2)
            || !(c.a2 > 1e-12 && betaSquared > 1e-12)) {
            rotationU = rotationV = 0;
            return process(x);
        }
        const double beta = std::sqrt(betaSquared);
        const double residual = c.b2 - c.b0 * c.a2;
        const double cu = c.b1 - c.b0 * c.a1 + residual * alpha / c.a2;
        const double cv = residual * beta / c.a2;
        const double y = c.b0 * x + cu * rotationU + cv * rotationV;
        const double nextU = alpha * rotationU - beta * rotationV + x;
        const double nextV = beta * rotationU + alpha * rotationV - alpha / beta * x;
        rotationU = nextU; rotationV = nextV;
        // Actual input/output histories allow original DF1 fallback on degeneracy.
        x2 = x1; x1 = x; y2 = y1; y1 = y;
        return y;
    }'''
assert base.count(old)==1
candidate=base.replace(old,new)
old=':filters[ch][stage].process(a[ch][n]);'
assert candidate.count(old)==1
candidate=candidate.replace(old,':stage==2 ? filters[ch][stage].processRotation(a[ch][n]) : filters[ch][stage].process(a[ch][n]);')
(D/'candidate.cpp').write_text(candidate)
protocol={'experiment':'11 double coupled rotation Color','mechanism':'u=alpha*u-beta*v+x;v=beta*u+alpha*v-alpha/beta*x with simultaneous old states; y=b0*x+cu*u+cv*v before state update','precision':'all double, no explicit FMA; strict runner flags','equivalence':'generic fixed normalized transfer, zero/equivalent initial state only. Retain rotation coordinates across coefficient variation, no similarity remapping.','degeneracy':'Exact numerator=denominator identity or a2<=1e-12 or betaSquared<=1e-12 uses original DF1 and clears rotation coordinates. Avoid division by zero or ill-conditioned near-real pole; entering rotation starts zero after fallback. DF1 actual x/y histories tracked while rotating.','unchanged':'HP, coefficient targets/clocks/interpolation, long/short idle helpers, parameters, latency','negative_control':'Records with initial Color=0 and no event changing Color retain original DF1 bit exact','prior_scope':'Both earlier tables; round2 12DF1mixed,13TDF2mixed,14doubleTPTSVF exact reports; round1 07residual report. Rotation coordinates differ from those audio histories and from v16 coupled coefficient accumulation.','strict_gate':'all159 exact H0goldens, finite, every-record RMS/peak nonregression, no lost1e-6 peak pass, some improvement','engineering_screen':'all159 exact H0goldens, finite, no lost1e-6 peak pass; every-record RMS/peak error increase <=1e-6FS; >=1 nonsilent H0RMS>1e-5 record improves both RMS and peak >=1%; exact negative controls','selection_only':True,'audio':'all fullraw stereo; no trimming/alignment/normalization/fitting'}
runner.dump(D/'PROTOCOL.json',protocol)
runner.dump(D/'PRE-OUTPUT-FREEZE.json',{'files':{str(p):runner.sha(p) for p in [Path(__file__),D/'candidate.cpp',D/'PROTOCOL.json',D/'ALGEBRA-CHECK.json',D.parent/'shared/runner_store.py']},'before_candidate_execution':True})
result=runner.trial(D/'trial',candidate,protocol)
