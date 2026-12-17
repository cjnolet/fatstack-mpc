from pathlib import Path
import sys,json,hashlib
HERE=Path(__file__).resolve().parent
SHARED=HERE.parent/'shared';sys.path.insert(0,str(SHARED))
import runner_store as runner
import perceptual
base=(SHARED/'baseline.cpp').read_text()
helper='''struct FloatColorCurrent {
    float b0=1,b1=0,b2=0,a1=0,a2=0;
    void assign(const Coefficients& c) {
        b0=float(c.b0);b1=float(c.b1);b2=float(c.b2);a1=float(c.a1);a2=float(c.a2);
    }
    Coefficients get() const { return {b0,b1,b2,a1,a2}; }
    void advance(const Coefficients& d) {
        b0+=float(d.b0);b1+=float(d.b1);b2+=float(d.b2);a1+=float(d.a1);a2+=float(d.a2);
    }
};
'''
candidate=base.replace('struct Biquad {',helper+'struct Biquad {',1)
candidate=candidate.replace('colorStart = colorEnd = {};','colorStart = colorEnd = {}; colorCurrent={}; colorDelta={0,0,0,0,0};',1)
old='''                if((frameCount&31u)==0) {
                    colorStart=colorEnd;
                    colorEnd=colorFilter(sampleRate,colorFrequencyState,colorGainState);
                }
                if(newActivation && n==0)
                    colorStart=colorEnd=colorFilter(sampleRate,colorFrequencyState,colorGainState);
                p[n].eq=interpolate(colorStart,colorEnd,double(frameCount&31u)/32);'''
new='''                if((frameCount&31u)==0) {
                    colorStart=colorEnd;
                    colorEnd=colorFilter(sampleRate,colorFrequencyState,colorGainState);
                    colorDelta={(colorEnd.b0-colorStart.b0)/32.,(colorEnd.b1-colorStart.b1)/32.,
                                (colorEnd.b2-colorStart.b2)/32.,(colorEnd.a1-colorStart.a1)/32.,
                                (colorEnd.a2-colorStart.a2)/32.};
                }
                if(newActivation && n==0) {
                    colorStart=colorEnd=colorFilter(sampleRate,colorFrequencyState,colorGainState);
                    colorCurrent.assign(colorEnd);
                    colorDelta={0,0,0,0,0};
                }
                p[n].eq=colorCurrent.get();
                colorCurrent.advance(colorDelta);'''
assert old in candidate;candidate=candidate.replace(old,new,1)
candidate=candidate.replace('Coefficients highpassInitial, colorStart, colorEnd;','Coefficients highpassInitial, colorStart, colorEnd;\n    FloatColorCurrent colorCurrent;\n    Coefficients colorDelta{0,0,0,0,0};',1)
protocol={
 'experiment':'07-float-coefficient-walk','candidate_count':1,'fit':'none; no tables, residue fitting, gain/alignment/normalization/trimming',
 'historical_family':'Deliberate reevaluation of V12 retained-double previous-target / five independent Float CURRENT. V12 coefficient-only graph used float(double(C)+D), contradicted C1 loop feedthrough and was rejected. This authorized declared variant uses C += float(D), not an exact replay; target/audio arithmetic remains baseline c655.',
 'prior_sources':['FATSTACK-build/fatstack-mpc/measurements/refinement-v12-2026-12-16/color-state-law/REPORT.md','FATSTACK-build/fatstack-mpc/measurements/refinement-v12-2026-12-16/color-state-law/PROPOSAL.md','fatstack-twenty-agents-20261217/07-color-residual/REPORT.md','fatstack-twenty-round2-20261217/EXPERIMENT-TABLE.md','fatstack-twenty-round3-20261217/REPORT.md'],
 'graph':'Global frameCount modulo32 unchanged. On every boundary: previousTarget=target; target=unchanged double RBJ; double delta=(target-previousTarget)/32 componentwise. Current five independent floats, emitted promoted to double, then each C += float(delta) under strict no contraction. Never reset current at boundary. First raw activation uses float(current RBJ target), P=T, D=0. Continue silence updates, unchanged global activation/block behavior. Unchanged double DF1 Color audio, HP, controls, gain/compressor/limiter helpers and wrapper.',
 'data':'All159 known selection/regression records; no new capture or unseen validation',
 'decision':'Frozen shared prospective proxy screen; old strict raw gate retained for provenance; no inaudibility claim',
 'outer_script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
 'perceptual_sha256':hashlib.sha256(Path(perceptual.__file__).read_bytes()).hexdigest(),
 'protocol_sha256':hashlib.sha256((HERE.parent/'PERCEPTUAL-PROTOCOL.md').read_bytes()).hexdigest(),
}
runner.trial(HERE/'trial',candidate,protocol)
p=perceptual.trial_scores(HERE/'trial')
assert hashlib.sha256(Path(__file__).read_bytes()).hexdigest()==protocol['outer_script_sha256']
assert hashlib.sha256(Path(perceptual.__file__).read_bytes()).hexdigest()==protocol['perceptual_sha256']
print(json.dumps({k:v for k,v in p.items() if k!='rows'}),flush=True)
