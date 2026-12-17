from pathlib import Path
import sys,json,subprocess,hashlib,numpy as np,ctypes
from scipy.io import wavfile
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parent; O=R/'optimized';O.mkdir(exist_ok=True);sys.path.insert(0,str(R.parent/'shared'));import runner
H=R.parents[1]/'FATSTACK-cpu-optimization-20261216-side'
s=(R/'candidate.cpp').read_text();assert runner.sha(R/'candidate.cpp')=='709dc0e8aef099b9bc5bd0df795e02548b32c4acbebcbb6b17f9b1b11b74e746'
helpers='\n'.join('\n'.join(l for l in (H/n).read_text().splitlines() if not l.startswith('#include') and l!='#pragma once') for n in ['DistanceReplay.h','IntegerReplay.h'])
a=s.index('float replayShortWake(');b=s.index('\n}\n',a)+3
s=s[:a]+helpers+'\nfloat replayShortWake(float seed,float target,float decay,uint64_t steps) { return integerReplay::steps(seed,target,decay,steps); }\n'+s[b:]
(O/'candidate.cpp').write_text(s)
# Existing construction checker, no benchmark until full audio parity.
for n in ['DistanceReplay.h','IntegerReplay.h']:(O/n).write_bytes((H/n).read_bytes())
check=(H/'check_integer.cpp').read_text();check=check[:check.index('    volatile float sink=0;')]+'    return 0;\n}\n';(O/'construction.cpp').write_text(check)
cmd=json.loads((R/'trial/BUILD.json').read_text())['H1']['command'];cmd=[q for q in cmd if q!='-dynamiclib'];cmd=[str(O/'construction.cpp') if q.endswith('bridge.cpp') else str(O/'construction') if q.endswith('render.dylib') else q for q in cmd]
runner.dump(O/'CONSTRUCTION-FROZEN.json',{'source':runner.sha(O/'candidate.cpp'),'checker':runner.sha(O/'construction.cpp'),'headers':{n:runner.sha(O/n) for n in ['DistanceReplay.h','IntegerReplay.h']},'command':cmd,'scope':'20000 exact scalar comparisons, no tolerance, signedzero/random targets/all supported raw+wrapper-like rates. Existing checker timing section removed until full audio parity.'})
p=subprocess.run(cmd,text=True,capture_output=True);(O/'construction-compile.log').write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr
p=subprocess.run([str(O/'construction'),'20000'],text=True,capture_output=True);(O/'construction.log').write_text(p.stdout+p.stderr);assert p.returncode==0,p.stdout
runner.trial(O/'trial',s,{'hypothesis':'ONE optimized successor: unchanged exact short-wake behavioral source with existing IntegerReplay/DistanceReplay general exact recurrence skipping, no scalar trajectory cap/exponential approximation/table.','source_sha256':runner.sha(O/'candidate.cpp'),'scalar_source_sha256':runner.sha(R/'candidate.cpp'),'gate':'All complete165existing+18fresh native arrays must equal scalar words before any optimized CPU timing; construction bitwise gate, no tolerance fallback.'},json.loads((R/'trial/RECORDS.json').read_text()))
parity=[]
for i,r in enumerate(json.loads((R/'trial/RECORDS.json').read_text())):
 a=np.load(R/'trial/audio/H1'/f'{i:03d}.npy');b=np.load(O/'trial/audio/H1'/f'{i:03d}.npy');parity.append({'cohort':'existing165','index':i,'id':r['id'],'word_exact':a.tobytes()==b.tobytes()})
lib=ctypes.CDLL(str(O/'trial/build/H1/render.dylib'));arr=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');inte=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS');lib.render_schedule.argtypes=[ctypes.c_int,arr,arr,arr,ctypes.c_int,inte,arr,ctypes.c_int,ctypes.c_double];lib.render_schedule.restype=ctypes.c_int
for r in json.loads((R/'fresh/RECORDS.json').read_text()):
 rate,x=wavfile.read(r['input']);y=np.empty_like(x);ev=r['events'];fr=np.array([e['frame'] for e in ev],np.int32);va=np.array([e['values'] for e in ev],np.float32).ravel();assert lib.render_schedule(len(x),x,y,np.array(r['initial'],np.float32),len(ev),fr,va,r['block'],float(rate))==0
 out=O/'fresh-audio';out.mkdir(exist_ok=True);np.save(out/f'{r["index"]:02d}.npy',y);a=wavfile.read(R/'fresh/audio/H1'/f'{r["index"]:02d}.wav')[1];parity.append({'cohort':'fresh18','index':r['index'],'id':r['id'],'word_exact':a.tobytes()==y.tobytes(),'raw_sha256':hashlib.sha256(y.tobytes()).hexdigest()})
runner.dump(O/'PARITY-BEFORE-TIMING.json',{'source_sha256':runner.sha(O/'candidate.cpp'),'all_exact':all(r['word_exact'] for r in parity),'records':len(parity),'rows':parity});assert all(r['word_exact'] for r in parity)
print('All183complete scalar/successor arrays wordexact; source',runner.sha(O/'candidate.cpp'))
