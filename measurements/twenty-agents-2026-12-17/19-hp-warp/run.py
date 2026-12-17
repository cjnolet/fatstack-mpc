from pathlib import Path
import sys,json,struct,hashlib
import numpy as np
ROOT=Path(__file__).resolve().parent
SHARED=ROOT.parent/'shared'
sys.path.insert(0,str(SHARED))
import runner
base=(SHARED/'baseline.cpp').read_text()
assert hashlib.sha256(base.encode()).hexdigest()=='bebedec73e662b133d753cf9fd158788d7734a311f5c66e1614b392fe77102dd'
helper='''// One measured96k analog transfer, mapped to all unmeasured rates.
Coefficients warpMeasuredHighpass(double rate, float b0, float a1, float a2) {
    constexpr double measuredRate=96000.;
    const double A=(1.-double(a1)+double(a2))/(4.*measuredRate*measuredRate);
    const double B=(1.-double(a2))/measuredRate;
    const double C=1.+double(a1)+double(a2);
    const double N=double(b0)/(measuredRate*measuredRate);
    const double K=2.*rate;
    const double d0=A*K*K+B*K+C;
    const float nb=static_cast<float>(N*K*K/d0);
    const float na1=static_cast<float>((-2.*A*K*K+2.*C)/d0);
    const float na2=static_cast<float>((A*K*K-B*K+C)/d0);
    return {nb,-2.f*nb,nb,na1,na2};
}
'''
candidate=base.replace('double colorFrequency(double color) {',helper+'double colorFrequency(double color) {')
needle='        measuredHpPhase[0]=measuredHpPhase[1]=0;'
replacement='''        if(!identifiedHpPair) {
            identifiedHpPair=4;
            const Coefficients first=warpMeasuredHighpass(sampleRate,
                fatstackMath::fromBits(0x3f7fc004),fatstackMath::fromBits(0xbfffbffd),fatstackMath::fromBits(0x3f7f8016));
            const Coefficients second=warpMeasuredHighpass(sampleRate,
                fatstackMath::fromBits(0x3f7fa00c),fatstackMath::fromBits(0xbfff9ffc),fatstackMath::fromBits(0x3f7f4039));
            measuredB0=first.b0;measuredA1=first.a1;measuredA2=first.a2;
            measuredSecondB0=second.b0;measuredSecondA1=second.a1;measuredSecondA2=second.a2;
        }

'''+needle
assert candidate.count(needle)==1
candidate=candidate.replace(needle,replacement)
records=runner.datasets()
fresh=json.loads((ROOT.parent.parent/'fatstack-parallel-round2-20261217/sample-rates/RECORDS.json').read_text())
for r in fresh:
    v=dict(r);v['id']='sample-rates/'+str(r['index'])+'/'+r['case']+'/'+r['probe'];v['cohort']='known-rate-selection';v['case']={'parameters':dict(zip(['Output','Fatness','Color','Gain'],r['initial']))};records.append(v)
coeffs=[]
def fl(bits):return struct.unpack('f',struct.pack('I',bits))[0]
for rate in [8000,44100,48000,88200,96000,192000,384000]:
 for bits in [(0x3f7fc004,0xbfffbffd,0x3f7f8016),(0x3f7fa00c,0xbfff9ffc,0x3f7f4039)]:
  b,a,c=map(fl,bits);A=(1-a+c)/(4*96000**2);B=(1-c)/96000;C=1+a+c;N=b/96000**2;K=2*rate;D=A*K*K+B*K+C
  bb=float(np.float32(N*K*K/D));aa=float(np.float32((-2*A*K*K+2*C)/D));cc=float(np.float32((A*K*K-B*K+C)/D));p=np.roots([1,aa,cc]);assert np.isfinite([bb,aa,cc]).all() and np.max(abs(p))<1
  coeffs.append({'rate':rate,'bits96':bits,'b0':bb,'a1':aa,'a2':cc,'pole_radius':float(np.max(abs(p)))})
runner.dump(ROOT/'COEFFICIENTS.json',coeffs)
protocol={'hypothesis':'Inverse bilinear measured96k two HP sections to one fixed analog transfer each, forward bilinear at offanchors; Float coefficients and existing measured FloatDFI kernel. No fitting. Main gain/Color/compressor/limiter unchanged.', 'scope':'Combined HP coefficient design and HP signal precision experiment; effects are not isolated.', 'anchors':'Established 44.1/48/96k source branches unchanged; complete H0/H1 words must match on anchors.', 'data':'shared141 plus known selection16, no heldout', 'gate':'Every raw RMS/max nonregression, finite stable tested coefficients, no lost passes, anchor word exact. No normalization/alignment/trimming.', 'script_sha256':runner.sha(__file__),'coefficient_sha256':runner.sha(ROOT/'COEFFICIENTS.json')}
result=runner.trial(ROOT/'trial',candidate,protocol,records)
for row in result['rows']:
 if row['rate'] in [44100,48000,96000]:assert row['models']['H0']['raw_sha256']==row['models']['H1']['raw_sha256']
runner.dump(ROOT/'ANCHOR-CHECK.json',{'exact':True,'records':sum(r['rate'] in [44100,48000,96000] for r in result['rows'])})
