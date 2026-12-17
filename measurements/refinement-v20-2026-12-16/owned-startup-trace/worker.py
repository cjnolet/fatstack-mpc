#!/usr/bin/env python3
"""One fresh owned-native process per fixed mode/arm/repeat. No reference API."""
import argparse,os,sys
sys.dont_write_bytecode=True
import common as c

def main(mode,repeat,name):
 f,a=c.go('render');lock=c.model_lock();plan=c.validate_plan()
 assert mode in c.MODES and repeat in c.REPEATS
 case=next(r for r in plan['cases']if r['name']==name)
 root=c.OUT/'renders'/mode/repeat/name;root.mkdir(parents=True,exist_ok=False)
 c.dump(root/'STARTED.json',dict(pid=os.getpid(),mode=mode,repeat=repeat,arm=name,
  source_freeze_sha256=c.sha(c.OUT/'SOURCE-FROZEN.json'),compiled_receipt_sha256=c.sha(c.OUT/'COMPILE-instrumented.json'),
  ROOT_GO_sha256=c.sha(c.OUT/'ROOT-GO-render.json'),one_fresh_process=True))
 # Every dependency and explicit authorization precedes numeric imports/DSP loading.
 import ctypes
 import numpy as np
 from scipy.io import wavfile
 refs=c.read(c.OUT/'REFERENCES.json');inp=refs['input_file'];cache=case['cache_by_repeat'][repeat]
 assert c.sha(inp['path'])==inp['sha256']and c.sha(cache['path'])==cache['sha256']
 rate,x=wavfile.read(inp['path']);cr,expected=wavfile.read(cache['path'])
 assert rate==cr==c.RATE and x.dtype==expected.dtype==np.float32
 assert x.shape==expected.shape==(c.FRAMES,2)and np.isfinite(x).all()and np.isfinite(expected).all()
 x=np.ascontiguousarray(x);input_raw=c.hashlib.sha256(x.tobytes()).hexdigest()
 initial=np.ascontiguousarray(case['initial'],np.float32)
 event_frames=np.ascontiguousarray(case['event_frames'],np.int32)
 event_values=np.ascontiguousarray(case['event_values'],np.float32).reshape(-1,4)
 # File-backed, preallocated buffers preserve returned or partial writes on failure.
 audio=np.lib.format.open_memmap(root/'audio.npy',mode='w+',dtype=np.float32,shape=x.shape);audio[:]=np.nan;audio.flush()
 trace=np.lib.format.open_memmap(root/'trace-with-guards.npy',mode='w+',dtype=np.float64,shape=(c.ROWS+2,c.COLUMNS))
 trace.view(np.uint64)[:]=np.uint64(c.SENTINEL);trace.flush();interior=trace[1:-1]
 assert interior.flags.c_contiguous and not np.shares_memory(x,audio)and not np.shares_memory(x,trace)and not np.shares_memory(audio,trace)
 status=None;error=None
 try:
  library=ctypes.CDLL(lock['library_file'])
  floats=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS')
  integers=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
  arguments=[ctypes.c_int,floats,floats,floats,ctypes.c_int,integers,floats,ctypes.c_int,ctypes.c_double]
  function=library.render_schedule_trace if mode=='on'else library.render_schedule
  if mode=='on':arguments +=[np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS'),ctypes.c_int,ctypes.c_int]
  function.argtypes=arguments;function.restype=ctypes.c_int
  values=[len(x),x,audio,initial,len(event_frames),event_frames,event_values,128,float(c.RATE)]
  if mode=='on':values +=[interior,c.ROWS,c.COLUMNS]
  status=function(*values)
 except BaseException as exception:
  error=repr(exception)
 finally:
  audio.flush();trace.flush()
 # Always retain exact Float32 and guarded Float64 NPY arrays before status/finite checks.
 finite_audio=bool(np.isfinite(audio).all())
 guards=bool(np.all(trace[[0,-1]].view(np.uint64)==np.uint64(c.SENTINEL)))
 finite_trace=bool(np.isfinite(interior).all())
 off_untouched=bool(np.all(trace.view(np.uint64)==np.uint64(c.SENTINEL)))
 native_good=bool(error is None and status==0 and finite_audio)
 parity=bool(native_good and np.array_equal(audio.view(np.uint32),expected.view(np.uint32)))
 input_unchanged=bool(c.hashlib.sha256(x.tobytes()).hexdigest()==input_raw)
 columns=c.read(c.OUT/'TRACE-COLUMNS.json')['columns_fixed_order'];index={r['name']:r['index']for r in columns}
 timing_good=flag_good=phase_good=raw_good=final_good=True
 if mode=='on'and finite_trace:
  # Integer call/chunk schedule is a metadata control, never a filter prediction.
  timing=np.asarray(c.expected_timing(case),dtype=np.float64)
  timing_good=bool(np.array_equal(interior[:,:6].view(np.uint64),timing.view(np.uint64)))
  flags=interior[:,[r['index']for r in columns if r['group']=='activity']]
  flag_good=bool(np.all((flags==0)|(flags==1)))
  phases=interior[:,[r['index']for r in columns if r['group']=='phase']]
  phase_good=bool(np.all((phases>=0)&(phases<=32)&(phases==np.floor(phases))))
  raw_good=bool(np.array_equal(interior[:,index['raw_l']:index['raw_r']+1].view(np.uint64),x[c.BEGIN:c.END].astype(np.float64).view(np.uint64)))
  final_good=bool(np.array_equal(interior[:,index['final_output_l']:index['final_output_r']+1].view(np.uint64),audio[c.BEGIN:c.END].astype(np.float64).view(np.uint64)))
 trace_good=bool(guards and(finite_trace and timing_good and flag_good and phase_good and raw_good and final_good if mode=='on'else off_untouched))
 if finite_audio:
  wavfile.write(root/'audio.wav',rate,np.asarray(audio));wr,roundtrip=wavfile.read(root/'audio.wav')
  assert wr==rate and np.array_equal(roundtrip.view(np.uint32),audio.view(np.uint32))
 result=dict(mode=mode,repeat=repeat,arm=name,pid=os.getpid(),native_status=status,native_exception=error,
  source_freeze_sha256=c.sha(c.OUT/'SOURCE-FROZEN.json'),compiled_receipt_sha256=c.sha(c.OUT/'COMPILE-instrumented.json'),
  audio_dtype=audio.dtype.str,audio_shape=list(audio.shape),audio_raw_sha256=c.hashlib.sha256(audio.tobytes()).hexdigest(),
  audio_nonfinite_words=int(np.count_nonzero(~np.isfinite(audio))),trace_dtype=trace.dtype.str,trace_guarded_shape=list(trace.shape),
  trace_raw_sha256=c.hashlib.sha256(trace.tobytes()).hexdigest(),trace_interior_nonfinite_values=int(np.count_nonzero(~np.isfinite(interior))),
  cache_file=cache['path'],cache_sha256=cache['sha256'],cache_full_words=int(expected.size),
  fullrecord_words_exact_accepted_cache=parity,input_words_unchanged=input_unchanged,
  trace_guard_rows_word_exact=guards,trace_ON_all_required_cells_finite=finite_trace if mode=='on'else None,
  trace_OFF_all_sentinels_unchanged=off_untouched if mode=='off'else None,
  timestamp_schedule_exact=timing_good if mode=='on'else None,activity_fields_binary=flag_good if mode=='on'else None,HP_phase_integer_bounds=phase_good if mode=='on'else None,
  raw_tap_copies_input_exact=raw_good if mode=='on'else None,final_tap_copies_written_output_exact=final_good if mode=='on'else None,
  trace_control_checks_pass=trace_good,all_pass=bool(native_good and parity and input_unchanged and trace_good),
  exact_returned_buffers_retained_before_failure=True,no_interpretation_before_all16_ON_parity=True,
  no_reference_DSO_or_host_access=True,no_fit_shift_gain_correction=True)
 c.source_check();c.model_lock()
 result['files']={str(p):c.sha(p)for p in sorted(root.iterdir())if p.is_file()}
 c.dump(root/'WORKER-RECEIPT.json',result)
 print(name,mode,repeat,'PASS'if result['all_pass']else'FAIL',flush=True)
 if not native_good:raise RuntimeError('Native failure retained in exact file-backed buffers; no retry.')

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--mode',choices=c.MODES,required=True);p.add_argument('--repeat',choices=c.REPEATS,required=True);p.add_argument('--arm',required=True);a=p.parse_args();main(a.mode,a.repeat,a.arm)
