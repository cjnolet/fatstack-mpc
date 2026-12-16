#!/usr/bin/env python3
"""Four fixed scalar separate-log hypotheses, no DSP or audio generation."""
import argparse, ctypes, hashlib, json, platform, shutil, subprocess, sys
from collections import Counter
from pathlib import Path
import numpy as np
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
V10=ROOT/'measurements/refinement-v10-2026-12-15'
EXACT=V10/'f0-key-float-inverse'
V8=ROOT/'measurements/refinement-v8-2026-12-15/precision-witness'
TRACE8=V8/'post-primary/reduction-word-comparison'
LABELS=['H0','H1','H2','H3']
P=1.011566162109375*.9885520935058594
N=P*P
COMMAND=['/usr/bin/clang++','-std=c++17','-O3','-ffp-contract=off','-fno-fast-math','-shared','-dynamiclib',
 '-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1',
 '-isysroot','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk',str(OUT/'scalar.cpp'),'-o',str(OUT/'scalar.dylib')]
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):
 with Path(p).open('x') as f: f.write(json.dumps(x,indent=2,allow_nan=False)+'\n')
def verify(files):
 for p,h in files.items():assert sha(p)==h,p
def number(u):return float(np.uint32(u).view(np.float32))

def prepare():
 assert not (OUT/'FROZEN-BEFORE-BUILD.json').exists()
 own=read(EXACT/'INVERSE-h2-arm64.json');ref=read(EXACT/'INVERSE-reference.json')
 assert own['all_own_positive_controls_pass'] and own['query_count']==4998
 assert ref['query_count']==4998 and ref['empty_or_invalid_queries']==0
 refs={(r['job'],r['global_frame']):r for r in ref['points']};rows=[]
 for r in own['points']:
  t=r['owned_trace'];other=refs[(r['job'],r['global_frame'])]
  rows.append({'dataset':'v10-current209-F0','job':r['job'],'rate':r['rate'],'frame':r['global_frame'],
   'live_frame':r['live_frame'],'case':'F0','legacy_cohort':None,'E_hex':float(t['strong_envelope']).hex(),
   'T_word':int(np.float32(t['strong_threshold']).view(np.uint32)),
   'expected_H0_word':t['strong_R_word'],'reference_R_word_union':other['inverse']['R_word_union']})
 comparison=read(TRACE8/'COMPARISONS.json')['rows']
 full=read(V8/'post-primary/reduction-first/CONSTRAINTS.json')['rows']
 refs8={(r['case'],r['frame']):r for r in full if r['role']=='reference'}
 assert len(comparison)==len(refs8)==2664
 for r in comparison:
  other=refs8[(r['case'],r['frame'])];assert other['common_ranges']
  rows.append({'dataset':'v8-historical207-C0','job':r['case'],'rate':96000,'frame':r['frame'],
   'live_frame':r['frame'],'case':r['case'],'legacy_cohort':r['cohort'],
   'E_hex':r['current_envelope_hex'],'T_word':r['current_threshold_word'],
   'expected_H0_word':r['current_source_predicted_R_word'],'reference_R_word_union':other['common_ranges']})
 assert len(rows)==7662
 dump(OUT/'INPUT.json',{'rows':rows,'preserve_all_queries':True,'no_lattice_filter_or_fitted_word':True})
 shutil.copyfile(ROOT/'plugins/Fatstack/src/FastApproxMath.h',OUT/'FastApproxMath.h')
 paths=[Path(__file__),OUT/'scalar.cpp',OUT/'FastApproxMath.h',OUT/'PRIOR-AUDIT.md',OUT/'INPUT.json',
  ROOT/'plugins/Fatstack/src/Fatstack.cpp',ROOT/'plugins/Fatstack/src/FastApproxMath.h',
  EXACT/'INVERSE-h2-arm64.json',EXACT/'INVERSE-reference.json',EXACT/'FROZEN-BEFORE.json',
  EXACT/'TRACE-RECEIPT.json',EXACT/'FINAL-AUDIT.json',
  V10/'standard-log-whole-model/REPORT.md',V10/'power-standard-log/PRIOR-AUDIT.json',
  V8/'post-primary/reduction-first/CONSTRAINTS.json',V8/'post-primary/reduction-first/HYPOTHESIS-BEFORE.json',
  TRACE8/'COMPARISONS.json',TRACE8/'FINAL-AUDIT.json',TRACE8/'OUTPUT-GUARD.json',TRACE8/'model-frozen.cpp']
 dump(OUT/'FROZEN-BEFORE-BUILD.json',{
  'status':'SOURCE_OPERANDS_COMPILER_COMMAND_FROZEN_BEFORE_COMPILATION_OR_SCALAR_OUTPUT',
  'root_authorization':'Root explicitly authorized this fixed H0-H3 public scalar preparation, compilation and computation after source/operands/compiler/artifact freeze; no plugin/audio candidate or reference audio.',
  'compiler_version':subprocess.check_output(['/usr/bin/clang++','--version'],text=True),
  'platform':platform.platform(),'command':COMMAND,'files':{str(p):sha(p) for p in paths},
  'hypotheses':{
   'H0':'fastExp2(-.9f*fastLog2(float(E/(double(T)*N))))',
   'H1':'fastExp2(.9f*(fastLog2(float(double(T)*N))-fastLog2(float(E))))',
   'H2':'fastExp2(.9f*(fastLog2(T)-fastLog2(float(E/N))))',
   'H3':'logT=fastLog2(T); logN=fastLog2(float(N)); sum=float(logT+logN); difference=float(sum-fastLog2(float(E))); fastExp2(float(.9f*difference))'},
  'common_graph':'binary64 P=L*C,N=P*P; T is saved float. All variants use original double ratio>1 unity branch, else exact float1. H0 ratio has unchanged FLTMAX clamp before cast. Every other cast/product/add/subtract is explicit in scalar.cpp; compiler contraction is off, public helper unchanged.',
  'constants':{'L':1.011566162109375,'C':.9885520935058594,'P':P,'N':N},
  'positive_control':'H0 must equal ALL7662 saved traced source R words before reference metrics. Fail/retain and stop before interpretation otherwise.',
  'metrics':'All queries retained; exact membership in full unrestricted-float reference unions; dimensionless R mean/RMS/max minimum set distance; strict improve/regress/tie versus H0. Group all/active/inactive, rate/job, case and original v8 cohort. Active means expected source R<1.',
  'decision':'No audio candidate authorized. These are data-selected general arithmetic graphs, not independent validation. Report every hypothesis, failure and regression; no output fitting or adaptive extension.',
  'scope':'v10 all4998 current209 F0 source-traced points plus separate historical207 C0 v8 all2664 points. v8 ranges are all-float H4, not old final-round-only bounds. Historical207 is not current209 golden parity. All conditional upstream/uncompressed-companion/makeup assumptions remain.',
  'unchanged':'No E/T/envelope/calibration/exponent/constant/target modification, source/Git/UI/device/audio output or reference loading.'})
 print('FROZEN',sha(OUT/'FROZEN-BEFORE-BUILD.json'),len(rows),'rows',flush=True)

