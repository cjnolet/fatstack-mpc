#!/usr/bin/env python3
"""Prepare24physical input/plan conditions only; never load DSP or plugins."""
import hashlib,json,shutil,sys
from pathlib import Path
sys.dont_write_bytecode=True
import numpy as np
from scipy.io import wavfile
OUT=Path(__file__).resolve().parent;BASE=OUT.parents[2]
MATH=OUT.parent/'color25-instrument'
V11=BASE/'measurements/refinement-v11-2026-12-15'
SOURCE=BASE/'measurements/refinement-v9-2026-12-15/gain-parameter-candidate/native209-build'
CANONICAL=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
RATE=96000;BLOCK=128;SUFFIX=256421;LENGTH=16384;ONSET=240000;NOOP=168000
THRESHOLD=float.fromhex('0x1.4f8bp-17')
PROBES=['zero.wav','positive_full.wav','negative_full.wav','positive_half.wav','negative_half.wav']
SCALARS=[('quarter',.25,.3327597677707672,1051352957),('eighth',.125,.2491404414176941,1048518316)]
RAW_SHA='094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rawsha(a):return hashlib.sha256(a.tobytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def dump(p,x):
    with Path(p).open('x') as f:f.write(json.dumps(x,indent=2,allow_nan=False)+'\n')
def bits(x):return int(np.float32(x).view(np.uint32))
def verify(files):
    for p,h in files.items():assert sha(p)==h,p
def inventory(p):return {str(q):sha(q) for q in sorted(Path(p).rglob('*')) if q.is_file()}
def jobs():return read(OUT/'JOBS.json')['jobs']
def records():return [dict(j,case=case,probe=probe,key=j['name']+'/'+case+'/'+probe)
                     for j in jobs() for case in ['quarter','eighth'] for probe in j['probes']]
def calls(frames,events):
    offset=event=number=0;result=[]
    while offset<frames:
        while event<len(events) and events[event]==offset:event+=1
        end=min(offset+BLOCK,frames)
        if event<len(events):end=min(end,events[event])
        assert end>offset
        result.append({'begin':offset,'end':end,'call_index':number,'floor_sign':-1 if number%2==0 else 1})
        offset=end;number+=1
    assert event==len(events);return result
def load(path,j):
    rate,x=wavfile.read(path)
    assert rate==RATE and x.dtype==np.float32 and x.shape==(j['frames'],2) and np.isfinite(x).all()
    return np.ascontiguousarray(x)
