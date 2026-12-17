from pathlib import Path
import sys,json,hashlib
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'shared'))
import runner
base=(ROOT.parent/'shared/baseline.cpp').read_text()
candidate=base
old='''                colorFrequencyState=smoothFloat(colorFrequencyState,static_cast<float>(targetFrequency),controlDecay);
                colorGainState=smoothFloat(colorGainState,static_cast<float>(targetColorGain),controlDecay);
'''
assert candidate.count(old)==1
candidate=candidate.replace(old,'')
old='''                if((frameCount&31u)==0) {
                    colorStart=colorEnd;
                    colorEnd=colorFilter(sampleRate,colorFrequencyState,colorGainState);
                }
                if(newActivation && n==0)
                    colorStart=colorEnd=colorFilter(sampleRate,colorFrequencyState,colorGainState);
                p[n].eq=interpolate(colorStart,colorEnd,double(frameCount&31u)/32);
'''
assert candidate.count(old)==1
candidate=candidate.replace(old,'')
old='''                if(stage<2)hpAwake=hpAwake||awake;
'''
new='''                if(stage<2)hpAwake=hpAwake||awake;
                // Color owns its control time. Sleep preserves smoothers,
                // coefficient endpoints, interpolation phase and audio history.
                if(stage==2) {
                    for(int n=0;n<count;++n) {
                        if(awake) {
                            colorFrequencyState=smoothFloat(colorFrequencyState,static_cast<float>(targetFrequency),controlDecay);
                            colorGainState=smoothFloat(colorGainState,static_cast<float>(targetColorGain),controlDecay);
                            if((colorFrameCount&31u)==0) {
                                colorStart=colorEnd;
                                colorEnd=colorFilter(sampleRate,colorFrequencyState,colorGainState);
                            }
                            if(!colorHasRun)
                                colorStart=colorEnd=colorFilter(sampleRate,colorFrequencyState,colorGainState);
                            colorHasRun=true;
                            p[n].eq=interpolate(colorStart,colorEnd,double(colorFrameCount&31u)/32);
                            ++colorFrameCount;
                        } else p[n].eq=interpolate(colorStart,colorEnd,double(colorFrameCount&31u)/32);
                    }
                }
'''
assert candidate.count(old)==1
candidate=candidate.replace(old,new)
candidate=candidate.replace('activated = false; frameCount = 0; startupPhase = 0;','activated = false; frameCount = 0; startupPhase = 0;\n        colorFrameCount=0; colorHasRun=false;')
candidate=candidate.replace('    uint64_t frameCount = 0;','    uint64_t colorFrameCount = 0;\n    bool colorHasRun = false;\n    uint64_t frameCount = 0;')
protocol={'experiment':'01-color-sleep-clock','hypothesis':'Color control smoothers and coefficient interpolation advance only while its own activity gate is awake. Initial clock starts at zero and first own-awake sample snaps once after smoothing. Later wakes resume phase/endpoints without reset.','prior_scope':'V11 own-wake changes first snap only, leaving continuous global smoothing/phase; round2/15 resets expired Color AUDIO history only. V7 first-active clock resets global counter once. This changes complete Color control lifecycle only.','unchanged':'Knee/output/global clocks, HP, gain/comp shortwake replay, audio histories and all stage gates. No fitted correction.','selection':'shared159 known selection/regression; no fresh reference acquisition','strict':'Every record raw RMS/peak nonregression, exact all159 H0 goldens, finite and no lost1e-6 peak passes.','engineering':'Exact H0 goldens, finite, no lost1e-6 passes; every record both RMS and peak increase <=1e-6FS; >=1 nonsilent H0 RMS>1e-5FS record improves BOTH RMS and peak >=1%; all wholly silent inputs exact H0/H1 negative controls.','freeze':'run.py and protocol hashed in OUTER-FREEZE.json before runner compiles or renders. No tuning after output.'}
ROOT.joinpath('HYPOTHESIS.md').write_text(protocol['hypothesis']+'\n\n'+protocol['prior_scope']+'\n\n'+protocol['engineering']+'\n')
runner.dump(ROOT/'OUTER-FREEZE.json',{'run.py':runner.sha(__file__),'hypothesis':runner.sha(ROOT/'HYPOTHESIS.md'),'protocol_sha256':hashlib.sha256(json.dumps(protocol,sort_keys=True).encode()).hexdigest(),'before_candidate_execution':True})
result=runner.trial(ROOT/'trial',candidate,protocol)
rows=result['rows']
eng={'all_finite':result['all_finite'],'baseline_goldens_exact':result['baseline_goldens_exact'],'lost_passes':[], 'increase_over_1e_6':[], 'meaningful_improvements':[], 'silent_control_changes':[]}
fail=[]
for r in rows:
 b,c=[r['models'][label]['full'] for label in ['H0','H1']]
 dr=c['rms_FS']-b['rms_FS'];dp=c['peak_FS']-b['peak_FS']
 if not r['nonregression']:fail.append(r)
 if b['pass_1e_6'] and not c['pass_1e_6']:eng['lost_passes'].append(r['index'])
 if dr>1e-6 or dp>1e-6:eng['increase_over_1e_6'].append(r['index'])
 if not r['silence'] and b['rms_FS']>1e-5 and c['rms_FS']<=.99*b['rms_FS'] and c['peak_FS']<=.99*b['peak_FS']:eng['meaningful_improvements'].append(r['index'])
 if r['silence'] and r['models']['H0']['raw_sha256']!=r['models']['H1']['raw_sha256']:eng['silent_control_changes'].append(r['index'])
eng['pass']=eng['all_finite'] and eng['baseline_goldens_exact']==159 and not eng['lost_passes'] and not eng['increase_over_1e_6'] and bool(eng['meaningful_improvements']) and not eng['silent_control_changes']
runner.dump(ROOT/'trial/ENGINEERING.json',eng)
runner.dump(ROOT/'trial/FAILURES.json',fail)
print(json.dumps(eng),flush=True)