def compile_():
 lock=read(OUT/'FROZEN-BEFORE-BUILD.json');verify(lock['files'])
 assert not (OUT/'scalar.dylib').exists() and not (OUT/'COMPILED-BEFORE-OUTPUT.json').exists()
 r=subprocess.run(COMMAND,text=True,capture_output=True)
 (OUT/'compile.log').write_text(r.stdout+r.stderr)
 dump(OUT/'BUILD.json',{'command':COMMAND,'returncode':r.returncode,'log_sha256':sha(OUT/'compile.log')})
 r.check_returncode();verify(lock['files'])
 dump(OUT/'COMPILED-BEFORE-OUTPUT.json',{'source_freeze_sha256':sha(OUT/'FROZEN-BEFORE-BUILD.json'),
  'files':{str(OUT/n):sha(OUT/n) for n in ['scalar.cpp','FastApproxMath.h','scalar.dylib','compile.log','BUILD.json']},
  'no_scalar_library_load_or_output_yet':True})
 print('COMPILED',sha(OUT/'COMPILED-BEFORE-OUTPUT.json'),flush=True)

def summarize(rows,label):
 d=np.array([r['variants'][label]['distance'] for r in rows],np.float64)
 old=np.array([r['variants']['H0']['distance'] for r in rows],np.float64)
 return {'points':len(rows),'membership':sum(r['variants'][label]['member'] for r in rows),
  'mean_distance':float(np.mean(d)) if len(d) else None,'RMS_distance':float(np.sqrt(np.mean(d*d))) if len(d) else None,
  'maximum_distance':float(np.max(d)) if len(d) else None,
  'improve':int(np.count_nonzero(d<old)),'regress':int(np.count_nonzero(d>old)),'tie':int(np.count_nonzero(d==old))}

