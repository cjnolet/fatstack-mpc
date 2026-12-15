#!/usr/bin/env python3
"""Prepare/freeze the bounded44actual high-Color experiment; no output audio."""
import hashlib
import json
import os
from pathlib import Path
import sys

import numpy as np
import scipy
from scipy.io import wavfile

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
DENSE=OUT.parent/'dense-lf'
SILENT=OUT.parent/'silent-first-wake'
UNITY=OUT.parent/'unseen-unity-v028'
RATES=[48000,96000]
COLORS=[0.,.5,.75,1.]
LEVELS=['full','half']
EXPECTED_UNITY_BIND='86c18c7ba5c6e8cccefbfc62010b8b5767a23bf4943568ca8f2be2f326192c4b'
EXPECTED_BINARY='df6f508434886dcbaa11a92db2eac346a37654fafc90c882f152806a084d8c56'
EXPECTED_NATIVE='b509783af4af610e743fcaec09a0bff2bc991b5742fcf1757f3063668de4e68d'


def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):h.update(block)
    return h.hexdigest()


def read(path):return json.loads(path.read_text())
def dump(path,value):
    with path.open('x') as stream:stream.write(json.dumps(value,indent=2,allow_nan=False)+'\n')
def case_name(color):return 'C'+str(float(color)).replace('.','p')


def plan(role,suite):
    colors=COLORS if suite=='silent' else COLORS[1:]
    return {'cases':[{'name':case_name(c),'parameters':(
        {'0':0.,'1':c,'2':.5} if role=='reference' else
        {'Output':.8,'Fatness':0.,'Color':c,'Gain':.5}), 'events':[]} for c in colors]}


