from pathlib import Path
import ctypes,difflib,hashlib,importlib.util,json,shutil,subprocess,sys,time
import numpy as np
from scipy.io import wavfile
O=Path(__file__).resolve().parent; S=O.parent/'shared'
SDK=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v19-2026-12-16/sleep-target-snap/source209')
KEYS=['Output','Fatness','Color','Gain']
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def metric(y,r):
 e=y.astype(np.float64)-r.astype(np.float64)
 return {'rms_FS':float(np.sqrt(np.mean(e*e))),'max_FS':float(np.max(np.abs(e))),'pass_1e_6':bool(np.max(np.abs(e))<=1e-6),'exact':y.tobytes()==r.tobytes()}
def check():
 for p,h in json.loads((O/'FROZEN-BEFORE.json').read_text())['files'].items():assert sha(p)==h,p

def prepare():
 assert not (O/'FROZEN-BEFORE.json').exists()
 b=(S/'baseline.cpp').read_text();assert sha(S/'baseline.cpp')=='bebedec73e662b133d753cf9fd158788d7734a311f5c66e1614b392fe77102dd'
 a='        const double y = c.b0 * x + c.b1 * x1 + c.b2 * x2 - c.a1 * y1 - c.a2 * y2;'
 z='''        double y = c.b1 * x1;
        y = std::fma(c.b0, x, y);
        y = std::fma(c.b2, x2, y);
        y = std::fma(-c.a1, y1, y);
        y = std::fma(-c.a2, y2, y);'''
 assert b.count(a)==1;c=b.replace(a,z)
 for label,source in [('H0',b),('H1',c)]:
  (O/(label+'.cpp')).write_text(source);d=O/'build'/label;d.mkdir(parents=True)
  (d/'model.cpp').write_text(source)
  for name in ['FastApproxMath.h','bridge.cpp']:shutil.copyfile(S/name,d/name)
 (O/'H1.patch').write_text(''.join(difflib.unified_diff(b.splitlines(True),c.splitlines(True),fromfile='current-main-bebedec7',tofile='isolated-double-color-fma')))
 records=json.loads((S/'DATASETS.json').read_text());assert len(records)==141
 dump(O/'RECORDS.json',records)
 dump(O/'PROTOCOL.json',{'hypothesis':'Only Double Biquad::process changes expression order to rounded initial b1*x1, fma(b0,x,y), fma(b2,x2,y), fma(-a1,y1,y), fma(-a2,y2,y). This is an isolated current-main operation-order backport, not whole H2 or Float states.','unchanged':'All Double coefficients/states, targets, clocks, parameter ranges/mapping, measured Float HP processMeasured, detector/limiter and source outside this five-line chain remain unchanged.','selection':'Shared141 known matched-control records: main114 cache anchors plus27 benchmark Color Gain0 records. No unseen claim; no sealed inputs.','primary':'Complete raw stereo; no fitting, alignment, normalization, trimming or recording-specific correction.','gates':'All114 H0 cache anchors must match full words; all finite; every record RMS and peak must not regress and no 1e-6 pass loss. Any regression rejects automatic adoption. At least 1% RMS and peak improvement on a nonzero Color benchmark required for promising status.','native_scope':'Private source compiler/harness only, no product actions. Explicit std::fma under -ffp-contract=off and -fno-fast-math tests native operation precision. No actual VST3 parity or audible identity claim.'})
 files=[Path(__file__),S/'BASELINE-FREEZE.json',S/'DATASETS.json',O/'H0.cpp',O/'H1.cpp',O/'H1.patch',O/'RECORDS.json',O/'PROTOCOL.json']+[p for p in (O/'build').rglob('*') if p.is_file()]
 for r in records:
  files += [Path(r['input']),Path(r['reference'])]
  if r.get('golden'):files.append(Path(r['golden']))
 for name in ['mpc_plugin.h','mpc_vst2_abi.h','mpc_resources.h']:
  p=SDK/name
  if not p.exists():p=SDK/'framework'/name
  files.append(p)
 dump(O/'FROZEN-BEFORE.json',{'timestamp':time.time(),'before_build_or_audio':True,'baseline_sha256':sha(O/'H0.cpp'),'candidate_sha256':sha(O/'H1.cpp'),'files':{str(p):sha(p) for p in files}})

def build():
 check();rows=[]
 for label in ['H0','H1']:
  d=O/'build'/label
  cmd=['/Library/Developer/CommandLineTools/usr/bin/clang++','-std=c++17','-O3','-fno-fast-math','-ffp-contract=off','-fno-associative-math','-dynamiclib','-nostdinc++','-isysroot','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-I',str(SDK),'-I',str(SDK/'framework'),str(d/'bridge.cpp'),'-o',str(d/'render.dylib')]
  p=subprocess.run(cmd,text=True,capture_output=True);(d/'compile.log').write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr
  rows.append({'label':label,'command':cmd,'library_sha256':sha(d/'render.dylib')})
 dump(O/'BUILD.json',rows)

