#!/usr/bin/env python3
"""Freeze/test declared software scalar mathematics; no DSP/plugin/native loads."""
import argparse, hashlib, json, math, sys
from pathlib import Path
sys.dont_write_bytecode=True
from fractions import Fraction as Q
import numpy as np
from scipy.io import wavfile
import instrument_math as m
OUT=Path(__file__).resolve().parent
BASE=OUT.parents[2]
CANONICAL=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
H2=BASE/'measurements/refinement-v9-2026-12-15/gain-parameter-candidate/native209-build'
V11=BASE/'measurements/refinement-v11-2026-12-15'
OLD=BASE/'measurements/refinement-v6-2026-12-15/color-isolation/impulse-study'
PROBES=['zero','positive_full','negative_full','positive_half','negative_half']
RAW_SHA='094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b'
NATIVE_SHA='4af1d673e8f003e7adc243eaef0119b3a8123c9a8f79d1cddf5a3a109bab02fc'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def dump(name,x):
    with (OUT/name).open('x') as f:f.write(json.dumps(x,indent=2,allow_nan=False)+'\n')
def verify():
    f=read(OUT/'FROZEN-BEFORE-MATH.json')
    for p,h in f['files'].items():assert sha(p)==h,p
    assert read(V11/'color-silent-first-audit/RESULTS.json')['eligible_for_extraction'] is False
    return f
def selection():
    return [{'history':hist,'root':str(root),'onset':onset,'frames':frames}
      for hist,root,onset,frames in [('cold',OLD/'reference',240000,424421),
        ('silent-first',V11/'color-silent-first/renders/reference',1008000,1024421)]]
def freeze():
    assert not(OUT/'FROZEN-BEFORE-MATH.json').exists()
    assert not(OUT/'SYNTHETIC-RESULTS.json').exists() and not(OUT/'C1-FEASIBILITY.json').exists()
    source=CANONICAL/'plugins/Fatstack/src/Fatstack.cpp'
    assert sha(source)==sha(H2/'model.cpp')==RAW_SHA and sha(H2/'render.dylib')==NATIVE_SHA
    failed=read(V11/'color-silent-first-audit/RESULTS.json')
    assert failed['eligible_for_extraction'] is False and failed['eligibility_gates']['reference_sign_and_half'] is False
    declaration={'status':'NEW_MATH_FEASIBILITY_NOT_A_V11_GATE_AMENDMENT',
      'legacy_C1_eligibility':False,'old_sign_limit_unchanged_FS':2e-17,
      'domain':'IEEEbinary32 finiteobserved outputs abs<=1; gradualRNE exactcells, separatelylabeledFTZ alternatives; nooverflowclaims.',
      'normal_predicate':'4*C(q) intersect8*C(e) nonempty and Floatcandidateword exactforwardmapping; commonnormalFloatlift isnotpreGainprecisionproof.',
      'signed_zero':'One-sided realcells; separatesignedword compatibility; zero/subnormal/FTZ/DAZdomain remainsunresolved foruniqueFloatnodeclaims.',
      'synthetic_length':256,'floor_exponents':[None,-80,-60,-54],'floor_sign_period':7,
      'toy_coefficients':['1.25','-.5','.25','-.75','.125'],
      'known_C1_coefficients_bits':[1067434512,3217137456,1054403484,3217137456,1059846624],
      'synthetic_inputs':['zero','positive_full','negative_full','positive_half','negative_half','binary_words'],
      'synthetic_binary_seed':2026121603,
      'synthetic_requirements':['ExactRNties/one-sidedzerocells/power2/subnormalcases pass.',
        'Everyvalid commonFloatDFI+preGainfloor pair hasnonemptyrealcell andexactFloatpreimage.',
        'Oldmatchedzero signlimit fails at leastonesyntheticvalidgraph withfloor; oldgate remainsfailed.',
        'Declaredpostterminalfloor zerocounterexample failscommoncoordinate; nonlinearcommoncoordinatepasses withoutlinearityclaim.',
        'NonFloatbinary64interior pointproducessameq/e andremainsinexactcell.',
        'FTZzeroalternativesretained; no uniquefloat claimforsubnormal/zeroobservations.'],
      'retained_C1_selection':selection(),'retained_use':'Knownselectiondata scalarfeasibilityonly; no coefficient/kernel extraction or reclassificationofoldgate.',
      'full_raw_preservation':'No sourceaudio/result changed; oldcompleterawprimarymetrics stayprimary; reportallwordpairincompatibility/unresolved indices.',
      'proposed_guard':{'rate':96000,'Color':.25,'Fatness':0,'frequency_expression':'fmaf(6680.f,public_pow(.25f,3.219f),40.f)',
        'helper':'canonicalFastApproxMath.h explicitfloatgraph, softwareemulatedafterfreeze',
        'prime_amplitude':.03125,'prime_frames':24000,'raw_guard_amplitude':9.8e-6,'phase_radians':.37,
        'prefix_frames':[0,768000],'relative_probe_frame':240000,'response_frames':16384,'extra_frames':37,
        'same_Gain_noop_frame':168000,'no_Color_event':True,'main_conditions':20,
        'no_physical_WAV_input_preparation_yet':True},
      'stop':'Anyfailedsynthetic requirement stopsclaimedpredicatevalidation; retainfailure, no bound/criterionretuning.',
      'root_review_required_before':['anynativeDSPprediction','actualbaselinepluginrender','referencepluginrender','coefficientextraction','physicalinstrumentinputWAVpreparation'],
      'excluded':['32offgridbenchmarkholdout','reservedC.067outputs','model/endpoint/LUT/outputcorrection','production/Git/UI/devicewrites']}
    dump('DECLARATION.json',declaration)
    files={str(OUT/n):sha(OUT/n) for n in ['instrument_math.py','math_study.py','PROPOSAL.md','DECLARATION.json']}
    paths=[source,CANONICAL/'plugins/Fatstack/src/FastApproxMath.h',CANONICAL/'plugins/Fatstack/src/FloatGainMapping.h',
      H2/'model.cpp',H2/'bridge.cpp',H2/'FastApproxMath.h',H2/'FloatGainMapping.h',H2/'render.dylib',
      V11/'color-silent-first/ARTIFACT-LOCK.json',V11/'color-silent-first/GAIN-MAPPING.json',
      V11/'color-silent-first-audit/RESULTS.json',V11/'color-silent-first-audit/REPORT.md',
      V11/'color-silent-first-audit/POSTHOC-FAILURE-DETAILS.json',
      V11/'three-knob-triage/NEXT-PROPOSAL.md',OLD.parent/'float-kernel/SUPPORTED-C1.json',
      Path(sys.executable).resolve(),Path(np.__file__)]
    for path in paths:files[str(path)]=sha(path)
    for sel in selection():
        for scalar in ['quarter','eighth']:
            folder=Path(sel['root'])/scalar
            for path in [folder/'manifest.json',*[folder/(probe+'.wav') for probe in PROBES]]:
                files[str(path)]=sha(path)
    dump('FROZEN-BEFORE-MATH.json',{'status':'BEFORE_ANY_NEW_SYNTHETIC_OR_RETAINED_DATA_MATH_RESULTS',
      'files':files,'canonical_source_sha256':RAW_SHA,'accepted_native_H2_sha256':NATIVE_SHA,
      'legacy_C1_eligibility_unchanged_false':True,'no_DSP_or_plugin_or_reference_output':True,
      'no_new_physical_audio_inputs_models_or_coefficient_extraction':True})
    print('MathFreezeSHA',sha(OUT/'FROZEN-BEFORE-MATH.json'),'files',len(files))
