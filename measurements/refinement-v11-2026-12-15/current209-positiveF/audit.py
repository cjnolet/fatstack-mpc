#!/usr/bin/env python3
"""Independent scalar preimages, audio/guard/tuple and collision reconstruction."""
import hashlib,json,math,struct
from collections import defaultdict
from functools import lru_cache
from fractions import Fraction
from pathlib import Path
import numpy as np
from scipy.io import wavfile
OUT=Path(__file__).resolve().parent
V8=OUT.parents[2]/'measurements/refinement-v8-2026-12-15/precision-witness'
def sha(q):return hashlib.sha256(Path(q).read_bytes()).hexdigest()
def read(q):return json.loads(Path(q).read_text())
def dump(q,v):
 with Path(q).open('x') as f:f.write(json.dumps(v,indent=2,allow_nan=False)+'\n')
def f(x):
 try:return struct.unpack('<f',struct.pack('<f',x))[0]
 except OverflowError:return math.copysign(math.inf,x)
def w(x):return struct.unpack('<I',struct.pack('<f',x))[0]
def v(x):return struct.unpack('<f',struct.pack('<I',x))[0]
B=1.1219635009765625;L=1.011566162109375;C=.9885520935058594;P=L*C;N=P*P
LAST=w(np.nextafter(np.float32(1.0001),np.float32(0))) if float(np.float32(1.0001))>1.0001 else w(np.float32(1.0001))
def base(x):return f(f(f(x*B)*L)*C)
def processed(x,r,D):return f(f(f(f(x*r)*D)*L)*C)
def first(target,fun,sentinel,strict=False):
 lo,hi=0,sentinel
 while lo<hi:
  mid=(lo+hi)//2
  if mid==sentinel:yes=True
  else:
   z=fun(v(mid));yes=z>target if strict else z>=target
  if yes:hi=mid
  else:lo=mid+1
 return lo
@lru_cache(maxsize=None)
def x_interval(word):
 target=v(word)
 return first(target,base,0x7f800000),first(target,base,0x7f800000,True)
def union_sweep(unions,needed):
 events=defaultdict(int)
 for union in unions:
  for a,b in union:events[a]+=1;events[b+1]-=1
 points=sorted(events);coverage=0;answer=[]
 for a,b in zip(points,points[1:]):
  coverage+=events[a]
  if coverage>=needed:
   if answer and answer[-1][1]+1==a:answer[-1][1]=b-1
   else:answer.append([a,b-1])
 return answer
@lru_cache(maxsize=None)
def independently_inverse(baseword,outword,Dword):
 a,z=x_interval(baseword);assert 0<z-a<=4096
 target=v(outword);D=v(Dword);latent=[]
 for xword in range(a,z):
  x=v(xword);assert base(x)==v(baseword)
  lo=first(target,lambda r:processed(x,r,D),LAST+1)
  after=first(target,lambda r:processed(x,r,D),LAST+1,True)
  if lo<after and lo<=LAST:latent.append({'X_word':xword,'R_words':[lo,min(after-1,LAST)]})
 union=union_sweep([[r['R_words']] for r in latent],1)
 return {'X_words_half_open':[a,z],'X_count':z-a,'R_word_union':union,
  'R_word_count':sum(b-a+1 for a,b in union),'all_latent_X_R_intervals':latent}
def wave(q):
 rate,a=wavfile.read(q);assert rate==96000 and a.dtype==np.float32 and a.shape==(96017,2) and np.isfinite(a).all()
 return a
def log(x):
 bits=w(x);m=v((bits&0x007fffff)|0x3f000000);y=f(f(bits)*f(2**-23))
 line=f(math.fma(m,f(-1.498030302),f(y-f(124.22551499))))
 return f(line+f(f(-1.72587999)/f(m+f(.3520887068))))
def exp(x):
 clipped=max(x,-126.);z=f(f(clipped-f(int(clipped)))+(1. if x<0 else 0.))
 curved=f(math.fma(z,f(-1.49012907),f(clipped+f(121.2740575))))
 return int(f(f(curved+f(f(27.7280233)/f(f(4.84252568)-z)))*8388608.))
def source_R(E,T,active):
 ratio=E/(T*N)
 return exp(f(f(-.9)*log(f(min(ratio,float.fromhex('0x1.fffffep+127')))))) if active and ratio>1 else w(1.)
