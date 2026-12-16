#!/usr/bin/env python3
"""Separately frozen five-way scalar check; no plugin/audio rendering path."""
import ctypes
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
sys.dont_write_bytecode = True
import numpy as np

OUT=Path(__file__).resolve().parent
V10=OUT.parent
BASE=OUT.parents[2]
ACTIVE=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK/plugins/Fatstack/src')
INPUT=V10/'power-operation-order/POINTS-INPUT.json'
VARIANTS=['H0','H1','H2','H3','H4']

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path):return json.loads(Path(path).read_text())
def dump(name,obj):
    with(OUT/name).open('x')as stream:stream.write(json.dumps(obj,indent=2,allow_nan=False)+'\n')
def value(word):return float(np.uint32(word).view(np.float32))

def freeze():
    assert not(OUT/'FROZEN-BEFORE-BUILD.json').exists()
    shutil.copyfile(ACTIVE/'FastApproxMath.h',OUT/'FastApproxMath.h')
    prior=V10/'power-reciprocal-planning/PRIOR-AUDIT.json'
    inventory=read(prior)['files'];hits=[]
    for name in inventory:
        text=Path(name).read_text(errors='replace')
        for match in re.finditer(r'std::log2|std::log10|\blog2f\b|\blog10f\b',text):
            line=text.count('\n',0,match.start())+1
            hits.append({'path':name,'line':line,'context':'\n'.join(text.splitlines()[max(0,line-3):line+3])})
    dump('PRIOR-AUDIT.json',{'scope':'Bounded tools/plugins/desktop and retained v4-v9 research inventory; duplicate build/project/cache trees excluded as earlier487-source audit.',
        'source_files':len(inventory),'current_source_hashes':{name:sha(name)for name in inventory},'standard_log_hits':hits,
        'exact_post_envelope_hybrids_found':False,
        'related_prior':'tools/research_dynamics_v5.py domain3 takes standard log2(level/threshold) BEFORE envelope smoothing, then public exp2(float(-.9*env)); that changes envelope coordinates and does not test fixed-current-envelope post-log H1-H4.',
        'other_prior':'Standard std::pow changes both logarithm/exponential. Standard log10 metric/inverse-parameter diagnostics are not compressor hybrids.',
        'limit':'Bounded literal and manual semantic source audit, not a proof against every equivalent source expression.'})
    points=read(INPUT);assert len(points['points'])==16332 and len(points['ratio_words_unique'])==2029
    declaration={'status':'BEFORE_BUILD_OR_NEW_SCALAR_OUTPUT','scope':'One fixed five-way reused scalar discriminator, not model/audio/promotion.',
        'variants':{'H0':'Current fatstackMath::pow(floatratio,-.9f)',
                    'H1':'fastExp2(float(-.9f*float(std::log2(floatratio))))',
                    'H2':'fastExp2(float(-.9*std::log2(double(floatratio))))',
                    'H3':'fastDecibels(float(-18.f*float(std::log10(floatratio))))',
                    'H4':'fastDecibels(float(-18.*std::log10(double(floatratio))))'},
        'constant_scope':'Only exact requested -.9f/-.9/-18.f/-18. literals; public existing exp2/decibels unchanged. No standard exponential/pow substitution.',
        'precision':'std::log2(float)/std::log10(float) overloads return float in H1/H3; H2/H4 calculate standard log and multiply in double then cast to float. All accepted exp2/decibels operations retain their existing explicit float/FMA order; contraction off.',
        'input':'Same immutable2029ratio words and16332 existing current_literal/current_double_Gain own/reference full/half points; at most2words per point. Original inclusive float-bound enumeration and unity branch retained.',
        'fixed':'Envelope/coordinate/Gain/threshold/normalization/ratio bounds unchanged; production/Gain helper and prior evidence/archive sources untouched.',
        'controls':'H0 word table must equal prior C++ positive word table, frozen Python fast_pow and every saved gain-bound/necessary-compatibility flag; ownH0 has0necessary failures.',
        'metrics':'Retain necessary min/max overlap and exact enumerated gain-word intersection, all variants and regression/closure frames. Bounds-only identification; immutable waveform scores unchanged.',
        'gate':'No source/audio candidate without near-full closure and separate root decision. All four predeclared variants retained even on failure; no expansion under this freeze.'}
    dump('DECLARATION.json',declaration)
    command=['/usr/bin/clang++','-std=c++17','-O3','-ffp-contract=off','-fno-fast-math','-DNDEBUG','-arch','arm64','-mmacosx-version-min=11.0','-fvisibility=hidden','-shared','-dynamiclib','-isysroot','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1',str(OUT/'scalar.cpp'),'-o',str(OUT/'scalar.dylib')]
    files=[Path(__file__),OUT/'scalar.cpp',OUT/'FastApproxMath.h',OUT/'DECLARATION.json',OUT/'PRIOR-AUDIT.json',INPUT,
        V10/'power-operation-order/RATIO-EVALUATIONS.json',V10/'power-operation-order/FROZEN-BEFORE-BUILD.json',
        V10/'startup-planning/BOUNDS-V2-RESULTS.json',V10/'startup-planning/bounded_identification_v2.py',
        ACTIVE/'FastApproxMath.h',ACTIVE/'Fatstack.cpp',ACTIVE/'FloatGainMapping.h']
    dump('FROZEN-BEFORE-BUILD.json',{'status':'BEFORE_PUBLIC_SCALAR_BUILD_OR_OUTPUT','files':{str(p):sha(p)for p in files},'command':command,'compiler':subprocess.check_output(['/usr/bin/clang++','--version'],text=True),'new_audio_outputs':0})
    print('freeze_sha256',sha(OUT/'FROZEN-BEFORE-BUILD.json'))

