#!/usr/bin/env python3
"""Fixed saved-data coordinate collision screen; no gain/model/audio outputs."""
import argparse,hashlib,json,struct,sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
PREVIOUS=OUT.parent/'compressor-law'
MAPS=['exact_E_over_T_and_branch','source_binary64_ratio','source_binary32_ratio_and_branch','exact_E_T_pair_and_branch']
DATASETS=['v10-current209-F0','v8-historical207-C0']
P=1.011566162109375*.9885520935058594
N=P*P
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def dump(p,x):
 with Path(p).open('x') as f:f.write(json.dumps(x,indent=2,allow_nan=False)+'\n')
def verify(files):
 for p,h in files.items():assert sha(p)==h,p
def f32(x):return struct.unpack('<f',struct.pack('<f',x))[0]
def word(x):return struct.unpack('<I',struct.pack('<f',x))[0]
def value(u):return struct.unpack('<f',struct.pack('<I',u))[0]
def intersection(left,right):
 i=j=0;out=[]
 while i<len(left) and j<len(right):
  a,b=left[i];c,d=right[j];lo=max(a,c);hi=min(b,d)
  if lo<=hi:out.append([lo,hi])
  if b<d:i+=1
  else:j+=1
 return out
def coordinates(row):
 E=float.fromhex(row['E_hex']);T=value(row['T_word'])
 ratio=E/(T*N);branch=ratio>1
 assert E>0 and T>0
 exact=Fraction.from_float(E)/Fraction.from_float(T)
 return {
  'exact_E_over_T_and_branch':str(exact.numerator)+'/'+str(exact.denominator)+';'+str(int(branch)),
  'source_binary64_ratio':ratio.hex(),
  'source_binary32_ratio_and_branch':str(word(f32(min(ratio,float.fromhex('0x1.fffffep+127')))))+';'+str(int(branch)),
  'exact_E_T_pair_and_branch':row['E_hex']+';'+str(row['T_word'])+';'+str(int(branch))}

def freeze():
 assert not (OUT/'FROZEN-BEFORE.json').exists()
 paths=[Path(__file__),OUT/'audit.py',OUT/'DESIGN.md',OUT/'PRIOR.md',
  PREVIOUS/'INPUT.json',PREVIOUS/'FROZEN-BEFORE-BUILD.json',PREVIOUS/'INDEPENDENT-AUDIT.json',
  PREVIOUS/'REPORT.md',PREVIOUS/'RESULTS.json',
  ROOT/'tools/research_sample_threshold.py',ROOT/'plugins/Fatstack/src/FastApproxMath.h',ROOT/'plugins/Fatstack/src/Fatstack.cpp',
  ROOT/'measurements/sample-accuracy-2026-12-14/dynamics/fastapprox_helpers/model.c',
  ROOT/'measurements/sample-accuracy-2026-12-14/dynamics/fastapprox_helpers/fit_dynamics.py',
  ROOT/'measurements/sample-accuracy-2026-12-14/dynamics/README.md',
  ROOT/'measurements/refinement-v4-2026-12-15/dynamics/README.md',
  ROOT/'measurements/refinement-v5-2026-12-15/dynamics/README.md',
  ROOT/'measurements/refinement-v8-2026-12-15/precision-witness/README.md',
  ROOT/'measurements/refinement-v10-2026-12-15/startup-planning/RELEASE-CLOCK-REPORT.md']
 dump(OUT/'FROZEN-BEFORE.json',{'status':'SCRIPTS_OPERANDS_MAPS_METRICS_FROZEN_BEFORE_COORDINATE_ANALYSIS',
  'authorization':'Root explicitly authorized saved-data collision screen after freeze; no audio/model output or new gain hypothesis.',
  'maps':MAPS,'normalization_N_binary64_hex':N.hex(),'populations':DATASETS+['conditional_combined'],
  'cohorts':['all','active','inactive'],'active':'expected source R word<binary32 one; not inferred reference state',
  'metrics':'Groups/singletons/repeated rows/max multiplicity; every repeated group exact full-union intersection and source singleton intersection. Keep all singleton and no-repeat counts and every conflict.',
  'branch':'Every map except ratio64 includes actual source double ratio>1. ratio64 determines branch. No branch is silently inferred from rounded ratio.',
  'positive_control':'Current source ratio32+actualbranch must have one common saved sourceR word per group. Other abstraction conflicts are retained, not hidden.',
  'no_hull_no_gain_fit_no_function_construction':True,
  'scope':'Only conditional saved E/T/R operands; historical207 remains separate and combined inference conditional. No reference-private state inferred directly.',
  'files':{str(p):sha(p) for p in paths}})
 print('FROZEN',sha(OUT/'FROZEN-BEFORE.json'),flush=True)

