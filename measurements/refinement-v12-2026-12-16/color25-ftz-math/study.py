#!/usr/bin/env python3
"""Exact underflow math; retained native classification only after synthetic tests."""
import argparse,hashlib,json,sys
from pathlib import Path
sys.dont_write_bytecode=True
import numpy as np
from scipy.io import wavfile
import ftz_math as f
m=f.m;OUT=Path(__file__).resolve().parent;BASE=OUT.parents[2]
OLD=OUT.parent/'color25-direct';MATH=OUT.parent/'color25-instrument'
SDK=BASE/'measurements/refinement-v9-2026-12-15/gain-parameter-candidate/native209-build'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def dump(n,x):
    with (OUT/n).open('x') as s:s.write(json.dumps(x,indent=2,allow_nan=False)+'\n')
def verify():
    lock=read(OUT/'FROZEN-BEFORE-MATH.json')
    for p,h in lock['files'].items():assert sha(p)==h,p
    assert read(OLD/'NATIVE-PREDICTIONS-FROZEN.json')['gates']['all_pass'] is False
    return lock
def review():
    x=read(OUT/'ROOT-REVIEW.json')
    assert x['frozen_before_math_sha256']==sha(OUT/'FROZEN-BEFORE-MATH.json') and x['pure_math_and_known_native_feasibility_allowed'] is True
def freeze():
    assert not(OUT/'FROZEN-BEFORE-MATH.json').exists() and not(OUT/'SYNTHETIC-RESULTS.json').exists()
    n=read(OLD/'NATIVE-PREDICTIONS-FROZEN.json');assert n['outputs']==24 and n['gates']['all_pass'] is False
    d={'status':'NEW_MATH_HYPOTHESES_ORIGINAL_NATIVE_INSTRUMENT_FAILURE_UNCHANGED',
      'models':list(f.MODEL_IDS),'scalar_shifts':[2,3],'observed_output_domain':'finitebinary32abs<=1',
      'optional_Float32_DAZ':'SetequivalentunderoutputFZandnormalpositive2^-k,k>=0; provenancealternative, notactualFloatnodeclaim.',
      'zero_minNormal_boundary':'Signed0gradualhalfminsubclosed;after-RNEzeroedgeM-halfminsubopen;before-RNEzeroedgeMopen. Before-RNEminnormalcellclippedtoM.',
      'synthetic_tests':['bothsigns:strictnormalrepresentatives+oneULPcorruption+allmodelagreement',
        'bothsigns:zeros/subnormals+minnormalmidpointandneighbors across3models',
        'exhaustiveFloatwordwindows ±16words around0,minnormal,2M,4M,8M forbothgains+allmodels+optionalDAZ',
        'inverseintervalendpointsandadjacentwordrejecttests forgeneratedobservations',
        'symbolicpositivezero preimages:gradual3,after25,165,823,before25,165,824 under2/3shifts',
        'generic125/126shiftspositivezero set>1billionrepresentedbyintervalnotenumerated',
        'oneglobalmodelcontrol:onegradual-onlypoint+oneFZ-onlypoint individuallycompatiblebutglobalintersectionempty'],
      'known_before_freeze':'OldnativeinstrumentfailureandpeerownedFPmodehelperboundaryfindingsknownselectioncontext; nooldnativeWAVclassificationdonebythisextensionbeforefreeze/tests.',
      'known_native_scope':'ALLmainq/e pairs:2histories*5probes*16384frames*2channels; noexcludedtails/zeros/subnormals. Preserveoriginalincompatibleindicesandallnewmodelcontradictions.',
      'global_gate':'ONEglobalmodelset intersectionacrossEVERYmainpair/channel/history/probe; perpointmodelchoiceforbidden.',
      'normal_criteria':'StrictINTERIORnormalabsword>00800000Floatliftrelationunchanged. Minnormaloutputmayroundupfromtinyproduct; usesexactcells/ambiguity. NoFZmodelrescuesinteriornormalwordmismatch.',
      'minnormal_review_counterexample':{'input':'0x01ffffff','quarter_gradual':'0x00ffffff','eighth_gradual':'0x00800000','strict_interior_normal':False},
      'stop':'Syntheticfailurestopsclassification; retainreceipts/noretune. Originalphysicalstudyfailedimmutably; noactual/refnewoutput.',
      'not_authorized':['newnativeDSP/audio/plugin/referenceoutputs','coefficientextraction','outputcorrection','production/Git/UI/devicechanges']}
    dump('DECLARATION.json',d)
    paths=[OUT/'ftz_math.py',OUT/'study.py',OUT/'PROPOSAL.md',OUT/'DECLARATION.json',
      MATH/'instrument_math.py',MATH/'FROZEN-BEFORE-MATH.json',MATH/'THIRD_PARTY_NOTICES.txt',
      OLD/'FROZEN-BEFORE.json',OLD/'JOBS.json',OLD/'PROTOCOL.json',OLD/'NATIVE-PREDICTIONS-FROZEN.json',OLD/'NATIVE-FAILURE.json',
      SDK/'framework/mpc_plugin.h',SDK/'bridge.cpp',SDK/'model.cpp',SDK/'render.dylib',
      Path(sys.executable).resolve(),Path(np.__file__)]
    files={str(p):sha(p) for p in paths};files.update(n['files'])
    for p in [OUT/'SOURCE-REVIEW-AMENDMENT.json',*sorted((OUT/'attempt1').rglob('*'))]:
        if p.is_file():files[str(p)]=sha(p)
    helper=OUT.parent/'color25-ftz-audit/SYNTHETIC-RESULT.json'
    if helper.exists():files[str(helper)]=sha(helper)
    dump('FROZEN-BEFORE-MATH.json',{'status':'ROOT_REVIEW_BEFORE_NEW_MATH_RESULTS',
      'files':files,'old_physical_freeze_sha256':sha(OLD/'FROZEN-BEFORE.json'),
      'old_native_receipt_sha256':sha(OLD/'NATIVE-PREDICTIONS-FROZEN.json'),
      'old_instrument_gate_still_false':True,'no_DSP_plugin_reference_or_audio_generation':True})
    print('FTZMathFreezeSHA',sha(OUT/'FROZEN-BEFORE-MATH.json'),'pins',len(files))
