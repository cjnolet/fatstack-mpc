#!/usr/bin/env python3
"""Independent read-only recomputation of known data. No producer imports."""
import csv,hashlib,json,math,sys
from pathlib import Path
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent
P=O.parent/'color-raw-six-spectrum-diagnostic'
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def put(n,v):
    with (O/n).open('x')as f:json.dump(v,f,indent=2,allow_nan=False);f.write('\n')
lock=read(O/'SOURCE-BEFORE.json')
for path,h in lock['files'].items():assert sha(path)==h,path
put('RUN-START.json',dict(source_before_sha256=sha(O/'SOURCE-BEFORE.json'),no_PCM_opened_before_source_pin=True))
import numpy as np
import scipy
from scipy.io import wavfile
items=read(P/'RECORDS.json')['records'];assert len(items)==84
old={r['key']:r for r in read(P/'RECEIPT-baseline.json')['rows']}
new={r['key']:r for r in read(P/'RAW-RESULTS.json')['rows']}
pins=read(P/'DATA-PINS.json')['files'];seen={};fail=[];scores=[];H={};Xhash={}
bins=np.array(read(P/'FREQUENCIES.json')['bins'],int);assert len(bins)==96
hz=bins/2
def check(ok,context):
    if not ok:fail.append(context)
def load(path,row,expected):
    actual=sha(path);assert actual==expected,path
    rate,a=wavfile.read(path)
    assert rate==row['rate'] and a.dtype==np.float32 and a.shape==(row['frames'],2)and np.isfinite(a).all(),path
    seen[path]=dict(file_sha256=actual,raw_audio_sha256=hashlib.sha256(a.tobytes()).hexdigest())
    return a
def measure(a,b):
    if not a.size:return dict(words=0)
    d=a.astype(np.float64)-b.astype(np.float64);absd=np.abs(d)
    rms=float(np.sqrt(np.mean(d*d)));rr=float(np.sqrt(np.mean(b.astype(np.float64)**2)))
    aa,bb=a.view(np.uint32),b.view(np.uint32)
    ordered=lambda v:np.where(v&0x80000000,~v,v^0x80000000).astype(np.int64)
    peak=float(absd.max())
    return dict(peak_FS=peak,rms_FS=rms,reference_rms_FS=rr,relative_rms_db=20*math.log10(rms/rr)if rms and rr else None,
        equal_words=int((aa==bb).sum()),words=int(a.size),bitwise_exact=a.tobytes()==b.tobytes(),peak_pass=peak<=1e-6,
        count_above_1e_minus6=int((absd>1e-6).sum()),maximum_ordered_Float_distance=int(np.abs(ordered(aa)-ordered(bb)).max()),
        peak_at_frame_channel=[int(v)for v in np.unravel_index(np.argmax(absd),absd.shape)])
def score(a,b,r):
    ws=dict(prefix=(0,r['prefix']),active=(r['active_begin'],r['tail_begin']),tail=(r['tail_begin'],r['frames']))
    ws.update({k:(v['begin'],v['end'])for k,v in r['windows'].items()})
    return dict(all=measure(a,b),per_channel=[measure(a[:,c],b[:,c])for c in (0,1)],
        windows={k:measure(a[i:j],b[i:j])for k,(i,j)in ws.items()})
for i,item in enumerate(items):
    r=item['record'];key=r['key'];ref=load(r['reference'],r,pins[r['reference']])
    cache=load(item['accepted_H2_cache']['path'],r,item['accepted_H2_cache']['sha256'])
    check(seen[item['accepted_H2_cache']['path']]['raw_audio_sha256']==item['accepted_H2_cache']['raw_audio_sha256'],[key,'cache_raw'])
    outputs={'reference':ref};row=dict(key=key,rate=r['rate'],history=r['history'],color=r['color'],level=r['level'],kind=r['kind'])
    for role,reported in [('baseline',old[key]),('candidate',new[key])]:
        a=load(item['outputs'][role],r,reported['sha256']);outputs[role]=a;got=score(a,ref,r)
        check(got==reported['after'],[key,role,'all_perchannel_windows_metrics'])
        check(seen[item['outputs'][role]]['raw_audio_sha256']==reported['raw_audio_sha256'],[key,role,'raw_hash'])
        if role=='baseline':
            check(a.tobytes()==cache.tobytes(),[key,'full_H2_cache_words'])
            check(got==item['accepted_H2_score']==reported['before'],[key,'accepted_H2_all_metrics'])
        row[role]=got
    scores.append(row)
    if r['kind']=='low':
        x=load(r['input'],r,pins[r['input']]);n=r['period_frames']
        for period,start in enumerate(r['windows']['settled']['period_starts']):
            xp=x[start:start+n];fx=np.fft.rfft(xp.astype(np.float64),axis=0)[bins]
            for role,a in outputs.items():
                fy=np.fft.rfft(a[start:start+n].astype(np.float64),axis=0)[bins]
                for ch in (0,1):
                    k=(role,r['rate'],r['history'],r['color'],r['level'],period,ch)
                    H[k]=fy[:,ch]/fx[:,ch];Xhash[k]=hashlib.sha256(xp[:,ch].tobytes()).hexdigest()
    if (i+1)%12==0:print('independent records',i+1,flush=True)
