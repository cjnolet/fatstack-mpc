from pathlib import Path
import json,hashlib
O=Path(__file__).resolve().parent
s=(O/'cpu.py').read_text()
a="  deadline=32/rate*1e9;summary.append({'rate':rate,'prefix':prefix,'maximum_ns':{k:max(v) for k,v in dur.items()},'deadline_ns':deadline,'candidate_deadline_pass':max(dur['H1'])<=deadline})"
b="  summary.append({'rate':rate,'prefix':prefix,'dur':dur})"
assert s.count(a)==1;s=s.replace(a,b)
a="np.save(C/'audio.npy',np.stack(audio));runner.dump"
b="""actual=np.stack(audio);expected=np.load(O.parent/'cpu/audio.npy');assert actual.tobytes()==expected.tobytes(),'Exact scalar callback parity required before any deadline metrics'
runner.dump(C/'CALLBACK-PARITY-BEFORE-METRICS.json',{'arrays':len(audio),'all_wordexact':True,'scalar_audio_file_sha256':runner.sha(O.parent/'cpu/audio.npy'),'actual_raw_sha256':hashlib.sha256(actual.tobytes()).hexdigest()})
summary=[{'rate':r['rate'],'prefix':r['prefix'],'maximum_ns':{k:max(v) for k,v in r['dur'].items()},'deadline_ns':32/r['rate']*1e9,'candidate_deadline_pass':max(r['dur']['H1'])<=32/r['rate']*1e9} for r in summary]
np.save(C/'audio.npy',actual);runner.dump"""
assert s.count(a)==1;s=s.replace(a,b);(O/'cpu_checked.py').write_text(s)
pin={'before_any_final_successor_CPU_execution':True,'source_unchanged':hashlib.sha256((O/'candidate.cpp').read_bytes()).hexdigest(),'change':'Enforce all350exact callback arrays vs scalar before calculating any deadline metrics. Retain original prospective cpu.py, no audio DSP source change.','files':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [Path(__file__),O/'cpu_checked.py',O.parent/'cpu/audio.npy',O/'runner-helper-snapshot.py']}}
(O/'CPU-CHECKED-FROZEN.json').write_text(json.dumps(pin,indent=2)+'\n')
