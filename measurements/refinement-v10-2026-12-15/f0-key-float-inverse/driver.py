#!/usr/bin/env python3
"""Root-gated owned trace capture and conditional exact-float inverse analysis."""
import argparse
import ctypes
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from scipy.io import wavfile

sys.dont_write_bytecode=True
import prepare as p

OUT=p.OUT;OLD=p.OLD;POST=p.POST
NAMES=['Output','Fatness','Color','Gain']


def read(path):return p.read(path)
def sha(path):return p.sha(path)
def dump(path,value):
    def scalar(x):
        if isinstance(x,np.generic):return x.item()
        raise TypeError(type(x).__name__)
    text=json.dumps(value,indent=2,allow_nan=False,default=scalar)+'\n'
    with Path(path).open('x') as f:f.write(text)
def verify(files):
    for path,h in files.items():assert sha(path)==h,path
def rawsha(a):return hashlib.sha256(a.tobytes()).hexdigest()
def bits(x):return int(np.float32(x).view(np.uint32))
def jobs():return read(POST/'JOBS.json')['jobs']
def records():return [dict(j,probe=probe,key=j['name']+'/F0_C0/'+probe) for j in jobs() for probe in ['strong.wav','low.wav']]
def audio_path(role,row):return (OLD if role=='native-h2' else POST)/'renders'/role/row['key']
def trace_path(row):return OUT/'traces'/row['name']/row['probe'].replace('.wav','.npz')
def load(path,row):
    rate,a=wavfile.read(path);assert rate==row['rate'] and a.dtype==np.float32 and a.shape==(row['frames'],2) and np.isfinite(a).all()
    return np.ascontiguousarray(a)
def check():
    f=read(OUT/'FROZEN-BEFORE.json');verify(f['files'])
    assert f['old_failed_instrument_preserved'] and f['no_trace_or_exact_inverse_output_yet']
    return f
def go(stage):
    a=read(OUT/'ROOT-GO.json');assert a['frozen_before_sha256']==sha(OUT/'FROZEN-BEFORE.json') and stage in a['stages']
def failure(stage,error):
    target=OUT/(stage+'-FAILURE.json')
    if not target.exists():dump(target,{'stage':stage,'exception':repr(error),'retained_files':p.inventory(OUT/'traces')})


def trace():
    check();go('trace');assert not (OUT/'traces').exists() and not (OUT/'TRACE-RECEIPT.json').exists()
    build=read(OUT/'BUILD-BEFORE-TRACE.json');lib=ctypes.CDLL(build['binary']);api=lib.render_schedule_trace
    floats=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS')
    ints=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
    doubles=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
    api.argtypes=[ctypes.c_int,floats,floats,floats,ctypes.c_int,ints,floats,ctypes.c_int,ctypes.c_double,
        ctypes.c_int,ints,ints,doubles,floats,floats,ints,ints]
    api.restype=ctypes.c_int
    rows=[]
    try:
        for row in records():
            x=load(Path(row['input'])/row['probe'],row);y=np.full(x.shape,np.nan,np.float32)
            capacity=(len(x)+127)//128
            count=np.zeros(1,np.int32);frame=np.full(capacity,-1,np.int32)
            envelope=np.full(capacity,np.nan,np.float64);threshold=np.full(capacity,np.nan,np.float32)
            reduction=np.full(capacity,np.nan,np.float32);activated=np.full(capacity,-1,np.int32);awake=np.full(capacity,-1,np.int32)
            initial=np.ascontiguousarray([row['own_case']['parameters'][k] for k in NAMES],np.float32)
            status=api(len(x),x,y,initial,0,np.empty(0,np.int32),np.empty((0,4),np.float32),128,float(row['rate']),
                capacity,count,frame,envelope,threshold,reduction,activated,awake)
            assert status==0 and count[0]==capacity and np.isfinite(y).all()
            expected_frames=np.minimum((np.arange(capacity)+1)*128,len(x))-1
            assert np.array_equal(frame,expected_frames)
            target=trace_path(row);target.parent.mkdir(parents=True,exist_ok=True)
            assert not target.exists()
            np.savez(target,frame=frame,envelope=envelope,threshold=threshold,reduction=reduction,activated=activated,comp_awake=awake)
            old=load(audio_path('native-h2',row),row);actual=load(audio_path('h2-arm64',row),row)
            old_equal=y.tobytes()==old.tobytes();actual_equal=y.tobytes()==actual.tobytes()
            entry={'key':row['key'],'trace_file':str(target),'trace_sha256':sha(target),'calls':capacity,
                'instrument_audio_raw_sha256':rawsha(y),'old_native_raw_sha256':rawsha(old),'actual_H2_raw_sha256':rawsha(actual),
                'all_old_native_words_equal':old_equal,'all_actual_H2_words_equal':actual_equal,'channel_words':int(y.size)}
            rows.append(entry)
            if not old_equal or not actual_equal:
                bad=OUT/'trace-audio-failure'/row['key'];bad.parent.mkdir(parents=True,exist_ok=True);wavfile.write(bad,row['rate'],y)
                dump(OUT/'TRACE-PARITY-FAILURE.json',{'rows':rows,'failed_audio':str(bad),'no_trace_interpretation':True})
                raise AssertionError(('Instrument audio not unchanged',row['key']))
            print('trace audio exact',row['key'],flush=True)
        check()
        dump(OUT/'TRACE-RECEIPT.json',{'final_freeze_sha256':sha(OUT/'FROZEN-BEFORE.json'),'build_lock_sha256':sha(OUT/'BUILD-BEFORE-TRACE.json'),
            'records':rows,'files':p.inventory(OUT/'traces'),'all12_oldnative_and_actual_H2_audio_byte_exact':True,
            'total_audio_channel_words':sum(r['channel_words'] for r in rows),'trace_interpretation_not_performed':True})
    except Exception as e:failure('TRACE',e);raise


