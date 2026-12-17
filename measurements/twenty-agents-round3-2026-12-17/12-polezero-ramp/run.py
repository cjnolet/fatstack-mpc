from pathlib import Path
import sys,json,hashlib
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'shared'))
import runner_store as runner
base=(ROOT.parent/'shared/baseline.cpp').read_text()
needle='struct Biquad {'
addition='''// Color-only root-coordinate ramp; original interpolation handles degenerate roots.
Coefficients interpolateColorRoots(const Coefficients& a, const Coefficients& b, double t) {
    if(t==0) return a;
    if(t==1) return b;
    if(a.b0==b.b0 && a.b1==b.b1 && a.b2==b.b2 && a.a1==b.a1 && a.a2==b.a2) return a;
    auto roots=[](const Coefficients& c, double& rp, double& tp, double& rz, double& tz) {
        if(!(c.a2>0) || c.b0==0 || !(c.b2/c.b0>0)) return false;
        rp=std::sqrt(c.a2); rz=std::sqrt(c.b2/c.b0);
        const double cp=-c.a1/(2*rp), cz=-c.b1/(2*c.b0*rz);
        if(!std::isfinite(rp) || !std::isfinite(rz) || !(std::abs(cp)<1) || !(std::abs(cz)<1)) return false;
        tp=std::acos(cp);tz=std::acos(cz);
        return std::isfinite(tp) && std::isfinite(tz);
    };
    double arp,atp,arz,atz,brp,btp,brz,btz;
    if(!roots(a,arp,atp,arz,atz) || !roots(b,brp,btp,brz,btz)) return interpolate(a,b,t);
    const double rp=std::exp(std::log(arp)+t*(std::log(brp)-std::log(arp)));
    const double rz=std::exp(std::log(arz)+t*(std::log(brz)-std::log(arz)));
    const double tp=atp+t*(btp-atp),tz=atz+t*(btz-atz);
    const double b0=a.b0+t*(b.b0-a.b0);
    return {b0,-2*b0*rz*std::cos(tz),b0*rz*rz,-2*rp*std::cos(tp),rp*rp};
}
'''
assert base.count(needle)==1
candidate=base.replace(needle,addition+needle)
old='p[n].eq=interpolate(colorStart,colorEnd,double(frameCount&31u)/32);'
assert candidate.count(old)==1
candidate=candidate.replace(old,'p[n].eq=interpolateColorRoots(colorStart,colorEnd,double(frameCount&31u)/32);')
protocol={'mechanism':'Color only normalized coefficient 32-frame ramp in conjugate pole/zero coordinates; logarithmic radius, linear angle, direct linear b0. Exact endpoint and identical coefficient return; original normalized coefficient interpolation when either endpoint has nonfinite, real, zero or degenerate roots.','target_state_kernel_timing':'unchanged; HP interpolation untouched','prior_scope':'round1 smoothstep timing and log-frequency smoother, round2 SVF persistent-state transform are distinct; tables and older measurement report search reviewed before freeze.','records':'all159 known shared selection/regression records; no unseen validation or fitting','strict':'all finite, all159 exact current H0 goldens, every record RMS and peak nonregression, no lost1e-6 pass, at least one RMS improvement','engineering':'all finite, all159 exact H0 goldens, no lost1e-6 pass, each RMS and peak increase <=1e-6 FS, at least one nonsilent H0 RMS>1e-5 record improves BOTH RMS and peak >=1%; exact negative controls','negative_controls':'Color identically zero throughout complete record and no Color events => H0/H1 native outputs exact; silence => exact; exact interpolation endpoints and equal coefficient pairs preserve source coefficient values','scoring':'full raw stereo startup silence automation tails; no alignment normalization trimming gain lookup or target fitting'}
(ROOT/'PROTOCOL.json').write_text(json.dumps(protocol,indent=2)+'\n')
(ROOT/'candidate.cpp').write_text(candidate)
files=[Path(__file__).resolve(),ROOT/'PROTOCOL.json',ROOT/'candidate.cpp']
(ROOT/'OUTER-FROZEN-BEFORE.json').write_text(json.dumps({'before_candidate_execution':True,'files':{str(p):runner.sha(p) for p in files}},indent=2)+'\n')
runner.trial(ROOT/'trial',candidate,protocol)
