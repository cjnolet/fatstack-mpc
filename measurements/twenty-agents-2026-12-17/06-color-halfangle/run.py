from pathlib import Path
import ctypes,difflib,hashlib,json,shutil,subprocess,sys
import numpy as np
from scipy.io import wavfile
O=Path(__file__).resolve().parent; S=O.parent/'shared'
SDK=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v19-2026-12-16/sleep-target-snap/source209')
KEYS=['Output','Fatness','Color','Gain']
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,o):p.write_text(json.dumps(o,indent=2,allow_nan=False)+'\n')
def check():
 for p,h in json.loads((O/'FROZEN-BEFORE.json').read_text())['files'].items():assert sha(p)==h,p

def prepare():
 assert not (O/'FROZEN-BEFORE.json').exists()
 source=(S/'baseline.cpp').read_text();assert sha(S/'baseline.cpp')=='bebedec73e662b133d753cf9fd158788d7734a311f5c66e1614b392fe77102dd'
 old='    const double w = 2 * pi * std::min(frequency, rate * .45) / rate, sine = std::sin(w), cosine = std::cos(w);'
 new='''    const double w = 2 * pi * std::min(frequency, rate * .45) / rate;
    const double g = std::tan(w / 2);
    const double gSquared = g * g, denominator = 1 + gSquared;
    const double sine = 2 * g / denominator, cosine = (1 - gSquared) / denominator;'''
 assert source.count(old)==1
 candidate=source.replace(old,new)
 for name,text in [('H0',source),('H1',candidate)]:
  (O/(name+'.cpp')).write_text(text); b=O/'build'/name;b.mkdir(parents=True)
  (b/'model.cpp').write_text(text)
  for f in ['bridge.cpp','FastApproxMath.h']:shutil.copyfile(S/f,b/f)
 (O/'H1.patch').write_text(''.join(difflib.unified_diff(source.splitlines(True),candidate.splitlines(True),fromfile='main bebedec7',tofile='private double Color half-angle trig')))
 shutil.copyfile(S/'DATASETS.json',O/'RECORDS.json')
 dump(O/'PROTOCOL.json',{'hypothesis':'Replace only Color target double std::sin(w)/std::cos(w) with double g=std::tan(w/2), sine=2*g/(1+g*g), cosine=(1-g*g)/(1+g*g). Exact-real equivalent general RBJ trig graph; all inherited amplitude/sinh/normalization/state/interpolation/controls unchanged. No fits.','prior_review':'Read COMMON.md, reference matching policy, prior round2 color-math REPORT.md and source. Prior Float trig rejection is distinct: every new trig and arithmetic node here remains double. Highpass trig untouched.','selection':'All141 shared known records, main114 current source exact caches plus 18 benchmark Color25/100 and9 Color0, physical Gain0 for benchmark. No original Gain+36 six. No unseen claim.','primary':'Complete stereo float arrays; raw unaligned, no normalization, fitted gain, trim, tables or reference extraction.','gates':['All114 freshly compiled H0 cache words exact, before any H1 output.','All output finite.','Every full raw max and RMS nonregression, no lost 1e-6 pass.','All9 benchmark Color25 full raw RMS and max improve at least1%.','Any failure rejects; one candidate only.'],'scope':'Private native compile only; no product, Git, device or installation writes.'})
 files=[Path(__file__),O/'H0.cpp',O/'H1.cpp',O/'H1.patch',O/'PROTOCOL.json',O/'RECORDS.json']+list(p for p in (O/'build').rglob('*') if p.is_file())
 for r in json.loads((O/'RECORDS.json').read_text()):
  files.extend([Path(r['input']),Path(r['reference'])]);files.extend([Path(r['golden'])] if r['golden'] else [])
 for n in ['mpc_plugin.h','mpc_vst2_abi.h','mpc_resources.h']:
  p=SDK/n
  if not p.exists():p=SDK/'framework'/n
  files.append(p)
 dump(O/'FROZEN-BEFORE.json',{'before_build_or_audio':True,'source_sha256':sha(O/'H0.cpp'),'candidate_sha256':sha(O/'H1.cpp'),'files':{str(p):sha(p) for p in files}})

def build():
 check();rows=[]
 for label in ['H0','H1']:
  b=O/'build'/label
  cmd=['/Library/Developer/CommandLineTools/usr/bin/clang++','-std=c++17','-O3','-fno-fast-math','-ffp-contract=off','-fno-associative-math','-dynamiclib','-nostdinc++','-isysroot','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-I',str(SDK),'-I',str(SDK/'framework'),str(b/'bridge.cpp'),'-o',str(b/'render.dylib')]
  p=subprocess.run(cmd,capture_output=True,text=True);(b/'compile.log').write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr
  rows.append({'model':label,'command':cmd,'library_sha256':sha(b/'render.dylib')})
 dump(O/'BUILD.json',rows)