def verify_trace():
    check();t=read(OUT/'TRACE-RECEIPT.json');verify(t['files'])
    assert t['final_freeze_sha256']==sha(OUT/'FROZEN-BEFORE.json') and t['all12_oldnative_and_actual_H2_audio_byte_exact']
    assert len(t['records'])==12
    return t


def role_guard(role,job):
    if role=='native-h2':report=read(POST/'REUSED-NATIVE-CONTROLS.json')['new_conditional_pair_guards']
    else:report=read(POST/('RENDER-'+role+'.json'))['pair_guards']
    return next(r for r in report['rows'] if r['job']==job)['all_pass']


def inverse():
    check();go('inverse');verify_trace()
    import inverse_float as exact
    q={j['job']:j for j in read(OUT/'QUERYSET.json')['jobs']}
    all_own=[]
    for role in ['native-h2','h2-arm64','reference']:
        if role=='reference':
            assert all(r['own_positive_control_pass'] for r in all_own),'Own control failure: reference inference forbidden'
        rows=[]
        try:
            for job in jobs():
                strong_row=dict(job,probe='strong.wav',key=job['name']+'/F0_C0/strong.wav')
                low_row=dict(job,probe='low.wav',key=job['name']+'/F0_C0/low.wav')
                strong=load(audio_path(role,strong_row),strong_row);low=load(audio_path(role,low_row),low_row)
                frames=np.array(q[job['name']]['query_global_frames'],dtype=np.int64)
                guard=role_guard(role,job['name'])
                a=strong[frames,0];b=low[frames,0]
                compatible=(b!=0)&((a==0)|(np.signbit(a)==np.signbit(b)))
                eligible=compatible & guard
                indices=np.flatnonzero(eligible)
                unions=exact.exact_reduction_unions(np.abs(a[indices]),np.abs(b[indices])) if len(indices) else []
                inferred=dict(zip(map(int,indices),unions))
                if role!='reference':
                    ts=np.load(trace_path(strong_row));tl=np.load(trace_path(low_row))
                    lookup={int(n):i for i,n in enumerate(ts['frame'])};lookup_low={int(n):i for i,n in enumerate(tl['frame'])}
                for i,n in enumerate(frames):
                    result={'role':role,'job':job['name'],'rate':job['rate'],'global_frame':int(n),
                        'live_frame':int(n)-job['prefix_frames'],'strong_left':float(a[i]),'low_left':float(b[i]),
                        'postwarm_pair_guards_pass':bool(guard),'sign_zero_compatible':bool(compatible[i]),
                        'R_domain_upper_word':exact.R_LAST,'R_domain_upper_value':float(exact.R_MAX),
                        'status':'Exact conditional float-word union' if eligible[i] else 'Guard/sign/zero incompatible; no inference',
                        'inverse':inferred.get(i),'own_positive_control_pass':None}
                    if role!='reference':
                        k=lookup[int(n)];kl=lookup_low[int(n)]
                        known=bits(ts['reduction'][k]);union=inferred.get(i,{}).get('R_word_union',[])
                        allowed=any(lo<=known<=hi for lo,hi in union)
                        fixed=(bits(tl['reduction'][kl])==bits(1.) and ts['activated'][k]==1 and tl['activated'][kl]==1
                            and ts['comp_awake'][k]==1 and tl['comp_awake'][kl]==1)
                        result['owned_trace']={'strong_R':float(ts['reduction'][k]),'strong_R_word':known,
                            'low_R':float(tl['reduction'][kl]),'strong_envelope':float(ts['envelope'][k]),
                            'strong_threshold':float(ts['threshold'][k]),'low_uncompressed_active_checks':bool(fixed)}
                        result['own_positive_control_pass']=bool(guard and compatible[i] and fixed and allowed)
                    rows.append(result)
            receipt={'role':role,'final_freeze_sha256':sha(OUT/'FROZEN-BEFORE.json'),'trace_receipt_sha256':sha(OUT/'TRACE-RECEIPT.json'),
                'points':rows,'query_count':len(rows),'all_queries_retained':True,
                'empty_or_invalid_queries':sum(r['inverse'] is None or not r['inverse']['R_word_union'] for r in rows),
                'exact_allfloat_graph':True,'no_fitted_X_R_or_primary_correction':True}
            if role!='reference':receipt['all_own_positive_controls_pass']=all(r['own_positive_control_pass'] for r in rows)
            dump(OUT/('INVERSE-'+role+'.json'),receipt)
            if role!='reference':
                all_own.extend(rows)
                assert receipt['all_own_positive_controls_pass'],('Own exact graph/trace constraint failure',role)
            print(role,'retained queries',len(rows),'empty/invalid',receipt['empty_or_invalid_queries'],flush=True)
        except Exception as e:failure('INVERSE-'+role,e);raise
    check();verify_trace()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['check','trace','inverse']);a=parser.parse_args()
    {'check':check,'trace':trace,'inverse':inverse}[a.stage]()
