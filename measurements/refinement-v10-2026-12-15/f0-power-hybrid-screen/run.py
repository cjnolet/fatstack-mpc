#!/usr/bin/env python3
"""Frozen scalar-only partial-improvement screen on exact all-float R sets.

The preexisting standard-log hybrid helper is reused unchanged. No DSP/audio
renderer, fit, production source or new variant is introduced.
"""
import argparse
import ctypes
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent
V10=OUT.parent
EXACT=V10/'f0-key-float-inverse'
HYBRID=V10/'power-standard-log'
LIB=HYBRID/'scalar.dylib'
LABELS=['H0','H1','H2','H3','H4']
L=1.011566162109375
C=.9885520935058594
P=L*C
NORMAL=P*P


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def inventory(p):return {str(q):sha(q) for q in sorted(Path(p).rglob('*')) if q.is_file()}
def dump(p,v):
    def scalar(x):
        if isinstance(x,np.generic):return x.item()
        raise TypeError(type(x).__name__)
    text=json.dumps(v,indent=2,allow_nan=False,default=scalar)+'\n'
    with Path(p).open('x') as f:f.write(text)
def verify(files):
    for p,h in files.items():assert sha(p)==h,p
def number(word):return float(np.uint32(word).view(np.float32))


def freeze():
    assert not (OUT/'FROZEN-BEFORE.json').exists() and not (OUT/'RESULTS.json').exists()
    exact=read(EXACT/'FROZEN-BEFORE.json');verify(exact['files'])
    trace=read(EXACT/'TRACE-RECEIPT.json');verify(trace['files'])
    assert trace['all12_oldnative_and_actual_H2_audio_byte_exact']
    for role in ['native-h2','h2-arm64']:
        own=read(EXACT/('INVERSE-'+role+'.json'))
        assert own['query_count']==4998 and own['all_own_positive_controls_pass']
    ref=read(EXACT/'INVERSE-reference.json');assert ref['query_count']==4998 and ref['empty_or_invalid_queries']==0
    names=['scalar.cpp','FastApproxMath.h','scalar.dylib','COMPILED-BEFORE-OUTPUT.json',
           'DECLARATION.json','FROZEN-BEFORE-BUILD.json','RESULTS.json','REPORT.md',
           'DISTANCE-DIAGNOSTIC-DECLARATION.json','DISTANCE-DIAGNOSTIC.json','DISTANCE-DIAGNOSTIC-REPORT.md']
    files=inventory(OUT)
    for name in names:files[str(HYBRID/name)]=sha(HYBRID/name)
    for name in ['FROZEN-BEFORE.json','PROTOCOL.json','STRIP-AUDIT.json','TRACE-RECEIPT.json',
                 'INVERSE-native-h2.json','INVERSE-h2-arm64.json','INVERSE-reference.json','CONSTRAINT-COMPARISONS.json',
                 'baseline/model.cpp','baseline/FastApproxMath.h','FINAL-AUDIT.json']:
        files[str(EXACT/name)]=sha(EXACT/name)
    files|=trace['files']
    dump(OUT/'FROZEN-BEFORE.json',{
        'status':'SOURCE_OPERANDS_EXISTING_HELPER_FROZEN_BEFORE_SCALAR_SCREEN_OUTPUT',
        'files':files,'helper':str(LIB),'helper_API':'evaluate(size_t,constuint32_t*ratioWords,uint32_t*rowMajor5outputWords)',
        'purpose':'Post-observation reused-data scalar partial-improvement screen. No DSP/audio, fit, new variant or promotion.',
        'root_authorization':'Parent explicitly authorized freezing and computing this screen without another ROOT-GO; whole-model trial remains under separate root control.',
        'hypotheses':{
            'H0':'Current publicpow(floatratio,-.9f)',
            'H1':'publicExp2(-.9f*float(std::log2(floatratio)))',
            'H2':'publicExp2(float(-.9*std::log2(double(floatratio))))',
            'H3':'publicDecibels(-18.f*float(std::log10(floatratio)))',
            'H4':'publicDecibels(float(-18.*std::log10(double(floatratio))))'},
        'fixed_source_operands':'All4998 owned H2 strong envelope/threshold/R traces and exactreference float-word unions from completed f0-key-float-inverse. No source/envelope/threshold/normalization/input retune.',
        'ratio':'binary64 E/(binary64(T)*P²), exactexistingP=L*C. Sourceactivatedtruepostwarm. ratio>1 uses unchanged helper; otherwise everyvariant returns literalfloat1. Clamp ratio toFLTMAX before floatargument cast, same source order.',
        'normalization':{'L':L,'C':C,'P':P,'P_squared':NORMAL},
        'positive_control':'After the source unity branch, H0 output must exactly equal every4998 traced sourceR word before any reference score is interpreted. Stop/retain failure on mismatch.',
        'cohorts':'All4998; active642definedbytracedsourceR<1, inactive4356; crossed with everyrate, Gain, andrate/Gainjob. Keep everyquery and exactreference union.',
        'metrics':'Exactwordmembership and minimum dimensionlessR distance to allowedrefunion; mean distance, RMSdistance, max; strictimprove/regress/tie distancecounts vsH0 on samepoints. No audioFS claim and no fitted word/gain correction.',
        'previous_gate':'Original power-standard-log near-full-closure gate REMAINS FAILED. Existing reports/failures are immutable. This new finite partial-improvement screen does not revise any gate or authorize a source/audio candidate.',
        'limitations':'Conditional exactfloat/sharedLeft/uncompressedlow graph; identification selectedaftercoldnativefailure. No observedproprietaryinternalstate or proof of reference implementation. No independentvalidation or whole-plugin identity.',
        'retention':'Allrows/allvariants/allregressions retained. No changes to hybrid/exact/original freezes, recordings, source, Git, MPC or network.'})
    print('Frozen',sha(OUT/'FROZEN-BEFORE.json'),'dependencies',len(files),flush=True)