def summarize(rows,indices,mapname,coords):
 groups=defaultdict(list)
 for i in indices:groups[coords[i]['coordinates'][mapname]].append(i)
 repeated=[];singleton=0
 for key,members in sorted(groups.items()):
  if len(members)==1:singleton+=1;continue
  allowed=rows[members[0]]['reference_R_word_union']
  for i in members[1:]:allowed=intersection(allowed,rows[i]['reference_R_word_union'])
  own=sorted({rows[i]['expected_H0_word'] for i in members})
  repeated.append({'coordinate':key,'row_indices':members,'multiplicity':len(members),
   'reference_union_intersection':allowed,'reference_consistent':bool(allowed),
   'source_R_distinct_words':own,'source_consistent':len(own)==1})
 return {'rows':len(indices),'coordinate_groups':len(groups),'singleton_groups_and_rows':singleton,
  'repeated_groups':len(repeated),'repeated_rows':sum(r['multiplicity'] for r in repeated),
  'maximum_multiplicity':max(map(len,groups.values()),default=0),
  'reference_conflict_groups':sum(not r['reference_consistent'] for r in repeated),
  'reference_conflict_rows':sum(r['multiplicity'] for r in repeated if not r['reference_consistent']),
  'source_conflict_groups':sum(not r['source_consistent'] for r in repeated),
  'all_repeated_groups':repeated}

def analyze():
 lock=read(OUT/'FROZEN-BEFORE.json');verify(lock['files'])
 rows=read(PREVIOUS/'INPUT.json')['rows'];assert len(rows)==7662
 coords=[{'row_index':i,'dataset':r['dataset'],'job':r['job'],'frame':r['frame'],
  'active':value(r['expected_H0_word'])<1.,'coordinates':coordinates(r)} for i,r in enumerate(rows)]
 dump(OUT/'COORDINATES.json',{'freeze_sha256':sha(OUT/'FROZEN-BEFORE.json'),'rows':coords})
 results={}
 for dataset in DATASETS+['conditional_combined']:
  base=[i for i,r in enumerate(rows) if dataset=='conditional_combined' or r['dataset']==dataset]
  for cohort in ['all','active','inactive']:
   indices=base if cohort=='all' else [i for i in base if coords[i]['active']==(cohort=='active')]
   for mapname in MAPS:results[dataset+'/'+cohort+'/'+mapname]=summarize(rows,indices,mapname,coords)
 # A source failure here means the callsite-sufficient map was incorrectly implemented.
 required=[v for k,v in results.items() if k.endswith('/source_binary32_ratio_and_branch')]
 assert all(v['source_conflict_groups']==0 for v in required)
 dump(OUT/'RESULTS.json',{'freeze_sha256':sha(OUT/'FROZEN-BEFORE.json'),
  'coordinates_sha256':sha(OUT/'COORDINATES.json'),'source_ratio32_positive_control_pass':True,
  'groups':results,'no_gain_prediction_fit_audio_model_or_function_constructed':True})
 verify(lock['files'])
 dump(OUT/'FINAL-AUDIT.json',{'frozen_files_unchanged':True,'rows':len(rows),'result_sha256':sha(OUT/'RESULTS.json'),
  'coordinate_sha256':sha(OUT/'COORDINATES.json'),'all_source_ratio32_controls_pass':True})
 for key,group in results.items():
  if '/active/' in key:print(key,json.dumps({k:v for k,v in group.items() if k!='all_repeated_groups'}),flush=True)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('stage',choices=['freeze','analyze']);a=p.parse_args()
 {'freeze':freeze,'analyze':analyze}[a.stage]()