def analyze():
 lock=read(OUT/'FROZEN-BEFORE-BUILD.json');verify(lock['files'])
 built=read(OUT/'COMPILED-BEFORE-OUTPUT.json');verify(built['files'])
 assert built['source_freeze_sha256']==sha(OUT/'FROZEN-BEFORE-BUILD.json')
 rows=read(OUT/'INPUT.json')['rows']
 E=np.ascontiguousarray([float.fromhex(r['E_hex']) for r in rows],np.float64)
 T=np.ascontiguousarray(np.array([r['T_word'] for r in rows],np.uint32).view(np.float32))
 assert np.isfinite(E).all() and np.isfinite(T).all() and np.all(E>0) and np.all(T>0)
 assert np.all(E<=np.finfo(np.float32).max)
 output=np.empty((len(rows),4),np.uint32)
 lib=ctypes.CDLL(str(OUT/'scalar.dylib'));api=lib.evaluate;api.restype=None
 api.argtypes=[ctypes.c_size_t,np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS'),
  np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS'),np.ctypeslib.ndpointer(dtype=np.uint32,flags='C_CONTIGUOUS')]
 api(len(rows),E,T,output)
 expected=np.array([r['expected_H0_word'] for r in rows],np.uint32)
 equal=output[:,0]==expected
 if not equal.all():
  dump(OUT/'H0-FAILURE.json',{'all_rows':[{**r,'computed_H0_word':int(out),'equal':bool(eq)} for r,out,eq in zip(rows,output[:,0],equal)],'no_reference_scores':True})
  raise AssertionError('H0 trace mismatch')
 for i,r in enumerate(rows):
  union=r['reference_R_word_union'];r['active']=number(r['expected_H0_word'])<1.;r['variants']={}
  for k,label in enumerate(LABELS):
   word=int(output[i,k]);value=number(word);member=any(a<=word<=z for a,z in union)
   distance=0. if member else min(min(abs(value-number(a)),abs(value-number(z))) for a,z in union)
   r['variants'][label]={'word':word,'R':value,'member':member,'distance':distance}
 groups={}
 for dataset in sorted({r['dataset'] for r in rows}):
  population=[r for r in rows if r['dataset']==dataset]
  selections={'all':population}
  for axis in ['job','rate','case','legacy_cohort']:
   for key in sorted({str(r[axis]) for r in population}):selections[axis+'/'+key]=[r for r in population if str(r[axis])==key]
  for key,pop in selections.items():
   for cohort in ['all','active','inactive']:
    selected=pop if cohort=='all' else [r for r in pop if r['active']==(cohort=='active')]
    groups[dataset+'/'+key+'/'+cohort]={h:summarize(selected,h) for h in LABELS}
 dump(OUT/'RESULTS.json',{'freeze_sha256':sha(OUT/'FROZEN-BEFORE-BUILD.json'),'compile_lock_sha256':sha(OUT/'COMPILED-BEFORE-OUTPUT.json'),
  'all7662_H0_words_exact':True,'groups':groups,'rows':rows,'units':'Dimensionless compressor R, not audio FS.',
  'no_fitting_or_audio_or_candidate':True})
 verify(lock['files']);verify(built['files'])
 dump(OUT/'FINAL-AUDIT.json',{'all_frozen_dependencies_unchanged':True,'all7662_H0_words_exact':True,
  'rows':len(rows),'all_hypotheses_and_queries_retained':True,'result_sha256':sha(OUT/'RESULTS.json'),
  'no_DSP_audio_source_Git_device_reference_or_network_action':True})
 for dataset in sorted({r['dataset'] for r in rows}):
  for cohort in ['all','active','inactive']:print(dataset,cohort,json.dumps(groups[dataset+'/all/'+cohort]),flush=True)

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['prepare','compile','analyze']);args=parser.parse_args()
 {'prepare':prepare,'compile':compile_,'analyze':analyze}[args.stage]()