def protocol():
    return {'status':'PREPARATION_ONLY_REQUIRES_AUDIT_FREEZE_AND_ROOT_GO_BEFORE_DSP_OUTPUT',
      'purpose':'New24conditionColor25instrument withfreshC0negativecontrols; noLTI/Floatstate/coefficients/targetclaim.',
      'conditions':{'rate':RATE,'block':BLOCK,'warmup':0,'main':20,'negative':4,'native':24,'actual_per_role':24,
        'histories':['cold','silent-first'],'prefix_frames':[0,768000],'main_Color':.25,'negative_Color':0.,'Fatness':0.},
      'inputs':{'guard_frequency_Hz':117.04457092285156,'guard_frequency_word':1122637522,
        'frequency_source':str(MATH/'PUBLIC-GUARD-MATH.json'),'prime_amplitude':.03125,'prime_frames':24000,
        'postprime_amplitude':9.8e-6,'phase_radians':.37,'probe_relative_frame':ONSET,'probe_frames':LENGTH,
        'extra_tail_frames':37,'suffix_frames':SUFFIX,'same_Gain_noop_relative_frame':NOOP,'Color_events':0,
        'left_amplitudes':{'zero.wav':0.,'positive_full.wav':2.**-17,'negative_full.wav':-2.**-17,
          'positive_half.wav':2.**-18,'negative_half.wav':-2.**-18},
        'copy_rules':'Cold/silent decoded suffix words identical; negativezeroWAV exactcopyofmainzero. Rightguard unchangedacrossallprobes.'},
      'primary':'Complete raw float32 stereo, original levels/samplepositions includingprefix/prime/startup/events/tails. Nofit/alignment/normalization/latencyshift/trim/floorcorrection.',
      'main_predicates':{'right_all_complete_probes_equal_matched_zero_words':True,
        'probe_right_quarter_equals_float32_twice_eighth_words':True,
        'probe_all_stereo_raw_pairs_common_real_cell_and_Float_family_inverse':True,
        'Float_precision_limit':'Necessarycommoncoordinateonly; exactrealcells/doublealternativeandzero/subnormalFTZambiguityretained. NoFloatstate/LTIproof.',
        'quarter_probe_stereo_peak_strict_below_idle':True,
        'conditional_preGain_right_each_scalar_64chunk_longest_quiet_frames_strictly_below':RATE,
        'quarter_zero_left_stereo_trailing_strictquiet_beforeprobe_atleast_frames':RATE},
      'negative_predicates':{'probe_quarter_equals_eighth_words_stereo':True,'probe_stereo_peak_strict_below_idle':True,
        'native_and_actualH2':'EntireC0stereoprobewindowrawinputwordexact, equivalentb=0.',
        'reference':'ExistenceofONEcommonunsignedb inthepriorinterval satisfyingRN32(raw+s_call*b) forALLfourC0stereoprobewindowsjointly; intersection/tiesretained, novalueselected.',
        'floor_prior':{'low_exact':'19342813*2^-84','high_exact':'19342815*2^-84','low_closed':False,'high_closed':False,
          'old_positive_word':'0x219392ef','old_negative_word':'0xa19392ef',
          'source_report':str(BASE/'measurements/refinement-v8-2026-12-15/reference-floor-identification/REPORT.md'),
          'node':'InactiveC0bypassoutputafterGainhasgoneasleep:roundraw+s*b. NotpreGainactivecoordinate; no4/8rescalingofthiscell.',
          'limit':'Acausalbypasshypothesisonly. Earliernonzerosignalbiasplacementfailuresremainfailed; nogeneralforcinglaworproductioncorrection.'},
        'call_phase':'0basedactualhostprocesscall; call0negative, alternatingeverycall. Offset+min128 iscutatGainnoopevent; nextcallstartsatevent. Prefix6000evencalls. Nootherwarmup/probe-event split.'},
      'common_predicates':{'postprime_input_stereo_peak_strict_below_idle':True,'idle_boundary_FS':THRESHOLD,
        'all24_requested_words_ids_events_shapes_finite_metadata':True,'all24actualH2_native_byteexact_before_reference':True},
      'legacy_sign_half':'Retainmatchedzerosignandhalfstatisticsatunchanged2e-17 asdiagnostics, notnewLTIgate. Zerofloors/rawsignedaudio remainincompleteprimaryscores; independentauditor mayaddraw/even diagnostics. OriginalV11extractionfalseunchanged.',
      'activity_rounding_limit':'DriveractivityusescompatibleliftedFloatrepresentative conditionally; independentfrozenauditorretainsrealcellthresholdmargins/ambiguity. ActualprivatepreGainvalueisnotassumedFloat.',
      'causal_interpretation':'NewC0q=e/rawfloorcorroboration plusmainC25q=2e/activeguard/quietdownstreamsupportsHPsleepandstageorderunderinheritedtopology. ItdoesnotuniquelyobserveprivateHP/Gainstate.',
      'metrics':['complete/perchannelmax/RMS/relativeRMS','exactwordcounts/orderedfloatdistanceinclzeros',
        'count>1e-6','prefix/prime/preprobe/probe/tailwindows','allfloorcells/endpointties/unresolved/incompatibleindices',
        'global64chunktimeouts','cold/silentplannedcommonsuffixintervention'],
      'eligibility':'Exactconjunctionofmetadata/parity+allmain/common/negativepredicates; falseonanyfailure. Necessaryinstrumentfeasibilityonly; coefficient_extraction_authorized=false.',
      'stages':['freezeinputs/source/plans/artifacts/math/predictions','independentauditfreeze','rootGO',
        'native24+predictionlock+gates','actualH2_24+metadata/nativeparity+gates','reference24+allraw/gates','independentscore'],
      'stop':'Nativenewinstrumentfailurestopsbeforeactual; actualH2failurestopsbeforeref; reffailurespreserved/nomoreextraction. Noretune/rerender/gaterelaxation.',
      'scope':'Nooffgridholdout/reserved.067; nocandidateDSP/formula/LUT/production/Git/UI/devicechanges.'}
