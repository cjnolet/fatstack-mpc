"""Archive rejected analytical model sources as exact reconstructable patches."""
from pathlib import Path
import difflib
import hashlib
import json
import shutil
import subprocess
import tempfile

S=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v27-2026-12-18/hundred-agents-round3')
O=Path(__file__).resolve().parent/'rejected-sources'
O.mkdir(exist_ok=True)
B=O/'base';B.mkdir(exist_ok=True)

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,v):p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n')
base=S/'001/build/r3'
for name in ['model.cpp','bridge.cpp','FastApproxMath.h','FloatGainMapping.h']:
    shutil.copyfile(base/name,B/name)
shutil.copyfile(base/'model.cpp',B/'observed.cpp')
# Third-party helper keeps its license text in the copied header.
entries=[]
for experiment,families in [
 ('ROOT-CALIBRATION',['amplitude1-clock0','amplitude2-clock1']),
 ('ROOT-SNAP-NODES',['amplitude4-clock0','amplitude4-clock1','amplitude1-clock0']),
 ('ROOT-UNITY',['amplitude1-clock0']),
 ('ROOT-SNAP-VALIDATION',['snap1-amplitude1-clock0','snap3-amplitude1-clock0','snap3-amplitude1-clock1'])]:
 for family in families:
    D=S/experiment/'audio-models'/family
    name=experiment.lower().replace('root-','')+'-'+family
    P=O/(name+'.patch')
    text=''
    pins={}
    for filename in ['model.cpp','observed.cpp','bridge.cpp']:
      original=(B/filename).read_text();new=(D/filename).read_text()
      text+=''.join(difflib.unified_diff(original.splitlines(True),new.splitlines(True),fromfile='a/'+filename,tofile='b/'+filename))
      pins[filename]=sha(D/filename)
    P.write_text(text)
    for filename in ['FastApproxMath.h','FloatGainMapping.h']:
      assert sha(D/filename)==sha(B/filename),str(D/filename)
      pins[filename]=sha(D/filename)
    # Independently apply every archived patch and compare all exact screened source words.
    with tempfile.TemporaryDirectory(prefix='fatstack-color300-patch-',dir='/tmp') as td:
      for filename in ['model.cpp','observed.cpp','bridge.cpp','FastApproxMath.h','FloatGainMapping.h']:
        shutil.copyfile(B/filename,Path(td)/filename)
      result=subprocess.run(['patch','--batch','-p1','-i',str(P)],cwd=td,capture_output=True,text=True)
      assert result.returncode==0,result.stderr+result.stdout
      for filename,expected in pins.items():
        assert sha(Path(td)/filename)==expected,filename
    entries.append({'name':name,'original_experiment':experiment,'family':family,
      'patch':P.name,'patch_sha256':sha(P),'reconstructed_source_sha256':pins,
      'exact_source_reconstruction_verified':True,'accepted':False,
      'audio_result_local_path':str(S/experiment/'AUDIO-RESULT.json'),
      'audio_result_sha256':sha(S/experiment/'AUDIO-RESULT.json'),
      'no_measured_runtime_coefficient_arrays':True})
save(O/'INDEX.json',{'purpose':'Rejected autonomous research models; excluded from product build',
 'base_source_local_path':str(base/'model.cpp'),'base_model_sha256':sha(B/'model.cpp'),
 'base_files_sha256':{p.name:sha(p) for p in B.iterdir() if p.is_file()},
 'candidate_count':len(entries),'all_reconstructions_verified':True,'candidates':entries,
 'limits':['Frozen R3 research base differs from actual current product.',
 'Bridge accepts the historical physical-Gain remap via its declared 48dB transport coordinate; do not interpret it as current normalized72dB product automation.',
 'AUDIO-SCREENS retains complete primary errors; no candidate is approved by a favorable endpoint or selected benchmark.',
 'SDK headers/framework and commercial recordings are not vendored here.']})
print(json.dumps({'candidates':len(entries),'source_reconstructions_passed':len(entries),'base_sha256':sha(B/'model.cpp')}))
