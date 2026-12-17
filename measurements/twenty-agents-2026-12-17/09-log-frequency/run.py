from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'shared'))
import runner
out=Path(__file__).resolve().parent
base=(ROOT/'shared/baseline.cpp').read_text()
c=base.replace('colorFrequencyState', 'colorLog2FrequencyState')
c=c.replace('colorLog2FrequencyState = 40;', 'colorLog2FrequencyState = std::log2(40.f);')
c=c.replace('colorLog2FrequencyState = 40,', 'colorLog2FrequencyState = std::log2(40.f),')
c=c.replace('const double targetFrequency=colorFrequency(color), targetColorGain=8*color;', 'const double targetFrequency=colorFrequency(color), targetColorGain=8*color;\n        const float targetLog2Frequency=std::log2(static_cast<float>(targetFrequency));')
c=c.replace('colorLog2FrequencyState=smoothFloat(colorLog2FrequencyState,static_cast<float>(targetFrequency),controlDecay);', 'colorLog2FrequencyState=smoothFloat(colorLog2FrequencyState,targetLog2Frequency,controlDecay);\n                const float colorFrequencyHz=colorLog2FrequencyState==targetLog2Frequency\n                    ? static_cast<float>(targetFrequency)\n                    : static_cast<float>(std::exp2(static_cast<double>(colorLog2FrequencyState)));')
c=c.replace('colorFilter(sampleRate,colorLog2FrequencyState,colorGainState)', 'colorFilter(sampleRate,colorFrequencyHz,colorGainState)')
assert c!=base
protocol={'hypothesis':'Replace linear-Hz Float Color frequency state by Float log2-Hz state; convert smoothed coordinate to Float Hz for the unchanged Double RBJ target. Exact target coordinate returns original target Hz to preserve steady requested center.', 'precision':'Frequency state and log2 target remain Float; Float std::log2 input/output. New inverse uses Double std::exp2 then rounds to Float Hz, matching original Float Hz storage precision; no existing Double coefficients or target center formula changed.', 'timing':'Existing recovered 10ms controlDecay, explicit Float FMA/stagnation snap, global32 coefficient update/interpolation, activation all unchanged.', 'reset':'Float std::log2(40.f) in member and reset.', 'prior_review':['sample-accuracy-2026-12-14/linear/README.md: frequency/gain Float FMA snap with exact decay anchors; steady controls snap to exact target; prior supports linear-Hz, not log coordinates','sample-accuracy-2026-12-14/color-schedule/README.md: global32 phase and unchanged coefficient formula favored against per-host scheduling','sample-accuracy-2026-12-15/linear-v3/README.md: prior coefficient grids retain linear-Hz Float FMA controls; this is a coordinate alternative, not a rerun of a coefficient grid'], 'selection_only':True,'fit_alignment_trim_gain_correction':False, 'gate':'Every fullraw RMS/peak nonregression and no lost pass; exact114 H0 golden words; all141 records. Reject any regression.'}
runner.trial(out/'trial',c,protocol)
