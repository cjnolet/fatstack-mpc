#!/usr/bin/env python3
"""Explicit-root-GO capture only; no source/gain candidate or reference render."""
import argparse,ctypes,hashlib,json,sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
sys.dont_write_bytecode=True
import prepare as p
OUT=p.OUT
def read(q):return p.read(q)
def sha(q):return p.sha(q)
def dump(q,v):return p.dump(q,v)
def verify(files):
 for path,h in files.items():assert sha(path)==h,path
def check(stage):
 source=read(OUT/'SOURCE-FROZEN-BEFORE-BUILD.json');verify(source['files'])
 built=read(OUT/'COMPILED-BEFORE-OUTPUT.json');verify(built['files'])
 assert built['source_freeze_sha256']==sha(OUT/'SOURCE-FROZEN-BEFORE-BUILD.json')
 go=read(OUT/'ROOT-GO.json')
 assert go['source_freeze_sha256']==sha(OUT/'SOURCE-FROZEN-BEFORE-BUILD.json')
 assert go['compiled_lock_sha256']==sha(OUT/'COMPILED-BEFORE-OUTPUT.json') and stage in go['stages']
def load(path,j):
 rate,a=wavfile.read(path)
 assert rate==j['rate'] and a.dtype==np.float32 and a.shape==(j['frames'],2) and np.isfinite(a).all()
 return np.ascontiguousarray(a)
def arguments(j):
 initial=np.ascontiguousarray(j['initial_normalized_Output_Fatness_Color_Gain'],np.float32)
 frames=np.ascontiguousarray([e['frame'] for e in j['events']],np.int32)
 values=np.ascontiguousarray([e['normalized'] for e in j['events']],np.float32).reshape((-1,4))
 return initial,frames,values
def path(role,j):return OUT/'renders'/role/(j['key']+'.wav')
def api(trace):
 metadata=read(OUT/'TOOLCHAIN-AND-ABI.json')
 lib=ctypes.CDLL(str(OUT/'trace.dylib') if trace else metadata['baseline_library'])
 fun=getattr(lib,'render_schedule_trace' if trace else 'render_schedule')
 f=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');i=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
 d=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
 fun.argtypes=[ctypes.c_int,f,f,f,ctypes.c_int,i,f,ctypes.c_int,ctypes.c_double]
 if trace:fun.argtypes+=[ctypes.c_int,i,d,d,f,f,f,d,d,i,i,i]
 fun.restype=ctypes.c_int
 return lib,fun
def baseline():
 check('baseline');assert not (OUT/'renders/baseline').exists()
 lib,fun=api(False);receipt=[]
 for j in read(OUT/'JOBS.json')['jobs']:
  x=load(j['input'],j);y=np.full_like(x,np.nan);initial,frames,values=arguments(j)
  rc=fun(len(x),x,y,initial,len(frames),frames,values,j['block'],float(j['rate']))
  assert rc==0 and np.isfinite(y).all()
  target=path('baseline',j);target.parent.mkdir(parents=True,exist_ok=True);assert not target.exists();wavfile.write(target,j['rate'],y)
  receipt.append({'key':j['key'],'file':str(target),'sha256':sha(target),
   'raw_sha256':hashlib.sha256(y.tobytes()).hexdigest(),'channel_words':int(y.size)})
  print('baseline',j['key'],flush=True)
 check('baseline')
 dump(OUT/'BASELINE-FROZEN.json',{'source_freeze_sha256':sha(OUT/'SOURCE-FROZEN-BEFORE-BUILD.json'),
  'records':receipt,'files':{r['file']:r['sha256'] for r in receipt},'all9_finite_current209':True,
  'trace_not_rendered_or_interpreted_yet':True})
def trace():
 check('trace');base=read(OUT/'BASELINE-FROZEN.json');verify(base['files'])
 assert base['all9_finite_current209'] and len(base['records'])==9
 assert not (OUT/'traces').exists()
 lib,fun=api(True);receipt=[]
 for j in read(OUT/'JOBS.json')['jobs']:
  x=load(j['input'],j);y=np.full_like(x,np.nan);initial,frames,values=arguments(j)
  capacity=len(x);count=np.zeros(1,np.int32)
  arrays={name:np.full(capacity,np.nan if kind!='int' else -1,
   np.float64 if kind=='double' else np.float32 if kind=='float' else np.int32) for name,kind in p.FIELDS.items()}
  rc=fun(len(x),x,y,initial,len(frames),frames,values,j['block'],float(j['rate']),capacity,count,
   *[arrays[k] for k in p.FIELDS])
  assert rc==0 and count[0]==capacity and np.isfinite(y).all()
  target=path('instrument',j);target.parent.mkdir(parents=True,exist_ok=True);assert not target.exists();wavfile.write(target,j['rate'],y)
  tracefile=OUT/'traces'/(j['key']+'.npz');tracefile.parent.mkdir(parents=True,exist_ok=True);np.savez(tracefile,**arrays)
  old=load(path('baseline',j),j);equal=y.tobytes()==old.tobytes()
  row={'key':j['key'],'audio_file':str(target),'audio_sha256':sha(target),'trace_file':str(tracefile),
   'trace_sha256':sha(tracefile),'channel_words':int(y.size),'complete_audio_byte_equal':equal}
  receipt.append(row)
  if not equal:
   dump(OUT/'TRACE-PARITY-FAILURE.json',{'records':receipt,'failed_key':j['key'],
    'no_state_interpretation_or_reference_inverse':True})
   raise AssertionError(('Traceaudiochanged',j['key']))
  print('trace audio exact',j['key'],flush=True)
 check('trace');verify(base['files'])
 dump(OUT/'TRACE-RECEIPT.json',{'source_freeze_sha256':sha(OUT/'SOURCE-FROZEN-BEFORE-BUILD.json'),
  'compiled_lock_sha256':sha(OUT/'COMPILED-BEFORE-OUTPUT.json'),'baseline_lock_sha256':sha(OUT/'BASELINE-FROZEN.json'),
  'records':receipt,'files':{r[k]:r[k.replace('file','sha256')] for r in receipt for k in ['audio_file','trace_file']},
  'all9_complete_audio_byte_exact':True,'total_channel_words':sum(r['channel_words'] for r in receipt),
  'trace_interpretation_not_performed':True})
if __name__=='__main__':
 q=argparse.ArgumentParser();q.add_argument('stage',choices=['baseline','trace']);a=q.parse_args()
 {'baseline':baseline,'trace':trace}[a.stage]()
