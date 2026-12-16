#!/usr/bin/env python3
"""Root-gated existing-artifact native/H2/reference measurements; never builds."""
import argparse,ctypes,math,subprocess,sys
from pathlib import Path
sys.dont_write_bytecode=True
import numpy as np
from scipy.io import wavfile
import prepare as p
OUT=p.OUT
ROLES=['h2-arm64','reference']

def check():
    f=p.read(OUT/'FROZEN-BEFORE.json');p.verify(f['files'])
    assert f['records_per_role']==84 and f['raw_source_sha256']==p.RAW_SHA
    assert p.sha(p.CANONICAL/'plugins/Fatstack/src/Fatstack.cpp')==p.RAW_SHA
    return f
def go(stage):
    a=p.read(OUT/'ROOT-GO.json')
    assert a['frozen_before_sha256']==p.sha(OUT/'FROZEN-BEFORE.json') and stage in a['stages']
    if stage in ROLES:
        assert a.get('native_lock_sha256')==p.sha(OUT/'NATIVE-PREDICTIONS-FROZEN.json')
    if stage=='reference':assert a.get('h2_receipt_sha256')==p.sha(OUT/'RENDER-h2-arm64.json')
def failure(stage,error):
    q=OUT/(stage+'-FAILURE.json')
    if not q.exists():p.dump(q,dict(stage=stage,error=repr(error),all_partial_outputs_retained=True,no_retry_or_retune=True))
def rawsha(x):return p.hashlib.sha256(x.tobytes()).hexdigest()
def metric(a,b):
    d=a.astype(np.float64)-b.astype(np.float64);v=np.abs(d)
    rms=float(np.sqrt(np.mean(d*d)));rr=float(np.sqrt(np.mean(b.astype(np.float64)**2)))
    u,w=a.view(np.uint32),b.view(np.uint32)
    ur=np.where(u&0x80000000,~u,u^0x80000000).astype(np.int64)
    wr=np.where(w&0x80000000,~w,w^0x80000000).astype(np.int64)
    return dict(max_FS=float(np.max(v)),RMS_FS=rms,reference_RMS_FS=rr,
        relative_RMS_db=20*math.log10(rms/rr) if rms and rr else None,
        equal_words=int(np.count_nonzero(u==w)),words=int(a.size),byte_exact=a.tobytes()==b.tobytes(),
        count_above_1e_minus6=int(np.count_nonzero(v>1e-6)),passes_1e_minus6=bool(np.max(v)<=1e-6),
        maximum_ordered_Float_distance=int(np.max(np.abs(ur-wr))),
        maximum_frame_channel=list(map(int,np.unravel_index(np.argmax(v),v.shape))))
def scored(a,b,row):
    windows=dict(prefix=(0,row['prefix']),active=(row['active_begin'],row['tail_begin']),
                 tail=(row['tail_begin'],row['frames']))
    windows.update({name:(w['begin'],w['end']) for name,w in row['windows'].items()})
    return dict(all=metric(a,b),per_channel=[metric(a[:,ch],b[:,ch]) for ch in range(2)],
        windows={name:metric(a[lo:hi],b[lo:hi]) if hi>lo else dict(words=0) for name,(lo,hi) in windows.items()})