def synthetic():
    verify();review();assert not(OUT/'SYNTHETIC-RESULTS.json').exists()
    count=0;examples=[]
    boundary=f.compatibility_pair(0x00ffffff,0x00800000)
    assert boundary['both_IEEE_normal'] and not boundary['strict_normal_pair'] and boundary['strict_normal_word_compatible'] is None
    assert f.member(0x01ffffff,boundary['models']['gradual']['float_rank_intervals'])
    assert f.member(0x01ffffff,boundary['models']['fz_after_rne']['float_rank_intervals'])
    assert not boundary['models']['fz_before_rne']['float_compatible']
    for sign in [0,0x80000000]:
        for center in [0,0x00800000,0x01000000,0x01800000,0x02000000]:
            for positive in range(max(0,center-16),center+17):
                x=positive|sign
                for model in f.MODEL_IDS:
                    q=f.forward_float(x,2,model);e=f.forward_float(x,3,model)
                    comp=f.compatibility_pair(q,e);mrow=comp['models'][model]
                    assert mrow['real_compatible'] and f.member(x,mrow['float_rank_intervals'])
                    if model!='gradual':
                        assert f.forward_float(x,2,model,True)==q and f.forward_float(x,3,model,True)==e
                    for lo,hi in mrow['float_rank_intervals']:
                        for rank in set([lo,hi,(lo+hi)//2]):
                            w=m.unrank(rank)
                            assert f.forward_float(w,2,model)==q and f.forward_float(w,3,model)==e
                        for rank in [lo-1,hi+1]:
                            if f.FINITE_FIRST<=rank<f.FINITE_STOP:
                                w=m.unrank(rank)
                                assert not(f.forward_float(w,2,model)==q and f.forward_float(w,3,model)==e)
                    count+=1
    zero=f.compatibility_pair(0,0)
    assert zero['models']['gradual']['float_word_count']==3
    assert zero['models']['fz_after_rne']['float_word_count']==25165823
    assert zero['models']['fz_before_rne']['float_word_count']==25165824
    negative=f.compatibility_pair(0x80000000,0x80000000)
    assert all(negative['models'][name]['float_word_count']==zero['models'][name]['float_word_count'] for name in f.MODEL_IDS)
    assert f.compatibility_pair(0,0x80000000)['surviving_models']==[]
    broad=f.compatibility_pair(0,0,125,126)
    assert broad['models']['fz_before_rne']['float_word_count']>10**9
    for sign in [1,-1]:
        for delta in [-2,-1,0,1,2]:
            product=sign*(f.MIN_NORMAL+delta*m.power2(-151))
            outcomes={model:f.forward_real(product*4,2,model) for model in f.MODEL_IDS}
            for model,y in outcomes.items():
                assert m.contains(f.output_cell(y,model),product)
            examples.append({'exact_product':str(product),'output_words':outcomes})
    midpoint=f.MIN_NORMAL-f.HALF_MIN_SUBNORMAL
    assert f.forward_real(midpoint*4,2,'gradual')==0x00800000
    assert f.forward_real(midpoint*4,2,'fz_after_rne')==0x00800000
    assert f.forward_real(midpoint*4,2,'fz_before_rne')==0
    for x in [m.B('.03125'),m.B('-.03125'),m.B('.5'),m.B('-.5')]:
        q=f.forward_float(x,2,'gradual');e=f.forward_float(x,3,'gradual');c=f.compatibility_pair(q,e)
        assert c['strict_normal_word_compatible'] and set(c['surviving_models'])==set(f.MODEL_IDS)
        wrong=(e+1) if e>>31==0 else(e-1)
        assert f.compatibility_pair(q,wrong)['strict_normal_word_compatible'] is False
        assert f.compatibility_pair(q,wrong)['surviving_models']==[]
    a=f.compatibility_pair(2,1)['surviving_models']
    b=f.compatibility_pair(0x00800000,0)['surviving_models']
    assert a==['gradual'] and set(b)=={'fz_after_rne','fz_before_rne'} and not(set(a)&set(b))
    verify();dump('SYNTHETIC-RESULTS.json',{'all_declared_math_tests_pass':True,'float_boundary_forward_inverse_cases':count,
      'positive_zero_models':zero,'negative_zero_models':negative,'billion_word_symbolic_example':broad,
      'real_minNormal_boundary_examples':examples,'global_model_counterexample':{'point1':a,'point2':b,'global':[]},
      'optional_DAZ_equivalence_checked':True,'no_DSP_plugin_reference_audio_output':True,
      'freeze_sha256':sha(OUT/'FROZEN-BEFORE-MATH.json')})
    print('FTZsyntheticsPASS',count,'forward/inversecases; symbolic>1bwords; globalmodelcontrolPASS')
def classify():
    verify();review();assert read(OUT/'SYNTHETIC-RESULTS.json')['all_declared_math_tests_pass']
    assert not(OUT/'KNOWN-NATIVE-FEASIBILITY.json').exists()
    n=read(OLD/'NATIVE-PREDICTIONS-FROZEN.json');cells={};rows=[];global_models=set(f.MODEL_IDS);total=0
    for j in read(OLD/'JOBS.json')['jobs']:
        if j['kind']!='main':continue
        original={r['probe']:r for r in n['gates']['main_word_rows'] if r['job']==j['name']}
        for probe in j['probes']:
            audio=[]
            for scalar in ['quarter','eighth']:
                path=OLD/'renders/native-h2'/j['name']/scalar/probe;rate,a=wavfile.read(path)
                assert rate==96000 and a.dtype==np.float32 and a.shape==(j['frames'],2) and np.isfinite(a).all()
                audio.append(a[j['onset']:j['window_end']])
            local=set(f.MODEL_IDS);bad={name:[] for name in f.MODEL_IDS};ambiguous=[];strict_bad=[]
            for i in range(16384):
                for ch in range(2):
                    q,e=(int(a[i,ch].view(np.uint32)) for a in audio);key=f'{q:08x}/{e:08x}'
                    if key not in cells:cells[key]=f.compatibility_pair(q,e)
                    comp=cells[key];local&=set(comp['surviving_models']);global_models&=set(comp['surviving_models']);total+=1
                    if comp['boundary_or_underflow_ambiguity']:ambiguous.append([i,ch,key])
                    if comp['strict_normal_word_compatible'] is False:strict_bad.append([i,ch,key])
                    for name in f.MODEL_IDS:
                        if name not in comp['surviving_models']:bad[name].append([i,ch,key])
            old=original[probe]['incompatible_offsets']
            assert old==bad['gradual'],'Originalgradualfailuresmustreproduceexactly.'
            rows.append({'job':j['name'],'probe':probe,'pairs':32768,'old_gradual_incompatible_offsets':old,
              'model_incompatible_offsets':bad,'strict_normal_bad_offsets':strict_bad,
              'boundary_underflow_ambiguity_offsets':ambiguous,'local_global_model_set':sorted(local)})
    assert total==327680
    verify();dump('KNOWN-NATIVE-CELLS.json',{'cells':cells,'reconstruct_each_pair_from_pinned_raw_WAVs':True})
    dump('KNOWN-NATIVE-FEASIBILITY.json',{'status':'KNOWN_NATIVE_SELECTION_FEASIBILITY_NOT_NEW_BLIND_OUTPUT',
      'all327680_main_pairs_classified':True,'global_surviving_models':sorted(global_models),
      'ONE_global_model_exists':bool(global_models),'rows':rows,'cells_sha256':sha(OUT/'KNOWN-NATIVE-CELLS.json'),
      'old_physical_eligibility_still_false':True,'old_native_receipt_sha256':sha(OLD/'NATIVE-PREDICTIONS-FROZEN.json'),
      'source_math_freeze_sha256':sha(OUT/'FROZEN-BEFORE-MATH.json'),
      'no_model_per_point_selection_no_tolerance_fit_no_raw_omission':True,
      'no_actualH2_reference_or_newnative_output':True,'coefficient_extraction_authorized':False})
    print('Knownnativeclassified',total,'pairs; ONEglobalmodels',sorted(global_models),'oldfailurepreserved')
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('stage',choices=['freeze','synthetic','classify']);args=a.parse_args()
    try:{'freeze':freeze,'synthetic':synthetic,'classify':classify}[args.stage]()
    except Exception as e:
        name=args.stage.upper()+'-FAILURE.json'
        if not(OUT/name).exists():dump(name,{'exception':repr(e),'stage':args.stage,'failure_preserved':True,'no_DSP_plugin_reference_output':True})
        raise