def run():
 check();records=json.loads((O/'RECORDS.json').read_text());libs={};arr=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');ints=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
 for label in ['H0','H1']:
  lib=ctypes.CDLL(str(O/'build'/label/'render.dylib'));lib.render_schedule.argtypes=[ctypes.c_int,arr,arr,arr,ctypes.c_int,ints,arr,ctypes.c_int,ctypes.c_double];lib.render_schedule.restype=ctypes.c_int;libs[label]=lib
 rows=[]
 for i,r in enumerate(records):
  sr,x=wavfile.read(r['input']);rr,ref=wavfile.read(r['reference']);assert sr==rr==r['rate'] and x.shape==ref.shape;x=np.ascontiguousarray(x,np.float32)
  case=r['case'];initial=np.array([case['parameters'][k] for k in KEYS],np.float32);cur=initial.copy();frames=[];values=[]
  for e in case.get('events',[]):
   for k,v in e['parameters'].items():cur[KEYS.index(k)]=v
   frames.append(e['frame']);values.extend(cur)
  frames=np.array(frames,np.int32);values=np.array(values,np.float32);out={};metrics={};hashes={};cache=None
  for label in ['H0','H1']:
   y=np.empty_like(x);status=libs[label].render_schedule(len(x),x,y,initial,len(frames),frames,values,r['block'],float(sr));assert status==0 and np.isfinite(y).all()
   if label=='H0' and r.get('golden'):assert y.tobytes()==np.load(r['golden'],allow_pickle=False).tobytes(),r['id'];cache=True
   dest=O/'audio'/label;dest.mkdir(parents=True,exist_ok=True);np.save(dest/f'{i:03d}.npy',y);out[label]=y;metrics[label]=metric(y,ref);hashes[label]=hashlib.sha256(y.tobytes()).hexdigest()
  rows.append({'index':i,'id':r['id'],'cohort':r['cohort'],'rate':sr,'frames':len(x),'silence':not bool(np.any(x)),'metrics':metrics,'hashes':hashes,'baseline_cache_exact':cache,'candidate_vs_baseline':metric(out['H1'],out['H0']),'rms_regression':metrics['H1']['rms_FS']>metrics['H0']['rms_FS'],'peak_regression':metrics['H1']['max_FS']>metrics['H0']['max_FS'],'pass_loss':metrics['H0']['pass_1e_6'] and not metrics['H1']['pass_1e_6']})
  if i%20==0:print(i,r['id'],flush=True)
 check();dump(O/'RESULTS.json',{'rows':rows,'all_finite':True,'all114_H0_cache_words_exact':sum(r['baseline_cache_exact'] is True for r in rows)==114})
 summaries=[]
 for cohort in sorted({r['cohort'] for r in rows}):
  for rate in sorted({r['rate'] for r in rows if r['cohort']==cohort}):
   rs=[r for r in rows if r['cohort']==cohort and r['rate']==rate];summaries.append({'cohort':cohort,'rate':rate,'records':len(rs),'models':{l:{'mean_rms_FS':float(np.mean([r['metrics'][l]['rms_FS'] for r in rs])),'worst_max_FS':max(r['metrics'][l]['max_FS'] for r in rs),'passes_1e_6':sum(r['metrics'][l]['pass_1e_6'] for r in rs)} for l in ['H0','H1']}})
 reg=[r['id'] for r in rows if r['rms_regression'] or r['peak_regression'] or r['pass_loss']]
 summary={'decision':'REJECT_STRICT_NONREGRESSION_GATE' if reg else 'NO_REGRESSION_REQUIRES_IMPROVEMENT_CHECK','records':len(rows),'cache_exact':sum(r['baseline_cache_exact'] is True for r in rows),'changed_records':sum(not r['candidate_vs_baseline']['exact'] for r in rows),'rms_improved':sum(r['metrics']['H1']['rms_FS']<r['metrics']['H0']['rms_FS'] for r in rows),'rms_regressed':sum(r['rms_regression'] for r in rows),'peak_regressed':sum(r['peak_regression'] for r in rows),'pass_losses':sum(r['pass_loss'] for r in rows),'regressed_ids':reg,'summary':summaries}
 dump(O/'SUMMARY.json',summary);dump(O/'AUDIO-INDEX.json',[{'index':r['index'],'id':r['id'],'H0':f"audio/H0/{r['index']:03d}.npy",'H1':f"audio/H1/{r['index']:03d}.npy",'record_index':r['index']} for r in rows]);print(json.dumps(summary,indent=2))
if __name__=='__main__':{'prepare':prepare,'build':build,'run':run}[sys.argv[1]]()
