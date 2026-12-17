from pathlib import Path
import hashlib,importlib.util,json,sys
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent
STUDY=OUT.parent/'color-terminal-path-study'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):
 with p.open('x')as f:json.dump(x,f,indent=2,allow_nan=False);f.write('\n')
def read(p):return json.loads(Path(p).read_bytes())
assert not(STUDY/'renders/reference').exists()
go=read(OUT/'ROOT-GO.json');assert go['authorized']is True and go['script_sha256']==sha(__file__)
sys.path.insert(0,str(STUDY));import common
before=common.environment_check();failure=read(STUDY/'FAILURE-native.json');pins=failure['retained_files'];common.verify(pins)
assert read(STUDY/'CONTROLS-native.json')['all_pass']is False
error=None
try:
 import numpy as np
 from scipy.io import wavfile
 windows={'full':(0,1488000),'last2s_conditioning':(672000,864000),'original_suffix':(864000,1488000),'suffix_first100ms':(864000,873600),'suffix_post100ms':(873600,1488000)}
 results=[]
 for repeat in ['A','B']:
  arrays=[]
  for name in ['initial25_conditioned','descend100_to25_conditioned']:
   p=STUDY/'renders/native'/repeat/name/'probe.wav';assert sha(p)==pins[str(p)]
   rate,x=wavfile.read(p);assert rate==96000 and x.dtype==np.float32 and x.shape==(1488000,2)and np.isfinite(x).all();arrays.append(x)
  a,b=arrays
  for name,(lo,hi)in windows.items():
   for channel in [None,0,1]:
    aa=a[lo:hi]if channel is None else a[lo:hi,channel];bb=b[lo:hi]if channel is None else b[lo:hi,channel]
    d=bb.astype(np.float64)-aa.astype(np.float64);absd=np.abs(d);unequal=np.flatnonzero((aa.view(np.uint32)!=bb.view(np.uint32)).ravel());numeric=np.flatnonzero((d!=0).ravel());width=2 if channel is None else 1
    where=lambda ix:None if not len(ix)else {'first_frame':lo+int(ix[0])//width,'last_frame':lo+int(ix[-1])//width}
    results.append({'repeat':repeat,'window':name,'channel':channel,'begin':lo,'end':hi,'words':int(aa.size),'unequal_words':int(len(unequal)),'numeric_nonzero_words':int(len(numeric)),'peak_FS':float(absd.max()),'rms_FS':float(np.sqrt(np.mean(d*d))),'first_last_word_difference':where(unequal),'first_last_numeric_difference':where(numeric)})
 dump(OUT/'DIAGNOSTICS.json',{'rows':results,'no_reference_or_native_render':True,'failed_original_word_invariance_not_relaxed_or_reclassified':True,'no_private_state_inference_from_public_residual':True})
except BaseException as e:error=repr(e);raise
finally:
 common.verify(pins);after=common.environment_check();assert after==before
 dump(OUT/'RUNTIME.json',{'before':before,'after':after,'error':error,'source_freeze_sha256':sha(STUDY/'FROZEN-BEFORE.json'),'all_pass':error is None})
for r in results:
 if r['repeat']=='A'and r['channel']is None:print(r)