def main():
    assert not (OUT/'FROZEN-BEFORE.json').exists()
    assert not (OUT/'renders').exists()
    assert sha(UNITY/'FROZEN-BEFORE.json')==EXPECTED_UNITY_BIND
    unity=read(UNITY/'FROZEN-BEFORE.json')
    assert unity['new_binary_sha256']==EXPECTED_BINARY
    assert unity['native_predictor_sha256']==EXPECTED_NATIVE
    results=read(UNITY/'RESULTS.json')
    assert results['all_declared_gates_pass'] and all(results['gates'].values())
    assert results['architecture_summary']['new_ARM_vs_native208']['different_samples']==0
    assert results['architecture_summary']['new_x64_vs_new_ARM']['different_samples']==0
    files=dict(unity['files'])
    # Preserve the accepted-source proof and actual/native goldens without changes.
    for name in ['FROZEN-BEFORE.json','DRIVER-FROZEN-BEFORE.json','FROZEN-AFTER.json','RESULTS.json',
                 'NATIVE-PREDICTIONS-FROZEN.json','RENDER-new-arm64.json']:
        files[str(UNITY/name)]=sha(UNITY/name)
    for name in ['NATIVE-PREDICTIONS-FROZEN.json','RENDER-new-arm64.json']:
        files.update(read(UNITY/name)['files'])
    previous=read(SILENT/'FROZEN-BEFORE.json')
    # Same host/reference bytes are required when reusing old C0 controls.
    reference=Path(unity['reference_bundle'])
    for path in reference.rglob('*'):
        if path.is_file():assert previous['files'][str(path)]==sha(path),path
    host=ROOT/'measurements/refinement-v6-2026-12-15/unseen-full-plugin/frozen-host/FatstackRender'
    assert previous['files'][str(host)]==sha(host)
    inputs,symlinks,jobs,controls=[],{},[],[]
    for rate in RATES:
        assert (8*rate)%128==(8*rate)%32==0 and (8*rate//128)%2==0
        source_audio={}
        for suite,folder_source in [('silent',SILENT/'inputs'/str(rate)),('cold',DENSE/'inputs/dense'/str(rate))]:
            folder=OUT/f'input-{suite}-{rate}';folder.mkdir()
            source_audio[suite]={}
            for level in LEVELS:
                source=folder_source/(level+'.wav')
                sr,audio=wavfile.read(source)
                assert sr==rate and audio.dtype==np.float32 and np.isfinite(audio).all()
                assert audio.shape==((30 if suite=='silent' else 22)*rate,2)
                source_audio[suite][level]=audio
                target=folder/(level+'.wav')
                target.symlink_to(os.path.relpath(source,folder))
                symlinks[str(target)]=os.readlink(target)
                files[str(source)]=sha(source)
                files[str(target)]=sha(source)
                inputs.append({'suite':suite,'rate':rate,'level':level,'path':str(target),'source':str(source),
                               'sha256':sha(source),'raw_audio_sha256':hashlib.sha256(audio.tobytes()).hexdigest(),
                               'frames':len(audio),'channels':2,'dtype':'float32'})
        for level in LEVELS:
            a=source_audio['silent'][level];live=source_audio['cold'][level]
            assert np.all(a[:8*rate].view(np.uint32)==0)
            assert a[8*rate:].tobytes()==live.tobytes()
        for suite in ['silent','cold']:
            assert (source_audio[suite]['full']*np.float32(.5)).tobytes()==source_audio[suite]['half'].tobytes()
            roles=['fatstack','reference'] if suite=='silent' else ['reference']
            jobs.append({'suite':suite,'rate':rate,'block':128,'name':f'{suite}-{rate}',
                'input':str(OUT/f'input-{suite}-{rate}'),
                'reference_plan':str(OUT/f'plan-{suite}-reference.json'),
                'fatstack_plan':str(OUT/f'plan-{suite}-fatstack.json'),
                'actual_roles':roles,'native':True})
        for level in LEVELS:
            folder=DENSE/'renders/reference'/f'dense-{rate}/C0p0'
            path=folder/(level+'.wav');manifest=folder/'manifest.json'
            assert previous['files'][str(path)]==sha(path)
            assert previous['files'][str(manifest)]==sha(manifest)
            controls.append({'rate':rate,'level':level,'file':str(path),'pathmanifest':str(manifest),'sha256':sha(path)})
            files[str(path)]=sha(path);files[str(manifest)]=sha(manifest)
            # Repeated C0silent control, retained for repeatability diagnostics.
            old_silent=SILENT/'renders/reference'/str(rate)/'C0p0'/(level+'.wav')
            files[str(old_silent)]=sha(old_silent)
    for suite in ['silent','cold']:
        for role in ['reference','fatstack']:dump(OUT/f'plan-{suite}-{role}.json',plan(role,suite))
    dump(OUT/'JOBS.json',{'jobs':jobs,'expected_actual':{'fatstack':16,'reference':28},'expected_native':28,
        'actual_total':44,'reused_reference_C0cold':4,
        'cold_native_scope':'12positiveColor native-only predictions. No new actualbaselinecold or nativecoldC0; no nativecoldtransferfit.'})
    dump(OUT/'INPUTS.json',{'inputs':inputs,'symlinks':symlinks,'literal_silent_prefix_frames':{r:8*r for r in RATES},
        'exact_reused_bytes':True,'no_new_input_waveforms':True,'no_reserved_inputs_used':True})
    dump(OUT/'DECLARATION.json',{
        'scope':'Bounded high-Color identification:32silent-firstactual+12referenceimmediatepositiveColor,4frozenreferenceC0cold reused. No source candidate, LUT, target lookup or promotion.',
        'rates':RATES,'block':128,'warmup_cycles':0,'colors':COLORS,'levels':LEVELS,
        'parameters':'F0/Gainnorm.5 frombeforeprepare; baselineOutput.8 exact0dB anchor; noevents/resets atonset.',
        'inputs':'Exact8s literalstereopositivezero thenexisting22s dense bytes; coldreference usesexactunprefixed22s bytes. No earlier rightguard or audio; full/half exactinputpower2. Prefix has even3000/6000calls andsame32/128phase.',
        'actual_outputs':44,'actual_silent_outputs':32,'actual_reference_cold_positive_outputs':12,
        'reused_reference_cold_C0_outputs':4,'native_outputs':28,'native_silent':16,'native_cold_positive':12,
        'phase_order':['Freeze allsources/inputs/plans/fitter/bindings. Stop forrootreview beforeallaudio.',
                       'Publish/hash all28native predictions beforeanyactual.',
                       'Render16actualraw208silentfirst and requirebitwise nativeagreement before reference.',
                       'Render28referenceactual (16silent+12cold); reuse4pinnedC0cold; analyzecomplete raw.'],
        'primary':'16complete30s actualraw208versusreference comparisons.12complete22s nativecoldpositiveversusreference scores separatelylabellednative-only. No alignment/scaling/gainfit/latencyshift/warmup/startupdeletion.',
        'history':'Reference silent live suffix versusmatchedcold atdeclaredinput-onsetcorrespondence; historyintervention, notalignedaccuracy. Retainallfullrawprefix/startup/tails separately.',
        'guards':[
            'Exactinputmetadata/prefix/suffix/full-half bytes andpinnedreference/hostequivalence forreusedC0.',
            'Alloutputs finitefloat32stereo/exactframes/rate, requestedpublicnormalizedfloatwords, exacteventkeysets/warmup0/uncompensatedlatency0; exactsavedpeakfloatword metadata.',
            'All16actualbaseline outputs bitwise matchfrozennative; preserveeverynativeoractualfailure.',
            'Reportcomplete/live/first128/4096/held2-4,10-12,14-22 full-versus2half rawbits/max/RMS. Knownreferenceprefixfloor canfailcompletepower2; retainfailurewithoutdeletingprefix.',
            'Broadlivefull-halfnonlinearityguard ismaximumresidual<=1e-6FS; exactbitwisepower2 flagsarestricterdiagnostics. NeitherpassingguardprovesLTIoruniquefloatwords.',
            'Fixedcompletepeakheadroom<.5FS and64frameperchannel/stereoactivity>0x1.4f8bp-17 afterlive.25s; reporteveryfailedchunk. Theseareinterpretationguards,notpermissiontoomitrawscores.',
            'ComparefreshreferenceC0silentlivewithreusedC0cold and priorreferenceC0silent forrepeatability/timingcontext; noforcedequality.',
            'Heldnonlinearity/bounds/stability/rank failures preventliteralcoefficientidentification; retainconditionaltonewisetransfersandrawscores. No probe/boundsretuning orautometrixexpansion.'
        ],
        'fit':'Genericfree5parameters logfp/logzeta/n0/n1/n2; no b1=a1 constraint. Fixedfp5..min18000,.45Fs,zeta.05..5,n0[-2,4],n1[-20,20],n2[.5,1.5]. Originalnominalinitialization/maxnfev2000/ftolxtolgtol1e-13. Primaryleft/full/live14-22; otherchannel/time/half diagnostics; sixcorrelatedfullfits. NoC0fit. DC extrapolated; sparsehighbandtoneslimitconditioning.',
        'interpretation':'Cold/silent endpoints conditional, notintendedproprietarytargets. Waiting8s canallowasleepupdates orfirstwakesnapping. Fitcovariance/correlatedspread do notproveoriginalwords/LTI. Anyfuturegenerator mustjointlyexplainsharedmath+runtimehistory,notper-settingoffsets. Noreserved.067 orimpulsecomplementunderthislock.',
        'no_output_audio_or_candidate_yet':True})
    dump(OUT/'ENVIRONMENT.json',{'python':sys.version,'numpy':np.__version__,'scipy':scipy.__version__,
        'native_ABI':'Frozenraw208render_schedule intreturn; status0 andNaNprefill required; no newcompilation orlibraryloading inpreparation.'})
    files[str(SILENT/'FROZEN-BEFORE.json')]=sha(SILENT/'FROZEN-BEFORE.json')
    files[str(DENSE/'analysis.py')]=sha(DENSE/'analysis.py')
    files[str(DENSE/'run.py')]=sha(DENSE/'run.py')
    for name in ['prepare.py','driver.py','analysis.py','fit_high_color.py','FITTER-DECLARATION.json',
                 'JOBS.json','INPUTS.json','DECLARATION.json','ENVIRONMENT.json']:
        path=OUT/name;assert path.is_file(),path;files[str(path)]=sha(path)
    for path in OUT.glob('plan-*.json'):files[str(path)]=sha(path)
    for path,digest in files.items():assert sha(path)==digest,path
    baseline=Path(unity['new_bundle'])
    dump(OUT/'FROZEN-BEFORE.json',{'status':'STOP_FOR_ROOT_REVIEW_BEFORE_ANY_NATIVE_OR_ACTUAL_OUTPUT',
        'host':str(host),'reference_bundle':str(reference),'baseline_bundle':str(baseline),
        'native_predictor':unity['native_predictor'],'baseline_binary_sha256':EXPECTED_BINARY,
        'native_predictor_sha256':EXPECTED_NATIVE,'raw208_source_sha256':'3f53c1836f6db809ad06b54a6d879a044a6ec0235cca815382773bee091ae3e1',
        'expected_metadata':{'fatstack':{'plugin_name':'Fatstack','plugin_version':'0.2.8'},
                             'reference':{'plugin_name':'SausageFattener','plugin_version':'1.4.1.0'}},
        'reused_cold_C0':controls,'files':files,'input_symlinks':symlinks,
        'actual_outputs':44,'native_outputs':28,'no_audio_yet':True})
    print(json.dumps({'status':'FROZEN_STOP_BEFORE_ALL_AUDIO','freeze_sha256':sha(OUT/'FROZEN-BEFORE.json'),
                      'dependencies':len(files),'actual_outputs':44,'native_outputs':28},indent=2))


if __name__=='__main__':main()
