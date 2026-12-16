#!/usr/bin/env python3
"""Non-gating raw/even companion; never alters or corrects an audio trace."""
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;STUDY=OUT.parent/'color25-direct'
def sha(q):return hashlib.sha256(q.read_bytes()).hexdigest()
def read(q):return json.loads(q.read_text())
def dump(q,v):
 with q.open('x') as f:f.write(json.dumps(v,indent=2,allow_nan=False)+'\n')
def declare():
 assert (STUDY/'renders'/'native-h2').exists() and (STUDY/'NATIVE-FAILURE.json').exists()
 assert not (STUDY/'renders'/'h2-arm64').exists() and not (STUDY/'renders'/'reference').exists()
 pins=[Path(__file__),OUT/'raw_even-original-preparation.py.txt',OUT/'AUDITOR-FROZEN-BEFORE-OUTPUT.json',STUDY/'FROZEN-BEFORE.json',STUDY/'JOBS.json',STUDY/'NATIVE-PREDICTIONS-FROZEN.json',STUDY/'NATIVE-FAILURE.json',OUT/'AUDIT-native-h2.json']
 dump(OUT/'RAW-EVEN-DECLARED-AFTER-NATIVE.json',{'status':'POST_NATIVE_OUTPUT_NON_GATING_DIAGNOSTIC_DECLARATION',
  'chronology':'Native output and its producer failure receipt existed before raw_even.py was created. Primary auditor was frozen before output; this separate companion was not. This declaration precedes companion diagnostic execution, not native rendering.',
  'files':{str(q):sha(q) for q in pins},
  'definitions':'For unmodified left probes P,N,H+,H−,Z and public gain g: raw_sign=(P+N)/g; raw_even=(P+N)/(2g); raw_positive_full_half=(P−2H+)/g; raw_negative_full_half=(N−2H−)/g; normalized_zero=Z/g. Matched-zero diagnostics remain in primary auditor.',
  'window':'Entire 16384 sample probe window per main history/scalar/role; all original positions retained by raw WAV provenance.',
  'interpretation':'Division by public g is algebraic normalization, not a private-state observation. Raw sign/even retain 2Z/g and Z/g; full-minus-half retains −Z/g for an affine response. These are not independent nonlinearity, LTI, or isolation tests.',
  'metrics':'max/RMS; old 2e-17 flag diagnostic only, no predicate amendment; no trace correction, bias selection, kernel claim, or relaxation of failed native eligibility.'})
 print('RAW_EVEN_DECLARATION',sha(OUT/'RAW-EVEN-DECLARED-AFTER-NATIVE.json'))
def audit(role):
 frozen=read(OUT/'RAW-EVEN-DECLARED-AFTER-NATIVE.json')
 for q,h in frozen['files'].items():assert sha(Path(q))==h,q
 rows=[];pins={}
 for j in read(STUDY/'JOBS.json')['jobs']:
  if j['kind']!='main':continue
  for scalar,gain in [('quarter',.25),('eighth',.125)]:
   arrays={}
   for probe in j['probes']:
    path=STUDY/'renders'/role/j['name']/scalar/probe;rate,a=wavfile.read(path)
    assert rate==96000 and a.dtype==np.float32 and a.shape==(j['frames'],2) and np.isfinite(a).all()
    arrays[probe]=a[j['onset']:j['window_end'],0].astype(np.float64);pins[str(path)]=sha(path)
   P=arrays['positive_full.wav'];N=arrays['negative_full.wav'];H=arrays['positive_half.wav'];K=arrays['negative_half.wav'];Z=arrays['zero.wav']
   for label,d in [('raw_sign',(P+N)/gain),('raw_even',(P+N)/(2*gain)),('raw_positive_full_half',(P-2*H)/gain),('raw_negative_full_half',(N-2*K)/gain),('normalized_zero',Z/gain)]:
    e=math.fsum(float(np.einsum('i,i->',d[k:k+4096],d[k:k+4096])) for k in range(0,len(d),4096))
    rows.append({'job':j['name'],'scalar':scalar,'diagnostic':label,'samples':len(d),'max_FS':float(abs(d).max()),'RMS_FS':math.sqrt(e/len(d)),
     'max_location':int(abs(d).argmax()),'old2e_minus17_diagnostic_only':bool(abs(d).max()<=2e-17),'not_an_eligibility_gate':True})
 dump(OUT/('RAW-EVEN-'+role+'.json'),{'declaration_sha256':sha(OUT/'RAW-EVEN-DECLARED-AFTER-NATIVE.json'),'post_native_non_gating_diagnostics':True,'rows':rows,'output_WAV_hashes':pins,'no_audio_or_predicate_changes':True})
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('stage',choices=['declare','audit']);p.add_argument('--role',choices=['native-h2','h2-arm64','reference']);a=p.parse_args()
 if a.stage=='declare':assert a.role is None;declare()
 else:assert a.role is not None;audit(a.role)