def reduce(rows):
    a=[r['baseline']['all']for r in rows];b=[r['candidate']['all']for r in rows]
    return dict(records=len(rows),peak_regressions=sum(y['peak_FS']>x['peak_FS']for x,y in zip(a,b)),
        RMS_regressions=sum(y['rms_FS']>x['rms_FS']for x,y in zip(a,b)),
        baseline_mean_record_RMS=float(np.mean([x['rms_FS']for x in a])),candidate_mean_record_RMS=float(np.mean([x['rms_FS']for x in b])),
        baseline_worst_peak=max(x['peak_FS']for x in a),candidate_worst_peak=max(x['peak_FS']for x in b))
cohorts={f:{str(v):reduce([r for r in scores if r[f]==v])for v in sorted({r[f]for r in scores},key=str)}for f in ['rate','history','color','level','kind']}
T={}
for k,h in H.items():
    z=(*k[:3],0.,*k[4:]);check(Xhash[k]==Xhash[z],[list(k),'C0_input_hash']);T[k]=h/H[z]
def key_from(r):return(r['role'],int(r['rate']),r['history'],float(r['color']),r['level'],int(r['period']),int(r['channel']))
freqidx={float(f):i for i,f in enumerate(hz)};tables={}
for name,source,error in [('absolute-response.csv',H,False),('transfer.csv',T,False),('absolute-error.csv',H,True),('color-c0-error.csv',T,True)]:
    count=0;maxima=dict(complex=0.,magnitude=0.,phase=0.);extrema={};witness={};unique=set()
    with(P/'analysis'/name).open(newline='')as f:
        for r in csv.DictReader(f):
            k=key_from(r);j=freqidx[float(r['frequency_hz'])];u=(*k,j);assert u not in unique;unique.add(u)
            value=source[k][j]
            if error:value=np.divide(value,source[('reference',*k[1:])][j])
            valid=bool(np.isfinite(value)and abs(value)>0);check(valid==(r['defined']=='True'),[name,list(u),'defined'])
            assert valid
            mag=20*math.log10(abs(value));phase=float(np.degrees(np.angle(value)))
            prefix='ratio_'if error else'';mfield='magnitude_error_db'if error else'magnitude_db';pfield='circular_phase_error_degrees'if error else'phase_degrees'
            deltas=dict(complex=abs(value-complex(float(r[prefix+'real']),float(r[prefix+'imag']))),magnitude=abs(mag-float(r[mfield])),phase=abs(phase-float(r[pfield])))
            for field,d in deltas.items():maxima[field]=max(maxima[field],float(d))
            if error:
                for field,v in [('magnitude',abs(mag)),('phase',abs(phase))]:
                    e=k[0]+':'+field
                    if v>extrema.get(e,-1):extrema[e]=v;witness[e]=dict(key=list(k),frequency_hz=float(hz[j]),value=mag if field=='magnitude'else phase)
            count+=1
    expected=55296 if error else 82944
    check(count==expected,[name,'row_count',count]);check(maxima['complex']<=1e-12 and maxima['magnitude']<=2e-12 and maxima['phase']<=2e-12,[name,'numeric_deviation',maxima])
    tables[name]=dict(rows=count,maximum_recompute_deviation=maxima,extrema=extrema,witnesses=witness)
stationarity={role:0 for role in ['baseline','candidate','reference']};level=dict(stationarity)
for k,h in H.items():
    if k[5]==1:
        v=h/H[(*k[:5],0,k[6])];stationarity[k[0]]+=int(((np.abs(20*np.log10(np.abs(v)))>.01)|(np.abs(np.degrees(np.angle(v)))>.1)).sum())
    if k[4]=='full':
        v=h/H[(*k[:4],'half',*k[5:])];level[k[0]]+=int(((np.abs(20*np.log10(np.abs(v)))>.05)|(np.abs(np.degrees(np.angle(v)))>.5)).sum())
for path,h in lock['files'].items():assert sha(path)==h,path
put('AUDIT-RESULTS.json',dict(all_pass=not fail,failures=fail,scope='all84 full Float32 PCM hashes/cache/metrics; all72 LOW96bins all2periods/channels/3roles; HIGH spectral diagnostics not independently recalculated',
    source_before_sha256=sha(O/'SOURCE-BEFORE.json'),python=sys.version,numpy=np.__version__,scipy=scipy.__version__,
    all84=reduce(scores),cohorts=cohorts,rows=scores,PCM_files=seen,spectral_tables=tables,stationarity_failures=stationarity,common_level_failures=level,
    no_producer_import_build_capture_new_model_or_acceptance=True,original_candidate_remains_REJECTED=True))
assert not fail,fail[:3]
print(json.dumps(dict(all_pass=True,all84=reduce(scores),stationarity=stationarity,common_level=level)),flush=True)
