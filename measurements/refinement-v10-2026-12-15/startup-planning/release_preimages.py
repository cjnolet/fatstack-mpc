#!/usr/bin/env python3
"""Existing-audio compressor ratio cells and release recurrence identification."""
import argparse
import ctypes
import hashlib
import json
import math
from pathlib import Path
import shutil
import sys

import numpy as np

sys.dont_write_bytecode = True
import bounded_identification_v2 as b

OUT=Path(__file__).resolve().parent
PRIOR=OUT/'BOUNDS-V2-RESULTS.json'
CPP=OUT/'release_public.cpp'
HEADER=OUT/'FastApproxMath.h'
LIB=OUT/'release_public.dylib'
COMPILER=Path('/Library/Developer/CommandLineTools/usr/bin/clang++')
FIRST,LAST=0x3f800001,0x40800000 # strictly>1 through4, complete positive float word interval
LAWS=['double_increment_FMA','float_increment_FMA','float_decay_FMA']
NODE_NAMES=['fastdb0','fastdb1_B','limiter_L','ceiling_C','P','P_squared_normalization',
            'float_P','float_P_squared','linear_B_times_P','fastdb_plus_p1','fastdb_minus_p1',
            'fastdb_minus100','standard_threshold_F0','current_attack','current_release']


def dependencies():
    return b.operands()|{str(PRIOR):b.sha(PRIOR),str(CPP):b.sha(CPP),str(HEADER):b.sha(HEADER),
        str(Path(__file__)):b.sha(__file__),str(COMPILER):b.sha(COMPILER),
        str(OUT/'RECIPROCAL-RESULTS.json'):b.sha(OUT/'RECIPROCAL-RESULTS.json')}


def freeze():
    assert not HEADER.exists()
    shutil.copyfile(b.SOURCE/'FastApproxMath.h',HEADER)
    b.write_new('RELEASE-FROZEN-BEFORE.json',{
        'purpose':'Post-observation identification of one retained failure; public scalar math/intervals only, never candidate/reference audio.',
        'files':dependencies(),
        'build_command':[str(COMPILER),'-std=c++17','-O2','-fno-fast-math','-ffp-contract=off','-dynamiclib',str(CPP),'-o',str(LIB)],
        'ratio_preimages':{'argument_domain':[1.,4.],'first_word':FIRST,'last_word':LAST,
            'method':'Enumerate every positive float argument in(1,4] through unchanged public negativepow. Collect complete equal-output runs, preserving nonmonotone/disjoint cells. Expand run endpoints to conservative float32 round-to-nearest real-input cells. Also include[0,1] where unity branch returns1.',
            'scope':'Complete within declared ratio0..4. This is wider than all known current startup ratios (~1..1.8), but not a claim about unbounded proprietary state.',
            'R_values':'All permitted float R values between the prior exact scalar bounds; public outputs must lie on observed modulo64 word lattice. Empty reference cells are retained.',
            'no_fitted_reduction':'No R/ratio word is selected to synthesize audio.'},
        'release_classification':'A full/half frame qualifies only if current and reference R bounds are<1, both frames n-1/n have nonempty eligible ratio cells, and source-known level upper at n is strictly below both own envelope lower at n-1 and reference inferred E lower at n-1. Use every qualifying frame/run, no chosen single-frame window.',
        'reference_effective_E':'Ratio cells times existing detectorNormalization=P^2 at fixed threshold1; conditional coordinates, not observed proprietary state.',
        'own_E':'Use all-float X preimages from unchanged exact G2 controls, propagated current double envelope with fixed attack/release. No source/model retune.',
        'coordinate_factor_identification':'For every release point divide every reference E-cell by the full own-E interval. Intersect all resulting factor unions. Report hulls, means/population variance/std and global union. A surviving K is identification only, never an output correction or model constant.',
        'free_initial_state_test':'On each complete unambiguous release run, start from the full reference E-cell union at preceding frame and repeatedly apply unchanged double-FMA release with level bounds then intersect next reference E cells. This permits arbitrary first-attack state. Report survival and first contradiction for every run.',
        'envelope_alternatives':{'attacks':b.ATTACKS,'detectors':['current_double_Gain','float32_Gain_boundary'],
            'state_arithmetic':LAWS,'release':b.RELEASE,
            'float_details':'Level is rounded float; float state starts0. Increment form fmaf(float(k),float(level-state),state). Decay form fmaf(float(1-k),float(state-level),level). Enumerate every float state and level inside conservative bounds, not just endpoints. Abort/retain if100000state/1000level/1000000pair cap exceeded.',
            'interpretation':'Additional predeclared standard float-vs-double alternatives only; no unrelated formula/constant variants.'},
        'positive_controls':'Every H2 current-negativepow ratio bound must intersect generated ratio-cell union, every eligible full/half current literal/double detector own E must survive; helper nodes must reproduce known B,L,C,P/normalization values.',
        'primary_scores':'Complete v9 raw recordings/scores untouched, including prefix/startup/tail; no alignment/normalization/fitted gain in primary.',
        'retention':'All previous code/freezes/results/failures remain unchanged. New failures retained. No production candidate/build/audio/device/Git actions.',
        'authorization':'Parent explicitly approved release-only preimages, labeled identification fits, public-node inspection and predeclared float-envelope alternatives.'})