def check_assertions():
    # Independent universal witnesses, not tolerances selected from C1 outputs.
    assert m.rn(Q(1)+m.power2(-24))==0x3f800000
    assert m.rn(Q(1)+3*m.power2(-24))==0x3f800002
    assert m.cell(0)[0]==0 and m.cell(0)[1]==m.power2(-150)
    assert m.cell(0x80000000)[0]==-m.power2(-150) and m.cell(0x80000000)[1]==0
    assert m.mul(0x80000000,m.B('.25'))==0x80000000
    assert m.compatibility(0x80000000,0x80000000)['Float_family_compatible']
    assert not m.compatibility(0,0x80000000)['real_RN_compatible']
    ftz=m.intersect(m.scale_cell(m.cell(0,True),4),m.scale_cell(m.cell(0,True),8))
    assert m.contains(ftz,m.power2(-130)) and m.compatibility(0,0)['zero_subnormal_or_FTZ_ambiguity']
    for k in range(-16,17):
        z=(0x80000000 if k<0 else 0)|abs(k)
        q,e=m.mul(z,m.B('.25')),m.mul(z,m.B('.125'))
        c=m.compatibility(q,e);assert c['Float_family_compatible'] and c['real_RN_compatible']
        assert c['zero_subnormal_or_FTZ_ambiguity'] and c['normal_pair_Float_word_compatible'] is None
    assert not m.compatibility(m.B('.25'),m.B('.125')+1)['Float_family_compatible']
    assert m.fma(m.B('1.00000011920928955078125'),m.B('1.00000011920928955078125'),m.B('-1.0000002384185791015625'))==m.B(m.power2(-46))
