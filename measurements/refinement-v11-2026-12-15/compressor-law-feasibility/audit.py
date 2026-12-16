#!/usr/bin/env python3
"""Independent exact-set sweep reconstruction, no gain/audio/model evaluation."""
import hashlib,json,struct
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
OUT=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def dump(p,v):
 with Path(p).open('x') as f:f.write(json.dumps(v,indent=2,allow_nan=False)+'\n')
def num(u):return struct.unpack('f',struct.pack('I',u))[0]
def bits(x):return struct.unpack('I',struct.pack('f',x))[0]
def exact_intersection(rows,members):
 events=defaultdict(int)
 for index in members:
  for a,b in rows[index]['reference_R_word_union']:events[a]+=1;events[b+1]-=1
 points=sorted(events);coverage=0;answer=[]
 for a,b in zip(points,points[1:]):
  coverage+=events[a]
  if coverage==len(members):
   if answer and answer[-1][1]+1==a:answer[-1][1]=b-1
   else:answer.append([a,b-1])
 return answer
def main():
 lock=read(OUT/'FROZEN-BEFORE.json')
 for p,h in lock['files'].items():assert sha(p)==h,p
 inputs=read(OUT.parent/'compressor-law/INPUT.json')['rows']
 coordfile=read(OUT/'COORDINATES.json');coords=coordfile['rows'];results=read(OUT/'RESULTS.json')
 assert len(inputs)==len(coords)==7662
 assert coordfile['freeze_sha256']==results['freeze_sha256']==sha(OUT/'FROZEN-BEFORE.json')
 assert results['coordinates_sha256']==sha(OUT/'COORDINATES.json')
 N=(1.011566162109375*.9885520935058594)*(1.011566162109375*.9885520935058594)
 for i,(r,c) in enumerate(zip(inputs,coords)):
  E=float.fromhex(r['E_hex']);T=num(r['T_word']);q=E/(T*N);branch=q>1
  fraction=Fraction(*E.as_integer_ratio())/Fraction(*T.as_integer_ratio())
  expected={'exact_E_over_T_and_branch':str(fraction.numerator)+'/'+str(fraction.denominator)+';'+str(int(branch)),
   'source_binary64_ratio':q.hex(),
   'source_binary32_ratio_and_branch':str(bits(min(q,float.fromhex('0x1.fffffep+127'))))+';'+str(int(branch)),
   'exact_E_T_pair_and_branch':r['E_hex']+';'+str(r['T_word'])+';'+str(int(branch))}
  assert c=={'row_index':i,'dataset':r['dataset'],'job':r['job'],'frame':r['frame'],
   'active':num(r['expected_H0_word'])<1.,'coordinates':expected}
 for key,published in results['groups'].items():
  dataset,cohort,mapname=key.split('/')
  indices=[i for i,r in enumerate(inputs) if dataset=='conditional_combined' or r['dataset']==dataset]
  if cohort!='all':indices=[i for i in indices if coords[i]['active']==(cohort=='active')]
  groups=defaultdict(list)
  for i in indices:groups[coords[i]['coordinates'][mapname]].append(i)
  repeated=[]
  for value,members in sorted(groups.items()):
   if len(members)==1:continue
   allowed=exact_intersection(inputs,members);own=sorted({inputs[i]['expected_H0_word'] for i in members})
   repeated.append({'coordinate':value,'row_indices':members,'multiplicity':len(members),
    'reference_union_intersection':allowed,'reference_consistent':bool(allowed),
    'source_R_distinct_words':own,'source_consistent':len(own)==1})
  singleton=sum(len(m)==1 for m in groups.values())
  recomputed={'rows':len(indices),'coordinate_groups':len(groups),'singleton_groups_and_rows':singleton,
   'repeated_groups':len(repeated),'repeated_rows':sum(len(m) for m in groups.values() if len(m)>1),
   'maximum_multiplicity':max([len(m) for m in groups.values()]+[0]),
   'reference_conflict_groups':sum(not r['reference_consistent'] for r in repeated),
   'reference_conflict_rows':sum(r['multiplicity'] for r in repeated if not r['reference_consistent']),
   'source_conflict_groups':sum(not r['source_consistent'] for r in repeated),'all_repeated_groups':repeated}
  assert published==recomputed,key
 for p,h in lock['files'].items():assert sha(p)==h,p
 dump(OUT/'INDEPENDENT-AUDIT.json',{'status':'PASS','all7662_coordinates_independently_reconstructed':True,
  'all36_groups_counts_and_complete_union_intersections_reconstructed':len(results['groups'])==36,
  'intersection_algorithm':'independent integer endpoint coverage sweep, no shared two-pointer implementation',
  'all_frozen_files_unchanged':True,'result_sha256':sha(OUT/'RESULTS.json'),
  'coordinate_sha256':sha(OUT/'COORDINATES.json'),'auditor_sha256':sha(__file__),
  'no_gain_function_model_or_audio_evaluation':True})
 print('PASS',len(coords),'coordinate rows,',len(results['groups']),'group summaries')
if __name__=='__main__':main()