def summarize(rows,label):
    distances=np.array([r['variants'][label]['distance_to_reference_union'] for r in rows],np.float64)
    old=np.array([r['variants']['H0']['distance_to_reference_union'] for r in rows],np.float64)
    return {'points':len(rows),'word_membership':sum(r['variants'][label]['word_in_reference_union'] for r in rows),
        'mean_distance':float(np.mean(distances)) if len(rows) else None,
        'RMS_distance':float(np.sqrt(np.mean(distances*distances))) if len(rows) else None,
        'maximum_distance':float(np.max(distances)) if len(rows) else None,
        'improve_vs_H0':int(np.count_nonzero(distances<old)),
        'regress_vs_H0':int(np.count_nonzero(distances>old)),
        'tie_vs_H0':int(np.count_nonzero(distances==old))}


def analyze():
    lock=read(OUT/'FROZEN-BEFORE.json');verify(lock['files'])
    own=read(EXACT/'INVERSE-h2-arm64.json')['points']
    refs={(r['job'],r['global_frame']):r for r in read(EXACT/'INVERSE-reference.json')['points']}
    assert len(own)==4998 and len(refs)==4998
    envelope=np.array([r['owned_trace']['strong_envelope'] for r in own],np.float64)
    threshold=np.array([r['owned_trace']['strong_threshold'] for r in own],np.float64)
    ratio=envelope/(threshold*NORMAL)
    assert np.isfinite(ratio).all() and np.all(ratio>0)
    arguments=np.minimum(ratio,float(np.finfo(np.float32).max)).astype(np.float32)
    words=np.ascontiguousarray(arguments.view(np.uint32))
    outputs=np.empty((len(words),5),dtype=np.uint32)
    lib=ctypes.CDLL(str(LIB));api=lib.evaluate
    api.argtypes=[ctypes.c_size_t,np.ctypeslib.ndpointer(dtype=np.uint32,flags='C_CONTIGUOUS'),
                  np.ctypeslib.ndpointer(dtype=np.uint32,flags='C_CONTIGUOUS')];api.restype=None
    api(len(words),words,outputs)
    raw_outputs=outputs.copy()
    outputs[ratio<=1,:]=np.float32(1.).view(np.uint32)
    traced=np.array([r['owned_trace']['strong_R_word'] for r in own],np.uint32)
    equal=outputs[:,0]==traced
    if not equal.all():
        dump(OUT/'H0-FAILURE.json',{'all4998rows':[{'job':r['job'],'frame':r['global_frame'],
            'ratio':float(ra),'argument_word':int(w),'H0_word':int(v),'traced_R_word':int(t),'equal':bool(ok)}
            for r,ra,w,v,t,ok in zip(own,ratio,words,outputs[:,0],traced,equal)],
            'no_reference_interpretation_performed':True})
        raise AssertionError('H0 does not reproduce every traced R')
    # All own words have passed; only now interpret reference constraints.
    rows=[]
    for i,source in enumerate(own):
        ref=refs[(source['job'],source['global_frame'])];union=ref['inverse']['R_word_union']
        gain='G36' if source['job'].endswith('G36') else 'G0'
        row={'job':source['job'],'rate':source['rate'],'gain':gain,'global_frame':source['global_frame'],
            'live_frame':source['live_frame'],'source_envelope':float(envelope[i]),'source_threshold':float(threshold[i]),
            'source_ratio_double':float(ratio[i]),'source_ratio_float_word':int(words[i]),
            'source_R_word':int(traced[i]),'source_R':number(traced[i]),'source_branch_active':bool(ratio[i]>1),
            'cohort':'active' if number(traced[i])<1 else 'inactive',
            'reference_R_word_union':union,'variants':{}}
        for k,label in enumerate(LABELS):
            word=int(outputs[i,k]);value=number(word);member=any(a<=word<=z for a,z in union)
            distance=0. if member else min(min(abs(value-number(a)),abs(value-number(z))) for a,z in union)
            row['variants'][label]={'word':word,'R':value,'raw_helper_word_before_unity_branch':int(raw_outputs[i,k]),
                'word_in_reference_union':member,'distance_to_reference_union':distance}
        rows.append(row)
    assert sum(r['cohort']=='active' for r in rows)==642 and sum(r['cohort']=='inactive' for r in rows)==4356
    selections={'all':rows}
    for rate in [44100,48000,96000]:selections['rate/'+str(rate)]=[r for r in rows if r['rate']==rate]
    for gain in ['G0','G36']:selections['gain/'+gain]=[r for r in rows if r['gain']==gain]
    for job in sorted({r['job'] for r in rows}):selections['job/'+job]=[r for r in rows if r['job']==job]
    cohorts={}
    for key,population in selections.items():
        for cohort in ['all','active','inactive']:
            selected=population if cohort=='all' else [r for r in population if r['cohort']==cohort]
            cohorts[key+'/'+cohort]={label:summarize(selected,label) for label in LABELS}
    dump(OUT/'RESULTS.json',{'freeze_sha256':sha(OUT/'FROZEN-BEFORE.json'),
        'all4998_H0_words_exactly_equal_owned_trace':True,'rows':rows,'aggregates':cohorts,
        'units':'DimensionlessR distance to exactconditionalreference union, not audioFS error.',
        'prior_near_full_closure_gate_remains_failed':True,'no_fit_no_gate_change_no_candidate_or_new_audio':True})
    verify(lock['files'])
    dump(OUT/'FINAL-AUDIT.json',{'all_frozen_dependencies_unchanged':True,'dependency_count':len(lock['files']),
        'all4998_H0_trace_words_exact':True,'original_hybrid_and_exact_studies_unchanged':True,
        'results_sha256':sha(OUT/'RESULTS.json'),'source_sha256':sha(__file__),
        'helper_sha256':sha(LIB),'allrows_and_variants_retained':True,
        'no_DSP_audio_fit_candidate_product_Git_device_or_network_change':True})
    for cohort in ['all','active','inactive']:
        print(cohort,json.dumps(cohorts['all/'+cohort],indent=2),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['freeze','analyze']);a=parser.parse_args()
    freeze() if a.stage=='freeze' else analyze()