def main():
    assert not(OUT/'INPUTS.json').exists() and not(OUT/'renders').exists()
    assert sha(CANONICAL/'plugins/Fatstack/src/Fatstack.cpp')==sha(SOURCE/'model.cpp')==RAW_SHA
    g=read(MATH/'PUBLIC-GUARD-MATH.json');assert g['frequency_word']==1122637522 and g['frequency_Hz']==117.04457092285156
    verify(read(MATH/'FROZEN-BEFORE-MATH.json')['files'])
    t=np.arange(SUFFIX,dtype=np.float64)/RATE
    amp=np.where(np.arange(SUFFIX)<24000,.03125,9.8e-6)
    right=(amp*np.sin(2*np.pi*g['frequency_Hz']*t+.37)).astype(np.float32)
    jobs_out=[];inputs=[];call_meta=[]
    for history,prefix in [('cold',0),('silent-first',768000)]:
        main_name='main-'+history;folder=OUT/'input'/main_name;folder.mkdir(parents=True)
        frames=prefix+SUFFIX
        for probe in PROBES:
            x=np.zeros((frames,2),np.float32);x[prefix:,1]=right
            x[prefix+ONSET,0]=np.float32(protocol()['inputs']['left_amplitudes'][probe])
            assert np.all(x[:prefix].view(np.uint32)==0)
            path=folder/probe;wavfile.write(path,RATE,x)
            inputs.append({'file':str(path),'sha256':sha(path),'raw_audio_sha256':rawsha(x),
              'frames':frames,'prefix_frames':prefix,'source':'Publicfrequencyguardgeneratedonce; exactsharedsuffix/rightwords.',
              'peak_FS':float(np.max(np.abs(x)))})
        for kind,name in [('main',main_name),('negative','negative-'+history)]:
            inputfolder=folder
            if kind=='negative':
                inputfolder=OUT/'input'/name;inputfolder.mkdir();shutil.copy2(folder/'zero.wav',inputfolder/'zero.wav')
                assert sha(folder/'zero.wav')==sha(inputfolder/'zero.wav')
                inputs.append({'file':str(inputfolder/'zero.wav'),'sha256':sha(inputfolder/'zero.wav'),
                  'raw_audio_sha256':rawsha(load(inputfolder/'zero.wav',{'frames':frames})),
                  'frames':frames,'prefix_frames':prefix,'exactcopy':str(folder/'zero.wav')})
            color=.25 if kind=='main' else 0.
            own=[];ref=[];native=[]
            for scalar,gain,norm,word in SCALARS:
                assert bits(norm)==word
                o={'name':scalar,'parameters':{'Output':float(np.float32(.8)),'Fatness':0.,'Color':color,'Gain':norm},
                  'events':[{'frame':prefix+NOOP,'parameters':{'Gain':norm}}]}
                r={'name':scalar,'parameters':{'0':0.,'1':color,'2':norm},
                  'events':[{'frame':prefix+NOOP,'parameters':{'2':norm}}]}
                own.append(o);ref.append(r)
                initial=[o['parameters'][k] for k in ['Output','Fatness','Color','Gain']]
                native.append({'case':scalar,'initial':initial,'event_frames':[prefix+NOOP],'event_values':[initial]})
            op=OUT/('plan-own-'+name+'.json');rp=OUT/('plan-reference-'+name+'.json')
            dump(op,{'cases':own});dump(rp,{'cases':ref})
            jobs_out.append({'name':name,'kind':kind,'history':history,'rate':RATE,'block':BLOCK,'frames':frames,
              'prefix':prefix,'onset':prefix+ONSET,'prime_end':prefix+24000,'window_end':prefix+ONSET+LENGTH,
              'input':str(inputfolder),'probes':PROBES if kind=='main' else ['zero.wav'],
              'own_plan':str(op),'reference_plan':str(rp),'native_calls':native})
        spans=calls(frames,[prefix+NOOP]);probe=prefix+ONSET
        call_meta.append({'history':history,'frames':frames,'noop_frame':prefix+NOOP,'process_calls':len(spans),
          'prefix_calls':6000 if prefix else 0,'probe_intersecting_calls':[s for s in spans if s['end']>probe and s['begin']<probe+LENGTH],
          'first8_calls':spans[:8]})
    dump(OUT/'JOBS.json',{'jobs':jobs_out,'conditions_per_role':24,'native_outputs':24,'actual_outputs':48,
      'main_conditions':20,'negative_conditions':4})
    dump(OUT/'INPUTS.json',{'files':inputs,'input_WAVs':12,'common_right_raw_sha256':rawsha(right),
      'cold_silent_suffix_words_exact':True,'main_negative_zero_WAV_bytes_exact':True})
    dump(OUT/'CALL-PHASE.json',{'informational_old_host_source_not_binary_provenance':str(BASE/'desktop/OfflineRender.cpp'),
      'authoritative_host_artifact':read(V11/'color-silent-first/ARTIFACT-LOCK.json')['bindings']['host'],
      'accepted_bridge':str(SOURCE/'bridge.cpp'),'first_call_negative':True,'histories':call_meta})
    dump(OUT/'PROTOCOL.json',protocol())
    shutil.copy2(V11/'color-silent-first/GAIN-MAPPING.json',OUT/'GAIN-MAPPING.json')
    snap=OUT/'source-snapshot';snap.mkdir()
    for name in ['model.cpp','bridge.cpp','FastApproxMath.h','FloatGainMapping.h','LICENSE']:
        shutil.copy2(SOURCE/name,snap/name)
    shutil.copytree(SOURCE/'framework',snap/'framework')
    dump(OUT/'PREPARATION.json',{'physical_inputs_generated':12,'planned_conditions_per_role':24,
      'canonical_source_sha256':RAW_SHA,'stale_staging_source_not_used':True,
      'no_DSP_native_renderer_plugin_reference_load':True,'no_model_coefficient_extraction_or_production_Git_UI_device_change':True})
    assert len(records())==24
    print('Prepared12inputWAVs/24conditions perrole; no DSP/plugin/native-renderer load.')
if __name__=='__main__':main()