def native():
    f=check();go('native');assert not (OUT/'renders').exists()
    lib=ctypes.CDLL(f['bindings']['native_h2']);fn=lib.render_schedule
    fs=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS')
    ins=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
    fn.argtypes=[ctypes.c_int,fs,fs,fs,ctypes.c_int,ins,fs,ctypes.c_int,ctypes.c_double];fn.restype=ctypes.c_int
    records=[]
    try:
        for number,row in enumerate(p.read(OUT/'RECORDS.json')['records']):
            x=p.load(row['input'],row);y=np.full_like(x,np.nan)
            status=fn(len(x),x,y,np.ascontiguousarray(row['initial'],np.float32),0,
                np.empty(0,np.int32),np.empty((0,4),np.float32),row['block'],float(row['rate']))
            assert status==0 and np.isfinite(y).all(),(row['key'],status)
            q=Path(row['outputs']['native-h2']);q.parent.mkdir(parents=True,exist_ok=True);assert not q.exists()
            wavfile.write(q,row['rate'],y);assert p.load(q,row).tobytes()==y.tobytes()
            item=dict(key=row['key'],file=str(q),sha256=p.sha(q),raw_audio_sha256=rawsha(y),words=int(y.size))
            if row['kind']=='low':
                minimum,count=p.chunk_minimum(y,row['active_begin'],row['tail_begin'])
                item['low_controls']=dict(complete_peak_FS=float(np.max(np.abs(y))),
                    output_complete_peak_below_point2=bool(np.max(np.abs(y))<.2),
                    active64chunk_minimum_stereo_peak_FS=minimum,active64chunks=count,
                    active64chunks_above_inherited_threshold=minimum>p.THRESHOLD,
                    dualmono_words_exact=y[:,0].tobytes()==y[:,1].tobytes())
            records.append(item)
            print('native',number+1,'/84',row['key'],flush=True)
        check()
        allguards=all(r['low_controls']['output_complete_peak_below_point2'] and
                     r['low_controls']['active64chunks_above_inherited_threshold'] and
                     r['low_controls']['dualmono_words_exact'] for r in records if 'low_controls' in r)
        p.dump(OUT/'NATIVE-PREDICTIONS-FROZEN.json',dict(source_freeze_sha256=p.sha(OUT/'FROZEN-BEFORE.json'),
            outputs=84,records=records,files=p.inventory(OUT/'renders/native-h2'),
            new_actual_H2_and_reference_absent=not any((OUT/'renders'/r).exists() for r in ROLES),
            all_native_low_control_guards_pass=allguards,no_source_model_changes=True,no_build=True))
        assert allguards,'Native low-control guard failure blocks actual output.'
    except Exception as e:failure('NATIVE',e);raise
def verify_native():
    check();n=p.read(OUT/'NATIVE-PREDICTIONS-FROZEN.json')
    assert n['source_freeze_sha256']==p.sha(OUT/'FROZEN-BEFORE.json')
    assert n['outputs']==len(n['records'])==84 and n['new_actual_H2_and_reference_absent']
    assert n['all_native_low_control_guards_pass'],'Native low-control guard failure blocks actual output.'
    assert {x['key'] for x in n['records']}=={x['key'] for x in p.read(OUT/'RECORDS.json')['records']}
    p.verify(n['files']);return n
def cases(job,role):return p.read(job['reference_plan' if role=='reference' else 'own_plan'])['cases']
def metadata(role,job,frozen):
    out=[]
    for case in cases(job,role):
        folder=OUT/'renders'/role/job['name']/case['name'];q=folder/'manifest.json';m=p.read(q)
        expected_bundle=frozen['bindings']['reference_bundle' if role=='reference' else 'h2_bundle']
        assert Path(m['plugin']).resolve()==Path(expected_bundle).resolve()
        assert m['plugin_name']==('SausageFattener' if role=='reference' else 'Fatstack')
        assert m['plugin_version']==('1.4.1.0' if role=='reference' else '0.2.9')
        assert m['sample_rate']==job['rate'] and m['buffer_size']==128 and m['warmup_cycles']==0
        assert m['host']=='JUCE 8.0.12' and m['latency_compensation'] is False and m['automation_events']==[]
        assert set(m['normalized_parameters'])==set(case['parameters'])
        assert all(p.bits(m['normalized_parameters'][k])==p.bits(v) for k,v in case['parameters'].items())
        assert [str(x['id']) for x in m['actual_parameters']]==frozen['public_parameter_ids'][role]
        for name,value in case['parameters'].items():
            hits=[x for x in m['actual_parameters'] if x['id']==name or x['name']==name]
            assert len(hits)==1 and p.bits(hits[0]['normalized'])==p.bits(value)
        if role=='h2-arm64':assert all(p.bits(x['normalized'])==0 for x in m['actual_parameters'] if x['name'] in ['Bypass','Program'])
        assert {x['file'] for x in m['files']}==set(job['probes'])
        assert {x.name for x in folder.glob('*.wav')}==set(job['probes'])
        for item in m['files']:
            assert item['frames']==job['frames'] and item['latency_samples']==0
            assert Path(item['input']).resolve()==(Path(job['input'])/item['file']).resolve()
            row=dict(job);a=p.load(folder/item['file'],row)
            assert p.bits(item['peak'])==p.bits(np.max(np.abs(a)))
        out.append(dict(job=job['name'],case=case['name'],file=str(q),sha256=p.sha(q),all_metadata_checks_pass=True))
    return out
def parity():
    rows=[]
    for row in p.read(OUT/'RECORDS.json')['records']:
        a=p.load(row['outputs']['h2-arm64'],row);b=p.load(row['outputs']['native-h2'],row)
        rows.append(dict(key=row['key'],metric=metric(a,b),native_raw_sha256=rawsha(b),actual_raw_sha256=rawsha(a)))
    return dict(rows=rows,all84_byte_exact=all(r['metric']['byte_exact'] for r in rows),words=sum(r['metric']['words'] for r in rows))