def metric(y,r):
 e=y.astype(np.float64)-r.astype(np.float64)
 return {'rms_FS':float(np.sqrt(np.mean(e*e))),'max_FS':float(np.max(abs(e))),'pass_1e_6':bool(np.max(abs(e))<=1e-6)}
def run():
 check();records=json.loads((O/'RECORDS.json').read_text());rows=[{'index':i,'id':r['id'],'cohort':r['cohort'],'rate':r['rate'],'metrics':{},'outputs':{}} for i,r in enumerate(records)]
 arr=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');ints=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
 parity=0;words=0
 for model in ['H0','H1']:
  lib=ctypes.CDLL(str(O/'build'/model/'render.dylib'));lib.render_schedule.argtypes=[ctypes.c_int,arr,arr,arr,ctypes.c_int,ints,arr,ctypes.c_int,ctypes.c_double];lib.render_schedule.restype=ctypes.c_int
  dest=O/'audio'/model;dest.mkdir(parents=True,exist_ok=True)
  for i,r in enumerate(records):
   sr,x=wavfile.read(r['input']);rr,ref=wavfile.read(r['reference']);assert sr==rr==r['rate'] and x.shape==ref.shape
   x=np.ascontiguousarray(x,np.float32);y=np.empty_like(x);c=r['case'];initial=np.array([c['parameters'][k] for k in KEYS],np.float32);current=initial.copy();frames=[];values=[]
   for e in c.get('events',[]):
    for k,v in e['parameters'].items():current[KEYS.index(k)]=v
    frames.append(e['frame']);values.extend(current)
   frames=np.array(frames,np.int32);values=np.array(values,np.float32)
   assert lib.render_schedule(len(x),x,y,initial,len(frames),frames,values,r['block'],float(sr))==0
   assert np.isfinite(y).all()
   if model=='H0' and r['golden']:
    assert y.tobytes()==np.load(r['golden'],allow_pickle=False).tobytes(),r['id'];parity+=1;words+=y.size
   p=dest/f'{i:03d}.npy';np.save(p,y)
   rows[i]['frames']=len(x);rows[i]['metrics'][model]=metric(y,ref);rows[i]['outputs'][model]={'path':str(p),'file_sha256':sha(p),'raw_sha256':hashlib.sha256(y.tobytes()).hexdigest()}
   if model=='H1':rows[i]['H1_H0_words_exact']=bool(y.tobytes()==np.load(O/'audio/H0'/f'{i:03d}.npy',allow_pickle=False).tobytes())
  if model=='H0':
   assert parity==114;dump(O/'BASELINE-PARITY.json',{'exact_cache_records':parity,'exact_channel_words':words,'before_any_candidate_audio':True})
 for row,r in zip(rows,records):
  b=row['metrics']['H0'];c=row['metrics']['H1'];row['nonregression_gate']=all(c[k]<=b[k] for k in ['rms_FS','max_FS']) and (not b['pass_1e_6'] or c['pass_1e_6'])
  row['target']=r['cohort']=='benchmark27' and r['case']['parameters']['Color']==.25
  row['target_gate']=not row['target'] or all(c[k]<=.99*b[k] for k in ['rms_FS','max_FS'])
  row['rms_change_FS']=c['rms_FS']-b['rms_FS'];row['max_change_FS']=c['max_FS']-b['max_FS']
 check();dump(O/'RESULTS.json',{'all_finite':True,'all114_H0_cache_words_exact':True,'selection_only':True,'rows':rows})
 summary={'decision':'PROMISING_SELECTION_ONLY' if all(r['nonregression_gate'] and r['target_gate'] for r in rows) else 'REJECT_NO_PROMOTION','records':len(rows),'all114_H0_cache_words_exact':True,'all_finite':True,'unchanged_records':sum(r['H1_H0_words_exact'] for r in rows),'rms_regressions':sum(r['rms_change_FS']>0 for r in rows),'max_regressions':sum(r['max_change_FS']>0 for r in rows),'rms_improved':sum(r['rms_change_FS']<0 for r in rows),'max_improved':sum(r['max_change_FS']<0 for r in rows),'target_passes':sum(r['target'] and r['target_gate'] for r in rows),'targets':sum(r['target'] for r in rows),'models':{m:{'passes_1e_6':sum(r['metrics'][m]['pass_1e_6'] for r in rows),'mean_record_rms_FS':float(np.mean([r['metrics'][m]['rms_FS'] for r in rows])),'worst_max_FS':max(r['metrics'][m]['max_FS'] for r in rows)} for m in ['H0','H1']},'regression_indices':[r['index'] for r in rows if not r['nonregression_gate']]}
 dump(O/'SUMMARY.json',summary);print(json.dumps(summary,indent=2))
if __name__=='__main__':{'prepare':prepare,'build':build,'run':run}[sys.argv[1]]()