def loadlib():
    lib=ctypes.CDLL(str(LIB))
    lib.negative_power_grid.argtypes=[ctypes.c_uint32,ctypes.c_size_t,ctypes.POINTER(ctypes.c_uint32)]
    lib.negative_power_grid.restype=None
    lib.public_nodes.argtypes=[ctypes.POINTER(ctypes.c_double)];lib.public_nodes.restype=None
    lib.float_envelope_bounds.argtypes=[ctypes.c_size_t,ctypes.POINTER(ctypes.c_double),ctypes.POINTER(ctypes.c_double),
        ctypes.c_double,ctypes.c_double,ctypes.c_int,ctypes.POINTER(ctypes.c_double),ctypes.POINTER(ctypes.c_uint64)]
    lib.float_envelope_bounds.restype=ctypes.c_int
    return lib


def check_dependencies():
    lock=json.loads((OUT/'RELEASE-FROZEN-BEFORE.json').read_text())
    assert lock['files']==dependencies()
    return lock


def build_lock():
    lock=check_dependencies()
    assert LIB.exists()
    b.write_new('RELEASE-BUILD-BEFORE.json',{'freeze_sha256':b.sha(OUT/'RELEASE-FROZEN-BEFORE.json'),
        'library':str(LIB),'sha256':b.sha(LIB),'compiler_sha256':b.sha(COMPILER),
        'command':lock['build_command'],'production_or_plugin_build':False})


def merge(intervals):
    result=[]
    for low,high in sorted(intervals):
        if result and low<=result[-1][1]:result[-1][1]=max(result[-1][1],high)
        else:result.append([float(low),float(high)])
    return result


def intersect(a,z):
    result=[];i=j=0
    while i<len(a) and j<len(z):
        lo=max(a[i][0],z[j][0]);hi=min(a[i][1],z[j][1])
        if lo<=hi:result.append([lo,hi])
        if a[i][1]<z[j][1]:i+=1
        else:j+=1
    return merge(result)


def statistics(values):
    a=np.asarray(values,dtype=float)
    return {'count':int(a.size),'minimum':float(a.min()),'maximum':float(a.max()),
        'mean':float(a.mean()),'population_variance':float(a.var()),'population_std':float(a.std())} if a.size else {'count':0}


def real_cells(word_runs):
    result=[]
    for first,last in word_runs:
        l=np.uint32(first);h=np.uint32(last)
        lo=(float((l-1).view(np.float32))+float(l.view(np.float32)))/2
        hi=(float(h.view(np.float32))+float((h+1).view(np.float32)))/2
        result.append([max(1.,lo),hi])
    return merge(result)


def level_bounds(xlow,xhigh,detector):
    levels=[]
    for x in [xlow,xhigh]:
        gain=x*float(b.G)
        if detector=='float32_Gain_boundary':gain=gain.astype(np.float32).astype(float)
        levels.append(np.max(gain,axis=1)*b.LINEAR)
    return np.array(levels).T


def recurrence_runs(frames):
    result=[]
    for n in frames:
        if not result or n!=result[-1][-1]+1:result.append([int(n)])
        else:result[-1].append(int(n))
    return result