def check():
    frozen=read(OUT/'FROZEN-BEFORE-BUILD.json')
    for path,digest in frozen['files'].items():assert sha(path)==digest,path
    return frozen

def build():
    frozen=check();assert not(OUT/'scalar.dylib').exists()
    result=subprocess.run(frozen['command'],capture_output=True,text=True)
    with(OUT/'compile.log').open('x')as f:f.write(result.stdout+result.stderr)
    receipt={'freeze_sha256':sha(OUT/'FROZEN-BEFORE-BUILD.json'),'command':frozen['command'],'returncode':result.returncode,'log_sha256':sha(OUT/'compile.log')}
    if result.returncode:dump('BUILD-FAILURE.json',receipt);raise RuntimeError(result.stderr)
    receipt['library_sha256']=sha(OUT/'scalar.dylib');check();dump('COMPILED-BEFORE-OUTPUT.json',receipt)
    print('library_sha256',receipt['library_sha256'])

def evaluate():
    check();assert sha(OUT/'scalar.dylib')==read(OUT/'COMPILED-BEFORE-OUTPUT.json')['library_sha256']
    inputs=read(INPUT);words=np.ascontiguousarray(inputs['ratio_words_unique'],np.uint32);output=np.full((len(words),5),0xffffffff,np.uint32)
    api=ctypes.CDLL(str(OUT/'scalar.dylib')).evaluate;pointer=np.ctypeslib.ndpointer(dtype=np.uint32,flags='C_CONTIGUOUS');api.argtypes=[ctypes.c_size_t,pointer,pointer];api.restype=None;api(len(words),words,output)
    assert np.isfinite(output.view(np.float32)).all()and np.all(output.view(np.float32)>0)
    prior=read(V10/'power-operation-order/RATIO-EVALUATIONS.json');old={r['ratio_word']:r['output_gain_words'][0]for r in prior['rows']}
    assert all(int(output[n,0])==old[int(w)]for n,w in enumerate(words))
    spec=importlib.util.spec_from_file_location('frozen_v2_bounds',V10/'startup-planning/bounded_identification_v2.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    assert np.array_equal(output[:,0],module.fast_pow(words.view(np.float32)).view(np.uint32))
    table={int(w):output[n].tolist()for n,w in enumerate(words)}
    dump('RATIO-EVALUATIONS.json',{'variants':VARIANTS,'rows':[{'ratio_word':int(w),'output_gain_words':table[int(w)]}for w in words],'H0_exact_prior_Cpp_and_Python':True})
    counts={(v,l,r):{'eligible':0,'necessary_compatible':0,'discrete_compatible':0,'new_necessary_failures':[],'closed_baseline_failures':[],'all_necessary_failures':[],'all_discrete_failures':[]}for v in VARIANTS for l in ['full','half']for r in ['h2-arm64','reference']}
    point_masks=[]
    for index,p in enumerate(inputs['points']):
        necessary_mask=discrete_mask=0;lo,hi=p['R_observation_bounds']
        for v,name in enumerate(VARIANTS):
            gain_words={0x3f800000}if p['include_unity_branch']else set();gain_words.update(table[u][v]for u in p['ratio_float_words']);ordered=sorted(gain_words);minimum,maximum=value(ordered[0]),value(ordered[-1])
            necessary=maximum>=lo and minimum<=hi;discrete=any(lo<=value(u)<=hi for u in ordered)
            if v==0:assert necessary is p['compatible']and[minimum,maximum]==p['gain_model_bounds']
            necessary_mask|=int(necessary)<<v;discrete_mask|=int(discrete)<<v;s=counts[name,p['level'],p['role']];s['eligible']+=1;s['necessary_compatible']+=necessary;s['discrete_compatible']+=discrete
            if not necessary:s['all_necessary_failures'].append(p['live_frame'])
            if not discrete:s['all_discrete_failures'].append(p['live_frame'])
            if p['compatible']and not necessary:s['new_necessary_failures'].append(p['live_frame'])
            if not p['compatible']and necessary:s['closed_baseline_failures'].append(p['live_frame'])
        point_masks.append([index,necessary_mask,discrete_mask])
    summaries=[{'variant':v,'level':l,'role':r}|s for(v,l,r),s in counts.items()]
    assert all(not s['all_necessary_failures']for(v,l,r),s in counts.items()if v=='H0'and r=='h2-arm64')
    check();dump('RESULTS.json',{'status':'BOUNDED_SCALAR_IDENTIFICATION_ONLY_NO_CANDIDATE','freeze_sha256':sha(OUT/'FROZEN-BEFORE-BUILD.json'),'ratio_table_sha256':sha(OUT/'RATIO-EVALUATIONS.json'),'points_input_sha256':sha(INPUT),'controls':{'H0_exact_prior_Cpp_and_Python':True,'all16332_saved_bounds_flags_reproduced':True,'ownH0_all_eligible_pass':True},'variants':VARIANTS,'summaries':summaries,'point_mask_schema':'[zero-based index into frozen POINTS-INPUT.points, necessary compatibility bitmask, exact enumerated gain-word compatibility bitmask]; bit positions H0,H1,H2,H3,H4. Every point and output is retained directly or by immutable input/table reference.','point_masks':point_masks,'primary_audio_scores':'UNCHANGED; no audio generated or corrected.'})
    for s in summaries:print(s['variant'],s['level'],s['role'],s['necessary_compatible'],'/',s['eligible'],'new',len(s['new_necessary_failures']),'closed',len(s['closed_baseline_failures']),'discrete',s['discrete_compatible'])
    print('results_sha256',sha(OUT/'RESULTS.json'))

if __name__=='__main__':{'freeze':freeze,'build':build,'evaluate':evaluate}[sys.argv[1]]()
