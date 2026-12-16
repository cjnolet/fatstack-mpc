#!/usr/bin/env python3
"""Prepare one isolated own-first-Color-wake hypothesis; never build/load DSP."""
import difflib, hashlib, json, shutil, sys
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent
BASE=OUT.parents[2]
DATA=Path('/Users/cnolet/Documents/New project 2/FATSTACK-three-knob-benchmark-20261215-01a27bbe')
CANONICAL=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
OLD=BASE/'measurements/refinement-v9-2026-12-15/gain-parameter-candidate/native209-build'
RAW_SHA='094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b'
NATIVE_SHA='4af1d673e8f003e7adc243eaef0119b3a8123c9a8f79d1cddf5a3a109bab02fc'
OLD_BLOCK='''                // Absolute coefficient targets follow current controls.
                // Settled targets do not accumulate a knob-path-dependent endpoint.
                if((frameCount&31u)==0) {
                    colorStart=colorEnd;
                    colorEnd=colorFilter(sampleRate,colorFrequencyState,colorGainState);
                }
                if(newActivation && n==0)
                    colorStart=colorEnd=colorFilter(sampleRate,colorFrequencyState,colorGainState);
                p[n].eq=interpolate(colorStart,colorEnd,double(frameCount&31u)/32);
'''
CAPTURE='''                p[n].colorFrequency=colorFrequencyState;
                p[n].colorGain=colorGainState;
                p[n].colorPhase=unsigned(frameCount&31u);
                p[n].rawInitial=newActivation && n==0;
'''
STAGE='''                if(stage==2) {
                    for(int n=0;n<count;++n) {
                        if(p[n].colorPhase==0) {
                            colorStart=colorEnd;
                            colorEnd=colorFilter(sampleRate,p[n].colorFrequency,p[n].colorGain);
                        }
                        if(p[n].rawInitial)
                            colorStart=colorEnd=colorFilter(sampleRate,p[n].colorFrequency,p[n].colorGain);
                        p[n].eq=interpolate(colorStart,colorEnd,double(p[n].colorPhase)/32);
                    }
                }

'''
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def read(p):return json.loads(Path(p).read_text())
def dump(p,x):
    with Path(p).open('x') as f:f.write(json.dumps(x,indent=2,allow_nan=False)+'\n')
def inventory(path):return {str(p):sha(p) for p in sorted(Path(path).rglob('*')) if p.is_file()}
def verify(files):
    for p,h in files.items():assert sha(p)==h,p
def replace_once(text,old,new):
    assert text.count(old)==1,old
    return text.replace(old,new)