def verify_role(role):
    f=check();verify_native();r=p.read(OUT/('RENDER-'+role+'.json'))
    assert r['source_freeze_sha256']==p.sha(OUT/'FROZEN-BEFORE.json')
    assert r['native_lock_sha256']==p.sha(OUT/'NATIVE-PREDICTIONS-FROZEN.json')
    assert r['outputs']==84 and len(r['runs'])==12 and all(x['returncode']==0 for x in r['runs'])
    p.verify(r['files'])
    assert r['metadata']==[m for job in p.read(OUT/'JOBS.json')['jobs'] for m in metadata(role,job,f)]
    if role=='h2-arm64':assert r['native_parity']['all84_byte_exact'],'ActualH2/native failure blocks reference.'
    return r
def render(role):
    f=check();go(role);verify_native()
    for earlier in ROLES[:ROLES.index(role)]:verify_role(earlier)
    destination=OUT/'renders'/role;assert not destination.exists();runs=[]
    try:
        for job in p.read(OUT/'JOBS.json')['jobs']:
            command=['/usr/bin/arch','-arm64',f['bindings']['host'],'--plugin',
                f['bindings']['reference_bundle' if role=='reference' else 'h2_bundle'],
                '--input',job['input'],'--output',str(destination/job['name']),
                '--plan',job['reference_plan' if role=='reference' else 'own_plan'],
                '--sample-rate',str(job['rate']),'--block-size','128']
            log=OUT/(role+'-'+job['name']+'.log')
            with log.open('x') as stream:run=subprocess.run(command,stdout=stream,stderr=subprocess.STDOUT)
            attempt=dict(job=job['name'],command=command,returncode=run.returncode,log=str(log),log_sha256=p.sha(log))
            p.dump(OUT/(role+'-'+job['name']+'-ATTEMPT.json'),attempt);runs.append(attempt)
            assert run.returncode==0,(role,job['name'])
            print(role,job['name'],'finished',flush=True)
        meta=[m for job in p.read(OUT/'JOBS.json')['jobs'] for m in metadata(role,job,f)]
        assert len(list(destination.rglob('*.wav')))==84
        matched=parity() if role=='h2-arm64' else None
        check()
        p.dump(OUT/('RENDER-'+role+'.json'),dict(role=role,source_freeze_sha256=p.sha(OUT/'FROZEN-BEFORE.json'),
            native_lock_sha256=p.sha(OUT/'NATIVE-PREDICTIONS-FROZEN.json'),outputs=84,runs=runs,
            metadata=meta,native_parity=matched,files=p.inventory(destination),
            no_warmup_alignment_latencycompensation_or_parameter_events=True))
        if matched is not None:assert matched['all84_byte_exact'],'Actual H2/native failure blocks reference.'
        verify_role(role)
        if role=='reference':raw_scores()
    except Exception as e:failure(role.upper(),e);raise
def raw_scores():
    verify_role('h2-arm64');verify_role('reference');rows=[]
    for row in p.read(OUT/'RECORDS.json')['records']:
        actual=p.load(row['outputs']['h2-arm64'],row);reference=p.load(row['outputs']['reference'],row)
        rows.append({k:row[k] for k in ['key','kind','color','level','rate','history']}|
                    dict(metrics=scored(actual,reference,row)))
    p.dump(OUT/'RAW-RESULTS.json',dict(source_freeze_sha256=p.sha(OUT/'FROZEN-BEFORE.json'),rows=rows,records=84,
        h2_receipt_sha256=p.sha(OUT/'RENDER-h2-arm64.json'),reference_receipt_sha256=p.sha(OUT/'RENDER-reference.json'),
        complete_raw_stereo_no_normalization_alignment_trim_fittedgain=True,
        primary_passes_1e_minus6=sum(x['metrics']['all']['passes_1e_minus6'] for x in rows),
        whole_record_byte_exact=sum(x['metrics']['all']['byte_exact'] for x in rows),
        diagnostic_analysis_does_not_replace_primary=True))
    print('All84 complete raw accuracy rows retained.',flush=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['check','native','h2-arm64','reference']);args=parser.parse_args()
    if args.stage=='check':check();print('Frozen source/input/artifact pins checked; no plugin load.')
    elif args.stage=='native':native()
    else:render(args.stage)