def analyze():
    check_dependencies()
    build=json.loads((OUT/'RELEASE-BUILD-BEFORE.json').read_text());assert b.sha(LIB)==build['sha256']
    lib=loadlib()
    nodes=np.empty(15,dtype=np.float64);lib.public_nodes(nodes.ctypes.data_as(ctypes.POINTER(ctypes.c_double)))
    named_nodes=dict(zip(NODE_NAMES,map(float,nodes)))
    assert named_nodes['fastdb0']==1 and named_nodes['standard_threshold_F0']==1
    assert named_nodes['linear_B_times_P']==b.LINEAR and named_nodes['P_squared_normalization']==b.NORMAL
    for name,value in named_nodes.items():print(name,repr(value),flush=True)
    prior=json.loads(PRIOR.read_text())
    current={level:{role:{} for role in b.ROLES} for level in ['full','half']}
    for point in prior['points']:
        if point['hypothesis']=='current_literal/current_double_Gain':
            current[point['level']][point['role']][point['live_frame']]=point
    # Enumerate the unchanged public scalar function, not an audio model.
    grid=np.empty(LAST-FIRST+1,dtype=np.uint32)
    lib.negative_power_grid(FIRST,len(grid),grid.ctypes.data_as(ctypes.POINTER(ctypes.c_uint32)))
    assert np.all((grid&63)==0)
    changes=np.flatnonzero(grid[1:]!=grid[:-1])+1
    starts=np.r_[0,changes];ends=np.r_[changes-1,len(grid)-1]
    requested=set()
    for roles in current.values():
        for points in roles.values():
            for point in points.values():
                lo,hi=map(lambda x:int(np.float32(x).view(np.uint32)),point['R_observation_bounds'])
                requested.update(range(((lo+63)//64)*64,hi+1,64))
    selected=np.isin(grid[starts],np.array(sorted(requested),dtype=np.uint32))
    maps={key:[] for key in requested}
    for first,last,gain in zip(starts[selected],ends[selected],grid[starts[selected]]):
        maps[int(gain)].append([FIRST+int(first),FIRST+int(last)])
    mapping_cells={key:real_cells(runs) for key,runs in maps.items()}
    grid_summary={'first_word':FIRST,'last_word':LAST,'argument_words':len(grid),
        'gain_word_sha256':hashlib.sha256(grid.tobytes()).hexdigest(),'all_gain_words_mod64_zero':True,
        'total_function_runs':len(starts),'requested_gain_words':len(requested),
        'requested_gain_words_with_preimage':sum(bool(x) for x in maps.values()),
        'maximum_disjoint_runs_per_requested_gain':max(map(len,maps.values()))}
    del grid
    results=[];all_cells=[]
    for level,roles in current.items():
        own=b.read('h2-arm64','G2',level)[b.PRE:b.PRE+b.COUNT]
        xlow,xhigh,counts=b.inverse_x(np.abs(own))
        lv=level_bounds(xlow,xhigh,'current_double_Gain')
        own_ratio=b.envelope_bounds(xlow,xhigh,b.ATTACKS['current_literal'],'current_double_Gain')
        own_E=own_ratio*b.NORMAL
        cells={role:{} for role in b.ROLES}
        positive_control=[]
        for role,points in roles.items():
            for n,point in points.items():
                lo,hi=map(lambda x:int(np.float32(x).view(np.uint32)),point['R_observation_bounds'])
                union=[]
                for word in range(((lo+63)//64)*64,hi+1,64):union.extend(mapping_cells[word])
                if lo<=0x3f800000<=hi:union.append([0.,1.])
                cells[role][n]=merge(union)
                all_cells.append({'level':level,'role':role,'live_frame':n,'R_bounds':point['R_observation_bounds'],
                    'ratio_real_cell_union':cells[role][n]})
                if role=='h2-arm64':positive_control.append(bool(intersect(cells[role][n],[list(own_ratio[n])])))
        assert all(positive_control),('Own-source ratio-cell positive control',level)
        reference_E={n:[[a*b.NORMAL,z*b.NORMAL] for a,z in union] for n,union in cells['reference'].items()}
        release=[]
        for n in range(1,b.COUNT):
            if all(n in roles[r] and n-1 in roles[r] and cells[r][n] and cells[r][n-1] for r in b.ROLES):
                if roles['reference'][n]['R_observation_bounds'][1]<1 and roles['h2-arm64'][n]['R_observation_bounds'][1]<1:
                    if lv[n,1]<min(own_E[n-1,0],reference_E[n-1][0][0]):release.append(n)
        runs=recurrence_runs(release)
        factors=[];factor_intersection=[[0.,4.]];midpoints=[];low_hulls=[];high_hulls=[]
        first_empty=None
        for n in release:
            union=merge([[a/own_E[n,1],z/own_E[n,0]] for a,z in reference_E[n]])
            factor_intersection=intersect(factor_intersection,union)
            if not factor_intersection and first_empty is None:first_empty=n
            low_hulls.append(union[0][0]);high_hulls.append(union[-1][1]);midpoints.append((union[0][0]+union[-1][1])/2)
            factors.append({'live_frame':n,'factor_union':union,'own_E_bounds':list(map(float,own_E[n])),
                'reference_E_union':reference_E[n],'level_bounds':list(map(float,lv[n]))})
        recurrence=[]
        for run in runs:
            running=reference_E[run[0]-1];first_failure=None;survived=0
            for n in run:
                propagated=[[math.fma(b.RELEASE,lv[n,0]-lo,lo),math.fma(b.RELEASE,lv[n,1]-hi,hi)] for lo,hi in running]
                running=intersect(merge(propagated),reference_E[n])
                if not running:first_failure=n;break
                survived+=1
            recurrence.append({'first_release_frame':run[0],'last_release_frame':run[-1],'points':len(run),
                'survived_points':survived,'first_contradiction':first_failure,'surviving_final_E_union':running,
                'initial_E_free_within_reference_cells':True})
        alternatives=[]
        for attack_name,attack in b.ATTACKS.items():
            for detector in ['current_double_Gain','float32_Gain_boundary']:
                levels=level_bounds(xlow,xhigh,detector)
                envelopes={'double_increment_FMA':b.envelope_bounds(xlow,xhigh,attack,detector)*b.NORMAL}
                stats_by={}
                for kind,name in [(0,'float_increment_FMA'),(1,'float_decay_FMA')]:
                    output=np.empty((b.COUNT,2),dtype=np.float64);stats=np.zeros(3,dtype=np.uint64)
                    low=np.ascontiguousarray(levels[:,0]);high=np.ascontiguousarray(levels[:,1])
                    error=lib.float_envelope_bounds(b.COUNT,low.ctypes.data_as(ctypes.POINTER(ctypes.c_double)),
                        high.ctypes.data_as(ctypes.POINTER(ctypes.c_double)),attack,b.RELEASE,kind,
                        output.ctypes.data_as(ctypes.POINTER(ctypes.c_double)),stats.ctypes.data_as(ctypes.POINTER(ctypes.c_uint64)))
                    assert error==0,('Retained float enumeration cap exceeded',level,attack_name,detector,name,error)
                    envelopes[name]=output;stats_by[name]=list(map(int,stats))
                for name,envelope in envelopes.items():
                    for role in b.ROLES:
                        failed_all=[n for n,union in cells[role].items() if not intersect(union,[list(envelope[n]/b.NORMAL)])]
                        failed_release=[n for n in release if n in failed_all]
                        alternatives.append({'attack':attack_name,'detector':detector,'arithmetic':name,'role':role,
                            'all_eligible_points':len(cells[role]),'all_failed_frames':failed_all,
                            'release_points':len(release),'release_failed_frames':failed_release,
                            'float_enumeration_stats_max_state_words_level_words_total_pairs':stats_by.get(name)})
        result={'level':level,'own_positive_control_points':len(positive_control),'own_positive_control_all_pass':all(positive_control),
            'empty_reference_cells':[n for n,union in cells['reference'].items() if not union],
            'release_frames':release,'release_runs':[[r[0],r[-1],len(r)] for r in runs],
            'constant_factor_global_intersection':factor_intersection,'constant_factor_first_empty_frame':first_empty,
            'point_factor_lower_hulls':statistics(low_hulls),'point_factor_upper_hulls':statistics(high_hulls),
            'point_factor_hull_midpoints':statistics(midpoints),
            'hull_only_all_point_intersection':[max(low_hulls),min(high_hulls)] if release else None,
            'point_factors':factors,'unchanged_double_release_with_free_initial_state':recurrence,
            'envelope_alternatives':alternatives}
        results.append(result)
        print(level,'release points',len(release),'runs',result['release_runs'],'K intersection',factor_intersection,flush=True)
        print('factor_midpoints',result['point_factor_hull_midpoints'],flush=True)
        print('free_initial_state_release_runs',recurrence,flush=True)
    b.write_new('RELEASE-RESULTS.json',{'freeze_sha256':b.sha(OUT/'RELEASE-FROZEN-BEFORE.json'),
        'build_lock_sha256':b.sha(OUT/'RELEASE-BUILD-BEFORE.json'),'public_nodes':named_nodes,'grid':grid_summary,
        'results':results,'all_ratio_cells':all_cells,
        'scope':'Conditional existing-data identification only; no fitted primary correction, source retune, generated audio or identity claim.'})
    check_dependencies();assert b.sha(LIB)==build['sha256']


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['freeze','build-lock','analyze'])
    arg=parser.parse_args().stage
    {'freeze':freeze,'build-lock':build_lock,'analyze':analyze}[arg]()