def main():
    assert not(OUT/'RECORDS.json').exists() and not(OUT/'renders').exists()
    source=CANONICAL/'plugins/Fatstack/src/Fatstack.cpp'
    assert sha(source)==sha(OLD/'model.cpp')==RAW_SHA and sha(OLD/'render.dylib')==NATIVE_SHA
    snapshot=OUT/'source209';snapshot.mkdir()
    for name in ['model.cpp','bridge.cpp','FastApproxMath.h','FloatGainMapping.h','LICENSE']:
        shutil.copy2(OLD/name,snapshot/name)
    shutil.copytree(OLD/'framework',snapshot/'framework')
    original=source.read_text()
    refactor=replace_once(original,'            float threshold,knee;',
      '            float threshold,knee;\n            float colorFrequency,colorGain;unsigned colorPhase;bool rawInitial;')
    refactor=replace_once(refactor,OLD_BLOCK,CAPTURE)
    point='                for(int ch=0;ch<2;++ch)for(int n=0;n<count;++n) {\n                    filters[ch][stage].c='
    refactor=replace_once(refactor,point,STAGE+point)
    variant=replace_once(refactor,'                        if(p[n].rawInitial)\n',
      '                        const bool firstColorWake=awake && !colorHasRun;\n                        if(firstColorWake)\n')
    variant=replace_once(variant,'                        p[n].eq=interpolate(colorStart,colorEnd,double(p[n].colorPhase)/32);',
      '                        if(firstColorWake)colorHasRun=true;\n                        p[n].eq=interpolate(colorStart,colorEnd,double(p[n].colorPhase)/32);')
    variant=replace_once(variant,'        activated = false; frameCount = 0; startupPhase = 0;',
      '        activated = false; colorHasRun=false; frameCount = 0; startupPhase = 0;')
    variant=replace_once(variant,'    bool activated = false;','    bool activated = false;\n    bool colorHasRun = false;')
    patches=[]
    for name,text,base in [('refactor',refactor,original),('own-wake',variant,refactor)]:
        folder=OUT/'models'/name;folder.mkdir(parents=True)
        (folder/'model.cpp').write_text(text);shutil.copy2(OLD/'bridge.cpp',folder/'bridge.cpp')
        patches.extend(difflib.unified_diff(base.splitlines(True),text.splitlines(True),
          fromfile='canonical209' if name=='refactor' else 'refactor',tofile=name))
    (OUT/'SOURCE-DIFFS.patch').write_text(''.join(patches))
    records=[];hashes=read(DATA/'OUTPUT-HASHES.json')
    for job in read(DATA/'JOBS.json'):
        if job['kind'] not in ['main','odd-block']:continue
        for case in job['cases']:
            if case['family'] not in ['grid','automation']:continue
            assert not case['name'].startswith('holdout')
            own=[.800000011920929,*case['initial']]
            events=[{'frame':e['frame'],'values':[.800000011920929,*e['values']]} for e in case['events']]
            paths={role:DATA/'renders'/role/job['key']/case['name']/'probe.wav' for role in ['fatstack','reference']}
            records.append({'key':job['key']+'/'+case['name']+'/probe.wav','job':job['key'],
              'case':case['name'],'kind':job['kind'],'family':case['family'],'rate':job['rate'],
              'history':job['history'],'block':job['block'],'prefix':job['prefix'],'frames':job['frames'],
              'input':str(Path(job['inputs'])/'probe.wav'),'initial':own,'events':events,
              'golden':str(paths['fatstack']),'reference':str(paths['reference']),
              'golden_sha256':hashes[str(paths['fatstack'])],'reference_sha256':hashes[str(paths['reference'])],
              'manifests':{role:str(path.parent/'manifest.json') for role,path in paths.items()}})
    assert len(records)==822 and sum(r['kind']=='main' for r in records)==786
    assert sum(r['kind']=='odd-block' for r in records)==36
    dump(OUT/'RECORDS.json',{'records':records,'count':822,'main':786,'odd_block':36,
      'holdout_selected':0,'repeat_selected':0,'same72dB_normalized_Fatness_Color_Gain_mapping':True})
    commands={}
    for name in ['refactor','own-wake']:
        folder=OUT/'models'/name
        commands[name]=['/usr/bin/clang++','-std=c++17','-O3','-fno-fast-math','-ffp-contract=off','-dynamiclib',
          '-isysroot','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk',
          '-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1',
          '-I',str(snapshot),'-I',str(snapshot/'framework'),str(folder/'bridge.cpp'),'-o',str(folder/'render.dylib')]
    dump(OUT/'BUILD-COMMANDS.json',{'commands':commands,'no_build_executed':True,
      'baseline_library':str(OLD/'render.dylib'),'baseline_library_sha256':NATIVE_SHA,
      'source_snapshot_sha256':RAW_SHA,'bridge_sha256':sha(OLD/'bridge.cpp')})
    dump(OUT/'PROTOCOL.json',{'status':'SOURCE_AND_HARNESS_PREPARATION_ONLY_NO_BUILD_OR_AUDIO',
      'hypothesis':'ONLY firstColor coefficient snap follows ownstage firstawake instead ofrawactivation; doubletargets/absoluteinterpolation/audio unchanged.',
      'refactor':'Alwayscapture originalsample smoothedColorfrequency/gain,global32phase,rawInitial; alwaysprepare unchangedcoeffschedule instage2 beforeeitherchannel, includingasleep.',
      'variant':'Only firstsnap predicate changes; firstColorWake=awake&&!colorHasRun; onceever untilDSPreset; noordinaryreactivationreset, noframeclockreset.',
      'unchanged':['targetformula/BW1.893','allfloating arithmetic/types/FMA order','control smoothing every sample',
        'HPcoefficients/kernel/ownwake','allIdleGateboundaries/chunking','unityawareColoraudio','scalar/compressor/limitergraph',
        'publicparameterID/range/Gainencoding/bridge','alloriginalcontrols/events/inputlevels/samples/timing'],
      'selection':{'records':822,'main_grid_and_automation':786,'odd_block_automation':36,'holdout':0,'repeat':0},
      'primary':'Complete raw stereo originalpositions/levels includingprefix/startup/events/tails; nofit/alignment/scale/latencyshift/normalization/trim.',
      'phase_diagnostics':'first100ms afterliveonset versus allremainingaudio; never replacescompleteprimary.',
      'baseline_gate':'Pinnedcurrent209native must bitmatch actualH2golden onall822; refactor must bitmatch pinnednative onall822 beforevariant. Failure stopsvariant; retainfailedfullraw.',
      'candidate_gates':{'per_record_max_increase_at_most_FS':1e-6,'per_record_RMS_increase_at_most_FS':1e-6,
        'no_old_1e_minus6_peak_pass_loss':True,'overall822_mean_RMS_nonincrease':True,
        'each_kind_family_rate_history_block_cohort_mean_RMS_nonincrease':True,
        'strict_complete_peak_AND_RMS_improvement_for':'main-r44100-delayed/automation_jumps/probe.wav'},
      'metrics':['rawmax/RMS','relativeRMSdB','exactwordcounts','1e-6peak/combinedgates','allstrictmax/RMSregressionsandties',
        'rate/history/family/blockcohorts','first100ms/post100msdiagnostics'],
      'data_retention':'Allactualgolden/referenceWAVs pinned. Exactbaseline/refactor outputs mayaliasretainedgolden rawwords afterequalityproof; failedbaseline/refactor outputs savedcomplete. All822variantWAVs kept.',
      'stop_rule':'Anyrefactorfailure invalidatesvariantinterpretation. Rejectedvariant isretainedwithoutretune. Noholdoutscoring/tuning or productionpromotion.',
      'execution':'Rootreviews sources+params+freeze beforebuild. RootGO bindsfinalfreeze andallowedbuild/parity/variant stages.',
      'mechanism_limit':'Absoluteinterpolation later overwritesinitialcoeffsnap; canchange startup/audio-state history, notexplainretainedconstantcoefficientendpoints alone.'})
    dump(OUT/'PREPARATION.json',{'canonical_source':str(source),'canonical_source_sha256':sha(source),
      'source209':inventory(snapshot),'refactor_sha256':sha(OUT/'models/refactor/model.cpp'),
      'own_wake_sha256':sha(OUT/'models/own-wake/model.cpp'),'new_builds':0,'native_or_reference_outputs':0,
      'stale_staging_source_not_used':True,'no_production_Git_UI_device_changes':True})
    print('Prepared current209/refactor/own-wake source;822existing conditions; no build/audio.')
if __name__=='__main__':main()