def main():
 lock=read(OUT/'ANALYSIS-FROZEN-BEFORE.json');source=read(OUT/'SOURCE-FROZEN-BEFORE-BUILD.json')
 built=read(OUT/'COMPILED-BEFORE-OUTPUT.json');receipt=read(OUT/'ANALYSIS-RECEIPT.json')
 pinned=lock['files']|source['files']|built['files']|receipt['outputs']
 for q,h in pinned.items():assert sha(q)==h,q
 dump(OUT/'INDEPENDENT-AUDIT-BEFORE.json',{'auditor_sha256':sha(__file__),'files':pinned,
  'method':'Independent Python scalar binary-search preimages and endpoint-coverage unions; no instrument/native library loading or new audio.'})
 jobs=read(OUT/'JOBS.json')['jobs'];points=read(OUT/'PROTOCOL.json')['queries'];assert len(points)==888
 baseaudio={};refaudio={};traces={};wordcount=0
 raw=read(OUT/'RAW-CURRENT209-REFERENCE.json')['rows'];rawmap={r['key']:r for r in raw}
 for j in jobs:
  key=j['key'];a=wave(OUT/'renders/baseline'/(key+'.wav'));b=wave(OUT/'renders/instrument'/(key+'.wav'));r=wave(j['reference'])
  assert a.tobytes()==b.tobytes();wordcount+=a.size;baseaudio[key]=a;refaudio[key]=r
  traces[key]=dict(np.load(OUT/'traces'/(key+'.npz')))
  d=a.astype(np.float64)-r.astype(np.float64)
  assert rawmap[key]=={'key':key,'maximum_FS':float(np.max(abs(d))),'RMS_FS':float(np.sqrt(np.mean(d*d))),
   'different_words':int(np.count_nonzero(a.view(np.uint32)!=r.view(np.uint32))),'channel_words':int(a.size)}
 guards=read(OUT/'WITNESS-GUARDS.json');assert guards['all_pass'] and len(guards['rows'])==9
 public=read(V8/'PUBLIC-MAKEUP-PREDICTIONS.json')
 for row in guards['rows']:
  t=traces[row['key']];case=row['key'].split('/')[0]
  assert all(a.shape==(96017,) and np.isfinite(a).all() for a in t.values())
  assert np.all(t['input_gain']==1.) and np.all(t['output_gain']==1.)
  assert np.all(t['activated'][points]==1) and np.all(t['awake'][points]==1)
  assert np.array_equal(t['makeup'][points].view(np.uint32),np.array([r['makeup_gain_word'] for r in public[case]],np.uint32))
  assert all(source_R(float(t['envelope'][i]),float(t['threshold'][i]),bool(t['activated'][i]))==w(t['reduction'][i]) for i in points)
  assert all(value is True for k,value in row.items() if k!='key')
 for case in ['F0','F100','F0_to100']:
  for probe in ['w11','w13']:
   assert all(np.array_equal(traces[case+'/'+probe][field],traces[case+'/w9'][field]) for field in ['envelope','threshold','reduction','makeup'])
   for pop in [baseaudio,refaudio]:assert np.array_equal(pop[case+'/'+probe][:,1].view(np.uint32),pop[case+'/w9'][:,1].view(np.uint32))
 for g in guards['conditioning']:
  pop=baseaudio if g['role']=='current209' else refaudio;x=pop['F0/'+g['probe']][:,0];y=pop[g['case']+'/'+g['probe']][:,0]
  assert g['complete_F0_left_min']==float(np.min(abs(x)))>1e-6
  assert g['complete_processed_left_max']==float(np.max(abs(y)))<.8
  assert g['query_signs_match'] and np.all(np.signbit(x[points])==np.signbit(y[points])) and g['all_pass']
 old=read(OUT.parent/'compressor-law/INPUT.json')['rows'];oldhist=[r for r in old if r['dataset']=='v8-historical207-C0']
 hist=read(OUT/'HISTORICAL-COMPARISON.json');assert len(hist['rows'])==2664
 for before,after in zip(oldhist,hist['rows']):
  i=before['frame'];t=traces[before['case']+'/w9']
  assert after=={'case':before['case'],'frame':i,'old_E_hex':before['E_hex'],'new_E_hex':float(t['envelope'][i]).hex(),
   'old_T_word':before['T_word'],'new_T_word':w(t['threshold'][i]),'old_R_word':before['expected_H0_word'],'new_R_word':w(t['reduction'][i]),
   'E_exact':float.fromhex(before['E_hex'])==float(t['envelope'][i]),'T_exact':before['T_word']==w(t['threshold'][i]),'R_exact':before['expected_H0_word']==w(t['reduction'][i])}
 assert hist['counts']=={k:sum(r[k] for r in hist['rows']) for k in ['E_exact','T_exact','R_exact']}
 previous={(r['case'],r['frame']):r['common_ranges'] for r in read(V8/'post-primary/reduction-first/CONSTRAINTS.json')['rows'] if r['role']=='reference'}
 witness_count=common_count=0
 for role,pop in [('current209',baseaudio),('reference',refaudio)]:
  inverse=read(OUT/('INVERSE-'+role+'.json'));assert inverse['R_last_word']==LAST
  assert len(inverse['witness_rows'])==7992 and len(inverse['common_rows'])==2664
  saved={}
  for r in inverse['witness_rows']:
   case=r['case'];probe=r['probe'];i=r['frame'];key=case+'/'+probe
   computed=independently_inverse(w(abs(pop['F0/'+probe][i,0])),w(abs(pop[key][i,0])),w(traces[key]['makeup'][i]))
   assert r['inverse']==computed,(role,case,probe,i)
   own=w(traces[key]['reduction'][i]);assert r['source_R_word']==own
   if role=='current209':assert r['source_control_pass'] and any(a<=own<=b for a,b in computed['R_word_union'])
   saved[case,probe,i]=computed['R_word_union'];witness_count+=1
  for r in inverse['common_rows']:
   case=r['case'];i=r['frame'];common=union_sweep([saved[case,p,i] for p in ['w9','w11','w13']],3)
   assert common==r['R_word_union'] and common
   own=w(traces[case+'/w9']['reduction'][i]);assert r['source_R_word']==own
   if role=='current209':assert r['source_control_pass'] and any(a<=own<=b for a,b in common)
   else:assert r['old_0_1_union_exact'] and union_sweep([common,[[0,w(1.)]]],2)==previous[case,i]
   common_count+=1
  print('independent inverse exact',role,flush=True)
 rows=read(OUT/'CURRENT-COORDINATE-INPUT.json')['rows'];collision=read(OUT/'CURRENT-COLLISIONS.json');coords=collision['coordinates']
 assert len(rows)==len(coords)==7662
 refcommon={(r['case'],r['frame']):r['R_word_union'] for r in read(OUT/'INVERSE-reference.json')['common_rows']}
 assert rows[:4998]==[r for r in old if r['dataset']=='v10-current209-F0']
 for r in rows[4998:]:
  t=traces[r['case']+'/w9'];i=r['frame'];assert r['E_hex']==float(t['envelope'][i]).hex()
  assert r['T_word']==w(t['threshold'][i]) and r['expected_H0_word']==w(t['reduction'][i])
  assert r['reference_R_word_union']==refcommon[r['case'],i]
 for i,(r,c) in enumerate(zip(rows,coords)):
  E=float.fromhex(r['E_hex']);T=v(r['T_word']);q=E/(T*N);branch=q>1
  real=Fraction(*E.as_integer_ratio())/Fraction(*T.as_integer_ratio())
  maps={'exact_E_over_T_and_branch':str(real.numerator)+'/'+str(real.denominator)+';'+str(int(branch)),
   'source_binary64_ratio':q.hex(),'source_binary32_ratio_and_branch':str(w(f(min(q,float.fromhex('0x1.fffffep+127')))))+';'+str(int(branch)),
   'exact_E_T_pair_and_branch':r['E_hex']+';'+str(r['T_word'])+';'+str(int(branch))}
  assert c=={'row_index':i,'dataset':r['dataset'],'job':r['job'],'frame':r['frame'],'active':v(r['expected_H0_word'])<1.,'coordinates':maps}
 for key,published in collision['groups'].items():
  dataset,cohort,mapname=key.split('/');selected=[i for i,r in enumerate(rows) if dataset=='conditional_combined' or r['dataset']==dataset]
  if cohort!='all':selected=[i for i in selected if coords[i]['active']==(cohort=='active')]
  groups=defaultdict(list)
  for i in selected:groups[coords[i]['coordinates'][mapname]].append(i)
  repeated=[]
  for coordinate,members in sorted(groups.items()):
   if len(members)==1:continue
   allowed=union_sweep([rows[i]['reference_R_word_union'] for i in members],len(members));own=sorted({rows[i]['expected_H0_word'] for i in members})
   repeated.append({'coordinate':coordinate,'row_indices':members,'multiplicity':len(members),'reference_union_intersection':allowed,
    'reference_consistent':bool(allowed),'source_R_distinct_words':own,'source_consistent':len(own)==1})
  assert published=={'rows':len(selected),'coordinate_groups':len(groups),'singleton_groups_and_rows':sum(len(m)==1 for m in groups.values()),
   'repeated_groups':len(repeated),'repeated_rows':sum(len(m) for m in groups.values() if len(m)>1),'maximum_multiplicity':max([len(m) for m in groups.values()]+[0]),
   'reference_conflict_groups':sum(not r['reference_consistent'] for r in repeated),
   'reference_conflict_rows':sum(r['multiplicity'] for r in repeated if not r['reference_consistent']),
   'source_conflict_groups':sum(not r['source_consistent'] for r in repeated),'all_repeated_groups':repeated},key
 for q,h in pinned.items():assert sha(q)==h,q
 dump(OUT/'INDEPENDENT-AUDIT.json',{'status':'PASS','all9_capture_pairs_audio_byte_exact':True,'audio_channel_words':wordcount,
  'all9_complete_raw_metrics_reconstructed':True,'all_witness_parameter_makeup_activity_headroom_sign_and_H0_guards_pass':True,
  'all2664_historical_tuples_reconstructed':True,'individual_witness_inverses_reconstructed':witness_count,
  'common_unions_reconstructed':common_count,'all2664_reference_old_domain_unions_exact':True,
  'all7662_coordinates_and36_collision_groups_reconstructed':True,
  'independence':'Scalar Python binary search and endpoint coverage sweep; original inverse is vectorized NumPy and two-pointer common intersection. No library load/newaudio.',
  'all_frozen_dependencies_unchanged':True,'auditor_sha256':sha(__file__),'before_sha256':sha(OUT/'INDEPENDENT-AUDIT-BEFORE.json')})
 print('AUDIT PASS',wordcount,'audio words,',witness_count,'witness inverses,',common_count,'common unions',flush=True)
if __name__=='__main__':main()
