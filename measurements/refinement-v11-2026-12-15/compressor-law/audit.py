#!/usr/bin/env python3
"""Independent Python float reconstruction; never loads the scalar library."""
import hashlib,json,math,struct
from pathlib import Path
import numpy as np
OUT=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def dump(p,v):
 with p.open('x') as s:s.write(json.dumps(v,indent=2,allow_nan=False)+'\n')
def f(x):return struct.unpack('<f',struct.pack('<f',x))[0]
def u(x):return struct.unpack('<I',struct.pack('<f',x))[0]
def n(x):return struct.unpack('<f',struct.pack('<I',x))[0]
def log(x):
 bits=u(x);m=n((bits&0x007fffff)|0x3f000000)
 y=f(f(bits)*f(1.1920928955078125e-7))
 shifted=f(y-f(124.22551499))
 curved=f(math.fma(m,f(-1.498030302),shifted))
 rational=f(f(-1.72587999)/f(m+f(.3520887068)))
 return f(curved+rational)
def exp(p):
 offset=1. if p<0 else 0.;clipped=max(-126.,p)
 z=f(f(clipped-f(int(clipped)))+offset)
 base=f(clipped+f(121.2740575))
 curved=f(math.fma(z,f(-1.49012907),base))
 rational=f(f(27.7280233)/f(f(4.84252568)-z))
 value=f(curved+rational)
 return int(f(value*8388608.))
def predict(E,T):
 P=1.011566162109375*.9885520935058594;N=P*P
 ratio=E/(T*N)
 if ratio<=1:return [u(1.)]*4
 lE=log(f(E));lT=log(T);lN=log(f(N))
 return [exp(f(f(-.9)*log(f(ratio)))),
  exp(f(f(.9)*f(log(f(T*N))-lE))),
  exp(f(f(.9)*f(lT-log(f(E/N))))),
  exp(f(f(.9)*f(f(lT+lN)-lE)))]

def main():
 before={'auditor_sha256':sha(__file__),'files':{str(OUT/p):sha(OUT/p) for p in
  ['FROZEN-BEFORE-BUILD.json','COMPILED-BEFORE-OUTPUT.json','INPUT.json','RESULTS.json','FINAL-AUDIT.json']},
  'method':'Independent Python binary32/FMA reconstruction of all4fixedgraphs, no shared library load; reconstruct all set metrics and groups from original operands/unions.'}
 dump(OUT/'INDEPENDENT-AUDIT-BEFORE.json',before)
 source=read(OUT/'FROZEN-BEFORE-BUILD.json');compiled=read(OUT/'COMPILED-BEFORE-OUTPUT.json')
 for lock in [source,compiled]:
  for path,digest in lock['files'].items():assert sha(path)==digest,path
 inputs=read(OUT/'INPUT.json')['rows'];result=read(OUT/'RESULTS.json');rows=result['rows']
 assert len(inputs)==len(rows)==7662
 count=0
 for original,row in zip(inputs,rows):
  for key,value in original.items():assert row[key]==value
  words=predict(float.fromhex(original['E_hex']),n(original['T_word']))
  assert words[0]==original['expected_H0_word']
  assert row['active']==(n(original['expected_H0_word'])<1.)
  union=original['reference_R_word_union']
  for h,word in zip(['H0','H1','H2','H3'],words):
   v=row['variants'][h];assert word==v['word'];count+=1
   value=n(word);member=any(a<=word<=b for a,b in union)
   d=0. if member else min(min(abs(value-n(a)),abs(value-n(b))) for a,b in union)
   assert v=={'word':word,'R':value,'member':member,'distance':d}
 for key,group in result['groups'].items():
  parts=key.split('/');dataset=parts[0];cohort=parts[-1];selection=parts[1:-1]
  selected=[r for r in rows if r['dataset']==dataset]
  if selection!=['all']:
   axis,value=selection;selected=[r for r in selected if str(r[axis])==value]
  if cohort!='all':selected=[r for r in selected if r['active']==(cohort=='active')]
  old=np.array([r['variants']['H0']['distance'] for r in selected],np.float64)
  for h,published in group.items():
   d=np.array([r['variants'][h]['distance'] for r in selected],np.float64)
   reconstructed={'points':len(selected),'membership':sum(r['variants'][h]['member'] for r in selected),
    'mean_distance':float(np.mean(d)) if len(d) else None,
    'RMS_distance':float(np.sqrt(np.mean(d*d))) if len(d) else None,
    'maximum_distance':float(np.max(d)) if len(d) else None,
    'improve':int(np.count_nonzero(d<old)),'regress':int(np.count_nonzero(d>old)),'tie':int(np.count_nonzero(d==old))}
   assert reconstructed==published,key+' '+h
 for path,digest in before['files'].items():assert sha(path)==digest,path
 dump(OUT/'INDEPENDENT-AUDIT.json',{'status':'PASS','all7662_original_operands_and_unions_rechecked':True,
  'all30648_cpp_words_reconstructed_by_independent_Python':count==30648,'words':count,
  'all7662_H0_source_words_exact':True,'all_groups_and_set_distance_metrics_exact':True,
  'no_library_load_no_new_hypothesis_no_audio':True,'all_original_study_files_unchanged':True,
  'auditor_sha256':sha(__file__),'before_sha256':sha(OUT/'INDEPENDENT-AUDIT-BEFORE.json'),
  'result_sha256':sha(OUT/'RESULTS.json')})
 print('PASS',count,'independent scalar words;',len(result['groups']),'metric groups')
if __name__=='__main__':main()