def synthetic():
    verify();assert not(OUT/'SYNTHETIC-RESULTS.json').exists();d=read(OUT/'DECLARATION.json');check_assertions()
    n=d['synthetic_length'];inputs={name:[0]*n for name in d['synthetic_inputs']}
    for name,amp in [('positive_full',m.power2(-17)),('negative_full',-m.power2(-17)),
                     ('positive_half',m.power2(-18)),('negative_half',-m.power2(-18))]:inputs[name][0]=m.B(amp)
    seed=d['synthetic_binary_seed']
    for i in range(n):
        seed^=(seed<<13)&0xffffffff;seed^=seed>>17;seed^=(seed<<5)&0xffffffff;seed&=0xffffffff
        amp=m.power2(-17-(seed%3));inputs['binary_words'][i]=m.B(amp if seed&8 else -amp)
    coeffs={'dyadic_toy':[m.B(q) for q in d['toy_coefficients']],
      'known_conditional_C1':d['known_C1_coefficients_bits']}
    rows=[];old_failure=False;post_failure=False
    for family,c in coeffs.items():
        signal={name:m.float_dfi(x,c) for name,x in inputs.items()}
        for exponent in d['floor_exponents']:
            floor=[0 if exponent is None else m.B(m.power2(exponent)*(1 if(i//7)%2 else -1)) for i in range(n)]
            terminal={}
            for name,s in signal.items():
                z=[m.add(a,b) for a,b in zip(s,floor)]
                q=[m.mul(a,m.B('.25')) for a in z];e=[m.mul(a,m.B('.125')) for a in z]
                terminal[name]=(q,e);bad=[];unresolved=[]
                for i,(a,b,w) in enumerate(zip(q,e,z)):
                    comp=m.compatibility(a,b)
                    if not comp['Float_family_compatible'] or not comp['real_RN_compatible'] or w not in comp['common_Float_words_gradual']:bad.append(i)
                    if comp['zero_subnormal_or_FTZ_ambiguity']:unresolved.append(i)
                assert not bad
                rows.append({'kernel':family,'floor_exponent':exponent,'input':name,'pairs':n,
                  'invalid_common_coordinate_offsets':bad,'zero_subnormal_unresolved_offsets':unresolved})
            for sign_size in ['full','half']:
                q0=terminal['zero'][0];qp=terminal['positive_'+sign_size][0];qn=terminal['negative_'+sign_size][0]
                residual=[4*(m.exact(a)+m.exact(b)-2*m.exact(z)) for a,b,z in zip(qp,qn,q0)]
                maximum=max(abs(x) for x in residual)
                old_failure|=maximum>Q('2e-17')
                rows.append({'kernel':family,'floor_exponent':exponent,'legacy_statistic':sign_size,
                  'max_exact_residual':str(maximum),'max_FS':float(maximum),'passes_unchanged_legacy2e_minus17':maximum<=Q('2e-17')})
    # A non-Float but exactly binary64-representable point remains in the same real cell.
    z=m.exact(m.B('.03125'))+m.power2(-31)
    q=m.rn(z/4);e=m.rn(z/8);cp=m.compatibility(q,e)
    assert m.exact(m.rn(z))!=z and Q(float(z))==z
    assert m.contains(m.intersect(m.scale_cell(m.cell(q),4),m.scale_cell(m.cell(e),8)),z)
    assert cp['Float_family_compatible']
    # An unscaled terminal floor at zero violates a common preGain coordinate.
    floor=m.B(m.power2(-54));post=m.compatibility(floor,floor)
    post_failure=not post['real_RN_compatible'] and not post['Float_family_compatible'];assert post_failure
    # Shared nonlinear coordinates can pass: scalar compatibility is not a linearity test.
    nonlinear=[u&0x7fffffff for u in m.float_dfi(inputs['binary_words'],coeffs['dyadic_toy'])]
    assert all(m.compatibility(m.mul(z,m.B('.25')),m.mul(z,m.B('.125')))['Float_family_compatible'] for z in nonlinear)
    assert old_failure
    frequency=m.public_color25_frequency()
    guard={'frequency_word':frequency,'frequency_hex':hex(frequency),'frequency_Hz':m.value(frequency),
      'public_expression':'fmaf(6680.f,public_pow(.25f,3.219f),40.f)',
      'canonical_header_sha256':sha(CANONICAL/'plugins/Fatstack/src/FastApproxMath.h'),
      'method':'Exactsoftwarebinary32 operations matchingpinnedpublicexplicitFMAgraph; no DSP/helperbuild/plugin/reference used.',
      'physical_input_WAVs_created':0,'reference_feedback_used':False}
    verify();dump('PUBLIC-GUARD-MATH.json',guard)
    dump('SYNTHETIC-RESULTS.json',{'freeze_sha256':sha(OUT/'FROZEN-BEFORE-MATH.json'),
      'all_declared_synthetic_requirements_pass':True,'normal_RNE_ties_zero_subnormal_checks_pass':True,
      'valid_common_graph_old_sign_stat_can_fail':old_failure,'unscaled_terminal_floor_counterexample_rejected':post_failure,
      'nonlinear_common_coordinate_can_pass':True,'nonFloat_binary64_alternative':
        {'exact_value':str(z),'quarter_word':q,'eighth_word':e,'cell':cp['common_real_cell'],
         'Float_family_also_compatible':True,'actual_preGain_precision_unidentified':True},
      'rows':rows,'legacy_C1_eligibility_unchanged_false':True,'no_new_DSP_or_reference_output':True})
    print('SyntheticrequirementsPASS; publicguardfrequency',guard['frequency_Hz'])
def retained():
    verify();s=read(OUT/'SYNTHETIC-RESULTS.json');assert s['all_declared_synthetic_requirements_pass']
    assert not(OUT/'C1-FEASIBILITY.json').exists();cells={};rows=[]
    for sel in selection():
        arrays={}
        for scalar in ['quarter','eighth']:
            for probe in PROBES:
                rate,a=wavfile.read(Path(sel['root'])/scalar/(probe+'.wav'))
                assert rate==96000 and a.dtype==np.float32 and a.shape==(sel['frames'],2) and np.isfinite(a).all()
                arrays[scalar,probe]=a[sel['onset']:sel['onset']+16384]
        for probe in PROBES:
            q=arrays['quarter',probe];e=arrays['eighth',probe];bad=[];unresolved=[];normal_count=0
            for i in range(16384):
                for ch in range(2):
                    a,b=int(q[i,ch].view(np.uint32)),int(e[i,ch].view(np.uint32))
                    key=f'{a:08x}/{b:08x}'
                    if key not in cells:cells[key]=m.compatibility(a,b)
                    comp=cells[key]
                    if not comp['real_RN_compatible'] or not comp['Float_family_compatible']:bad.append([i,ch,key])
                    if comp['zero_subnormal_or_FTZ_ambiguity']:unresolved.append([i,ch,key])
                    else:normal_count+=1
            rows.append({'history':sel['history'],'probe':probe,'stereo_sample_pairs':32768,
              'normal_pairs':normal_count,'incompatible_offsets':bad,'unresolved_offsets':unresolved,
              'common_coordinate_necessary_condition_all_pairs':not bad,
              'does_not_certify_Float_state_linearity_isolation_or_coefficients':True})
        for scalar,g in [('quarter',.25),('eighth',.125)]:
            z=arrays[scalar,'zero'][:,0].astype(float)
            for size in ['full','half']:
                pp=arrays[scalar,'positive_'+size][:,0].astype(float)
                nn=arrays[scalar,'negative_'+size][:,0].astype(float)
                residual=(pp-z)/g+(nn-z)/g
                rows.append({'history':sel['history'],'scalar':scalar,'unchanged_legacy_sign_stat':size,
                  'max_FS':float(np.max(abs(residual))),'limit_FS':2e-17,
                  'passes_original_statistic':bool(np.max(abs(residual))<=2e-17)})
    verify();dump('C1-WORD-PAIR-CELLS.json',{'reconstruct_each_sample_from_pinned_raw_WAV_words':True,'cells':cells})
    dump('C1-FEASIBILITY.json',{'freeze_sha256':sha(OUT/'FROZEN-BEFORE-MATH.json'),
      'known_selection_data_only':True,'legacy_V11_eligible_for_extraction_still_false':True,
      'rows':rows,'unique_observed_word_pair_cells':len(cells),'cell_receipt_sha256':sha(OUT/'C1-WORD-PAIR-CELLS.json'),
      'no_coefficients_extracted_or_fixed_kernel_fitted':True,'no_gate_threshold_or_original_result_changed':True,
      'interpretation':'Necessarycommoncoordinatecompatibilityonly; normalFloatlift remainscompatiblewithnonFloatreal/doublenodes. Freshcausalproof+kernelvalidationstillrequired.'})
    print('RetainedC1feasibilitycomputed; oldeligibilityfalse preserved; uniquecells',len(cells))
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['freeze','synthetic','retained']);a=parser.parse_args()
    try:{'freeze':freeze,'synthetic':synthetic,'retained':retained}[a.stage]()
    except Exception as error:
        name=a.stage.upper()+'-FAILURE.json'
        if not(OUT/name).exists():
            dump(name,{'stage':a.stage,'exception':repr(error),'original_failure_preserved':True,
              'freeze_sha256':sha(OUT/'FROZEN-BEFORE-MATH.json') if(OUT/'FROZEN-BEFORE-MATH.json').exists() else None,
              'no_DSP_plugin_native_renderer_or_reference_output':True})
        raise
