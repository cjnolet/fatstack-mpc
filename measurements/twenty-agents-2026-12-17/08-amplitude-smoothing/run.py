from pathlib import Path
import sys,json,hashlib
OUT=Path(__file__).resolve().parent
SHARED=OUT.parent/'shared'
sys.path.insert(0,str(SHARED))
import runner
base=(SHARED/'baseline.cpp').read_text()
s=base
subs=[
('Coefficients colorFilter(double rate, double frequency, double gainDb)', 'Coefficients colorFilter(double rate, double frequency, double powerGain)'),
('const double amplitude = std::pow(10.0, gainDb / 40);', 'const double amplitude = std::sqrt(powerGain);'),
('colorGainState = 0; inputGainState = 0;', 'colorPowerState = 1; inputGainState = 0;'),
('const double targetFrequency=colorFrequency(color), targetColorGain=8*color;', 'const double targetFrequency=colorFrequency(color), targetColorGain=8*color;\n        const float targetColorPower=static_cast<float>(std::pow(10.0, static_cast<float>(targetColorGain) / 20.0));'),
('colorGainState=smoothFloat(colorGainState,static_cast<float>(targetColorGain),controlDecay);', 'colorPowerState=smoothFloat(colorPowerState,targetColorPower,controlDecay);'),
('colorFilter(sampleRate,colorFrequencyState,colorGainState)', 'colorFilter(sampleRate,colorFrequencyState,colorPowerState)'),
('colorGainState = 0, makeupDbState', 'colorPowerState = 1, makeupDbState')]
for a,b in subs:
 assert a in s,a
 s=s.replace(a,b)
assert 'colorGainState' not in s
prior=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/tools/research_color_transient_v6.py')
protocol={
 'hypothesis':'One conventional distinct state-coordinate alternative: smooth Float power gain P=A^2=10^(gainDb/20), reset P=1; RBJ amplitude sqrt(P).',
 'prior_review':'v6 research_color_transient_v6.py mode2 already smooths Float linear RBJ amplitude with reset1, FMA/snap and global32 interpolation in feedthrough diagnostics. Therefore original linear-amplitude coordinate is not novel; this trial uses linear power-gain coordinate, not target quantization only. Searches of retained tools/measurement notes found no exact Color power-state candidate.',
 'prior_source':str(prior),'prior_sha256':runner.sha(prior),
 'precision_caveat':'This is state-coordinate plus Float target/storage precision. Target P=float(pow(10,double(float(8*color))/20)); coefficient A=sqrt(double(P)). This converges to the same mathematical response but not exactly baseline Double pow(gainFloat/40) words; do not claim bitwise same steady target.',
 'fixed':'Existing recovered Float controlDecay, std::fma and stagnation snap; control update clock; frequency path; alpha/BW1.893; coefficient normalization, 32 interpolation, wake/sleep, audio and all other controls.',
 'fit':'None. One candidate. No alignment, fitting, trimming, normalization or correction tables.',
 'evaluation':'All141 complete raw stereo records, including critical18 matched Gain0 Color25/100 and114 main anchors; exact H0 golden parity mandatory. Shared runner strict gate.',
 'script_sha256':runner.sha(__file__)
}
runner.trial(OUT/'trial-complete',s,protocol)
