from pathlib import Path
import sys,json,hashlib
HERE=Path(__file__).resolve().parent
SHARED=HERE.parent/'shared'
sys.path.insert(0,str(SHARED))
import runner
base=(SHARED/'baseline.cpp').read_text()
helper='''// Precision-only off-anchor design; physical interpolation remains unchanged.
Coefficients highpassFloatDesign(double rate, double frequency, double q) {
    const float fs = static_cast<float>(rate);
    const float hz = static_cast<float>(frequency);
    const float quality = static_cast<float>(q);
    const float w = 2.f * static_cast<float>(pi) * std::min(hz, fs * .499999f) / fs;
    const float cosine = std::cos(w);
    const float alpha = std::sin(w) / (2.f * quality);
    const float scale = 1.f / (1.f + alpha);
    return {(1.f + cosine) * .5f * scale, -(1.f + cosine) * scale,
            (1.f + cosine) * .5f * scale, -2.f * cosine * scale, (1.f - alpha) * scale};
}
'''
candidate=base.replace('double colorFrequency(double color) {',helper+'double colorFrequency(double color) {')
old='''        highpassTarget[0] = highpass(sampleRate, parameters[0], parameters[1]);
        highpassTarget[1] = highpass(sampleRate, parameters[2], parameters[3]);'''
new='''        const bool anchorHp = std::abs(sampleRate-44100.)<.5 || std::abs(sampleRate-48000.)<.5 || std::abs(sampleRate-96000.)<.5;
        highpassTarget[0] = anchorHp ? highpass(sampleRate, parameters[0], parameters[1]) : highpassFloatDesign(sampleRate, parameters[0], parameters[1]);
        highpassTarget[1] = anchorHp ? highpass(sampleRate, parameters[2], parameters[3]) : highpassFloatDesign(sampleRate, parameters[2], parameters[3]);'''
assert candidate.count(old)==1
candidate=candidate.replace(old,new)
(HERE/'candidate.cpp').write_text(candidate)
source=Path('/Users/cnolet/Documents/New project 2/fatstack-parallel-round2-20261217/sample-rates/RECORDS.json')
extra=[]
for r in json.loads(source.read_text()):
    extra.append({'id':f"sample-rates/{r['index']:02d}/{r['rate']}/{r['case']}/{r['probe']}", 'cohort':'known_sample_rates_anchor' if r['anchor_control'] else 'known_sample_rates_offanchor','rate':r['rate'],'block':r['block'],'input':r['input'],'reference':r['reference'],'case':{'name':r['case'],'parameters':dict(zip(['Output','Fatness','Color','Gain'],r['initial']))}})
protocol={'hypothesis':'Float RBJ HP design from unchanged double-interpolated physical parameters, only outside anchor windows. Existing double HP state/audio realization retained. No fit.', 'precision':'Inputs cast float; w, sin/cos, alpha, scale and coefficients float. Native std::sin/cos float overloads. Anchor branch and highpassInitial unmodified.', 'selection':'All 175 records are known reused selection/regression data; no independent validation.', 'gate':'All finite, 159 exact current H0 goldens plus 16 fresh H0 goldens; every complete raw RMS and peak nonregression; no lost 1e-6FS pass.', 'candidate_sha256':runner.sha(HERE/'candidate.cpp'),'run_script_sha256':runner.sha(__file__),'source_records_sha256':runner.sha(source),'freeze_order':'Candidate and this protocol frozen before any render. Fresh compiled H0-only pass supplies 16 extra goldens; candidate outputs generated only in final trial.'}
runner.dump(HERE/'PROTOCOL.json',protocol)
runner.dump(HERE/'PRE-OUTPUT-FREEZE.json',{'files':{str(p):runner.sha(p) for p in [HERE/'candidate.cpp',HERE/'run.py',HERE/'PROTOCOL.json',source,SHARED/'baseline.cpp',SHARED/'runner.py',SHARED/'bridge.cpp',SHARED/'FastApproxMath.h']},'candidate_outputs_yet':False})
# Both sides intentionally H0 here: build fresh baseline outputs, never old H2.
runner.trial(HERE/'fresh-h0',base,{**protocol,'role':'Current c655 baseline only; H1 intentionally equals H0; no candidate output.'},extra)
for i,r in enumerate(extra):r['golden']=str(HERE/'fresh-h0'/'audio'/'H0'/f'{i:03d}.npy')
runner.trial(HERE/'trial',candidate,protocol,runner.datasets()+extra)
