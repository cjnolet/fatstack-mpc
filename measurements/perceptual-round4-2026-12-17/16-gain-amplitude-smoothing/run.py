from pathlib import Path
import sys,json,hashlib
HERE=Path(__file__).resolve().parent
SHARED=HERE.parent/'shared'
sys.path.insert(0,str(SHARED))
import runner_store,perceptual
base=(SHARED/'baseline.cpp').read_text()
def replace(a,b):
 global base
 assert base.count(a)==1,(a,base.count(a))
 base=base.replace(a,b)
replace('colorGainState = 0; inputGainState = 0;','colorGainState = 0; inputGainState = 0; inputAmplitudeState = 1;')
replace('const double targetInputGain=value(3), targetOutput=db(value(0));','const double targetInputGain=value(3), targetOutput=db(value(0));\n        const float targetInputAmplitude=fatstackMath::decibels(static_cast<float>(targetInputGain));')
replace('            for(int n=0;n<count;++n) {\n                inputGainState=smoothFloat(inputGainState,static_cast<float>(targetInputGain),controlDecay);\n                p[n].inGain=fatstackMath::decibels(inputGainState);\n            }','''            // Separate amplitude-coordinate wake replay; retain dB bundle replay above.
            if(gainWasAsleep && gainAwake) {
                if(gainExpired) inputAmplitudeState=targetInputAmplitude;
                else {
                    inputAmplitudeState=1.f;
                    for(uint64_t i=0;i<gainQuiet;++i) {
                        inputAmplitudeState=smoothFloat(inputAmplitudeState,targetInputAmplitude,controlDecay);
                        if(inputAmplitudeState==targetInputAmplitude) break;
                    }
                }
            }
            for(int n=0;n<count;++n) {
                inputGainState=smoothFloat(inputGainState,static_cast<float>(targetInputGain),controlDecay);
                inputAmplitudeState=smoothFloat(inputAmplitudeState,targetInputAmplitude,controlDecay);
                p[n].inGain=inputAmplitudeState;
            }''')
replace('    float inputGainState = 0, colorFrequencyState = 40,','    float inputAmplitudeState = 1;\n    float inputGainState = 0, colorFrequencyState = 40,')
protocol={'name':'16-inputgain-linear-amplitude','candidate_budget':1,'fitting':'none','records':'all159 known selection/regression only','mechanism':'Float linear amplitude initialized1, public fastdecibels target, baseline FMA/decay/stagnation; own Gain quiet/expired replay with scalar reset1. Original dB state and bundle comp replay untouched. Baseline sample clock retained.','metrics':'fullraw unaligned unnormalized RMS/peak + immutable shared/perceptual.py screen','screen':'PERCEPTUAL-PROTOCOL.md; no inaudibility inference','prior_review':['round1/round2/round3 experiment tables','round1/01 Gain mapping and round2/01 wide Gain and02 state (range/state not coordinate)','round1/08 Color power-amplitude; round3/16 makeup amplitude (different stage)','tools/research_sample_gain.py modes0..7: db-coordinate Float/Double and combined topology, no linear amplitude state there'],'validation':'known selection159 only; no new references or listening'}
(HERE/'candidate.cpp').write_text(base)
(HERE/'PROTOCOL.json').write_text(json.dumps(protocol,indent=2)+'\n')
files=[Path(__file__).resolve(),HERE/'candidate.cpp',HERE/'PROTOCOL.json',HERE.parent/'COMMON.md',HERE.parent/'PERCEPTUAL-PROTOCOL.md',SHARED/'runner_store.py',SHARED/'perceptual.py']
freeze={str(p):runner_store.sha(p) for p in files}
runner_store.dump(HERE/'OUTER-FREEZE-BEFORE.json',{'before_build_or_outputs':True,'files':freeze})
result=runner_store.trial(HERE/'trial',base,protocol)
p=perceptual.trial_scores(HERE/'trial')
for name,h in freeze.items():assert runner_store.sha(name)==h,name
print(json.dumps({k:v for k,v in p.items() if k!='rows'}),flush=True)
