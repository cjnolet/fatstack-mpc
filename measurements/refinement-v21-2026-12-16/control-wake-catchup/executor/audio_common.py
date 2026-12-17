"""Thin source/provenance and raw-array helpers; numeric imports are delayed."""
from pathlib import Path
import importlib.util
import json
import struct
import sys
import types
import recurrence_only as r

OUT=Path(__file__).resolve().parent
STUDY=OUT.parent
V20=STUDY.parent.parent/'refinement-v20-2026-12-16'
STAGES=('build','inputs','predictions','known','reference','assess')
read,sha,dump,verify=r.read,r.sha,r.dump,r.verify


def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
    sys.modules[name]=m;spec.loader.exec_module(m);return m
def receipt(stage):return OUT/('AUDIO-'+stage.upper()+'.json')
def prepared():return read(OUT/'AUDIO-SOURCE-PREPARATION-v2.json')
def check():
    f=read(OUT/'AUDIO-SOURCE-FROZEN.json');verify(f['files'])
    assert f['source_preparation_sha256']==sha(OUT/'AUDIO-SOURCE-PREPARATION-v2.json')
    assert f['canonical_head']=='74a41459e2fe61e1b23364b6e621b45af96271ea'
    runtime=r.check()
    assert runtime['canonical_head']==f['canonical_head']
    assert sha(STUDY/'h3/model.cpp')=='6992c4cf69319d091e82a9c26aaf1653ecc0df0eb93c41a1ebe97da2522765b2'
    admission=module('v20_public_host_admission',V20/'short-prefix-neutral-probe/execution/run.py')
    return {'canonical_runtime':runtime,'public_host_runtime':admission.live()}
def authorize(stage):
    assert stage in STAGES
    a=read(OUT/('ROOT-GO-audio-'+stage+'.json'))
    assert a['authorized']is True and a['stage']=='audio-'+stage
    assert a['source_freeze_sha256']==sha(OUT/'AUDIO-SOURCE-FROZEN.json')
    assert a['canonical_head']=='74a41459e2fe61e1b23364b6e621b45af96271ea'
    assert a['recurrence_run_receipt_sha256']==sha(OUT/'RECURRENCE-RUN.json')
    rr=read(OUT/'RECURRENCE-RUN.json');assert rr['all_pass']is True
    assert a['CPU_observation_reviewed_for_research_only']is True
    required=STAGES[:STAGES.index(stage)]
    assert set(a['dependency_receipt_sha256'])==set(required)
    for dep in required:
        assert a['dependency_receipt_sha256'][dep]==sha(receipt(dep))
        prior=read(receipt(dep));assert prior['all_pass']is True and prior['error']is None and prior['post_error']is None
        verify(prior['files'])
    return a
def rows(panel):
    assert panel in ('known','fresh')
    return read(OUT/('KNOWN-994-v2.json'if panel=='known'else'FRESH-48.json'))['records']
def load(asset,row):
    import numpy as np
    from scipy.io import wavfile
    assert sha(asset['path'])==asset['sha256']
    if asset.get('format','wav')=='npy':x=np.load(asset['path'],allow_pickle=False)
    else:
        rate,x=wavfile.read(asset['path']);assert rate==row['rate']
    assert x.dtype==np.float32 and x.shape==(row['frames'],2)and np.isfinite(x).all(),asset['path']
    return np.ascontiguousarray(x)
def save(path,row,x):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as f:
        from scipy.io import wavfile
        wavfile.write(f,row['rate'],x)
    item={'path':str(path),'sha256':sha(path),'format':'wav'}
    assert load(item,row).tobytes()==x.tobytes();return item
def native(role):
    import ctypes
    import numpy as np
    p=prepared();item=p['H2_library']if role=='h2'else read(OUT/'BUILD-H3.json')['library']
    assert sha(item['path'])==item['sha256']
    library=ctypes.CDLL(item['path']);fn=library.render_schedule
    floats=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS')
    ints=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
    fn.argtypes=[ctypes.c_int,floats,floats,floats,ctypes.c_int,ints,floats,ctypes.c_int,ctypes.c_double];fn.restype=ctypes.c_int
    return library,fn
def render(fn,record,x,path):
    import numpy as np
    row=record['row'];path.parent.mkdir(parents=True,exist_ok=True)
    buffer=path.with_suffix('.returned.npy')
    assert not buffer.exists()and not path.exists()and not path.with_suffix('.return.json').exists()
    y=np.lib.format.open_memmap(buffer,mode='w+',dtype=np.float32,shape=x.shape);y[:]=np.nan;y.flush()
    initial=np.ascontiguousarray(row['initial'],np.float32)
    frames=np.ascontiguousarray([e['frame']for e in row['events']],np.int32)
    values=np.ascontiguousarray([e['values']for e in row['events']],np.float32).reshape(-1,4)
    originals=(x.tobytes(),initial.tobytes(),frames.tobytes(),values.tobytes());status=error=None
    try:status=fn(len(x),x,y,initial,len(frames),frames,values,row['block'],float(row['rate']))
    except BaseException as caught:error=repr(caught)
    finally:y.flush()
    finite=bool(np.isfinite(y).all());unchanged=originals==(x.tobytes(),initial.tobytes(),frames.tobytes(),values.tobytes())
    result={'status':status,'error':error,'finite':finite,'arguments_unchanged':unchanged,
            'buffer':str(buffer),'buffer_sha256':sha(buffer),'retained_before_guards':True}
    dump(path.with_suffix('.return.json'),result)
    assert status==0 and error is None and finite and unchanged,result
    return {'path':str(buffer),'sha256':sha(buffer),'format':'npy'}
def metric_modules():
    old_prepare=module('v20_prep_for_metrics',V20/'control-wake-recovery/prepare.py')
    saved=sys.modules.get('prepare');sys.modules['prepare']=old_prepare
    v=module('unchanged_v20_metrics',V20/'control-wake-recovery/shared_metrics.py')
    if saved is None:sys.modules.pop('prepare',None)
    else:sys.modules['prepare']=saved
    proxy=types.ModuleType('common');proxy.RATE=44100;proxy.CHANNELS=2
    proxy.frames=lambda p:p+286650
    proxy.word=lambda value:f"0x{struct.unpack('>I',struct.pack('>f',value))[0]:08x}"
    saved=sys.modules.get('common');sys.modules['common']=proxy
    q=module('unchanged_Q_metrics',V20/'gain-wake-probe/metrics.py')
    if saved is None:sys.modules.pop('common',None)
    else:sys.modules['common']=saved
    return v,q
def score(record,y,ref,x,modules):
    v,q=modules;row=record['row']
    if record['metric_kind']=='Q':
        arm={'native_initial_values':row['initial'],'events':[{'frame':e['frame'],'native_values':e['values']}for e in row['events']]}
        return q.primary(y,ref,x,arm,row['prefix'])
    if record['metric_kind']=='factorial':
        adapted=dict(row,suite='benchmark822');return v.score(y,ref,adapted)
    return v.score(y,ref,row)
def full(record,score):return score['full']['pooled_stereo']if record['metric_kind']=='Q'else score['all']
def fields(record,score):
    s=full(record,score)
    if record['metric_kind']=='Q':return s['max_absolute_error_fs'],s['error_rms_fs'],s['reference_rms_fs'],s['word_exact']
    return s['peak_FS'],s['rms_FS'],s['reference_rms_FS'],s['bitwise_exact']
def numeric(peak,rms,ref):return peak<=1e-6 and(rms==0 or(ref>0 and rms/ref<=1e-5))
