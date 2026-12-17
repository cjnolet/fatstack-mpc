from pathlib import Path
import json,hashlib,difflib,shutil,subprocess,ctypes
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy.io import wavfile
O=Path(__file__).resolve().parent;S=O.parent/'shared'
SDK=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v19-2026-12-16/sleep-target-snap/source209')
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
def metric(y,r):
 e=y.astype(np.float64)-r.astype(np.float64)
 return dict(rms_FS=float(np.sqrt(np.mean(e*e))),max_FS=float(np.max(abs(e))),pass_1e_6=bool(np.max(abs(e))<=1e-6),exact=bool(y.tobytes()==r.tobytes()))
baseline=(S/'baseline.cpp').read_text();source=baseline
helper='''float measuredAudioFloat(double value) {
    const double maximum = std::numeric_limits<float>::max();
    return static_cast<float>(std::clamp(value, -maximum, maximum));
}

'''
source=source.replace('struct Tables {',helper+'struct Tables {',1)
a='''            for(int ch=0;ch<2;++ch)for(int n=0;n<count;++n)
                b[ch][n]=limitAwake?tables.limit(a[ch][n]*limiterUnityGain,p[n].knee):a[ch][n];'''
b='''            for(int ch=0;ch<2;++ch)for(int n=0;n<count;++n) {
                if(limitAwake && identifiedHpPair) {
                    const float input=measuredAudioFloat(a[ch][n]);
                    const float driven=measuredAudioFloat(double(input)*static_cast<float>(limiterInputGain));
                    b[ch][n]=static_cast<float>(tables.limit(double(driven)*ceiling,p[n].knee));
                } else {
                    b[ch][n]=limitAwake?tables.limit(a[ch][n]*limiterUnityGain,p[n].knee):a[ch][n];
                }
            }'''
assert source.count(a)==1;source=source.replace(a,b)
assert not (O/'FROZEN-BEFORE.json').exists()
(O/'H0.cpp').write_text(baseline);(O/'H1.cpp').write_text(source)
(O/'H1.patch').write_text(''.join(difflib.unified_diff(baseline.splitlines(True),source.splitlines(True),fromfile='current-main-bebedec7',tofile='limiter-audio-boundaries-only')))
records=json.loads((S/'DATASETS.json').read_text());dump(O/'RECORDS.json',records)
dump(O/'PROTOCOL.json',dict(hypothesis='Isolated H2 limiter AUDIO boundary factorization on current main: identified measured-rate awake limiter Float input, Float(input*limiterInputGain), existing DOUBLE tables.limit(driven*ceiling,knee), Float output. Exact bounded Float saturation helper copied from H2. Fallback unchanged.',unchanged='All double table/scalar internals, knee controls, compressor, earlier stages and parameter encoding unchanged.',selection='All 141 shared known records, including 114 current-main exact cache anchors and 27 matched physical Gain0 C0/Color25/100 benchmark conditions. No unseen validation.',gate='Require exact H0 caches on every provided golden, finite audio, every raw peak/RMS nonregression and no 1e-6 pass loss. At least one improved record. Any regression rejects promotion.',primary='Complete unmodified stereo recordings; no fitting/alignment/normalization/trim. Native source selection only; no product or device changes.'))
files=[Path(__file__),O/'H0.cpp',O/'H1.cpp',O/'H1.patch',O/'RECORDS.json',O/'PROTOCOL.json']
for label in ['H0','H1']:
 d=O/'build'/label;d.mkdir(parents=True);shutil.copyfile(O/(label+'.cpp'),d/'model.cpp')
 for name in ['FastApproxMath.h','bridge.cpp']:shutil.copyfile(S/name,d/name)
 files.extend(p for p in d.iterdir() if p.is_file())
for r in records:
 files += [Path(r['input']),Path(r['reference'])]
 if r.get('golden'):files.append(Path(r['golden']))
for name in ['mpc_plugin.h','mpc_vst2_abi.h','mpc_resources.h']:
 p=SDK/name
 if not p.exists():p=SDK/'framework'/name
 files.append(p)
dump(O/'FROZEN-BEFORE.json',dict(before_build_or_audio=True,baseline_sha256=sha(O/'H0.cpp'),candidate_sha256=sha(O/'H1.cpp'),files={str(p):sha(p) for p in files}))
build=[]
for label in ['H0','H1']:
 d=O/'build'/label
 cmd=['/Library/Developer/CommandLineTools/usr/bin/clang++','-std=c++17','-O3','-fno-fast-math','-ffp-contract=off','-fno-associative-math','-dynamiclib','-nostdinc++','-isysroot','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-I',str(SDK),'-I',str(SDK/'framework'),str(d/'bridge.cpp'),'-o',str(d/'render.dylib')]
 p=subprocess.run(cmd,text=True,capture_output=True);(d/'compile.log').write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr
 build.append(dict(model=label,command=cmd,library_sha256=sha(d/'render.dylib')))
dump(O/'BUILD.json',build)
libs={};arr=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');ints=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
for label in ['H0','H1']:
 lib=ctypes.CDLL(str(O/'build'/label/'render.dylib'));lib.render_schedule.argtypes=[ctypes.c_int,arr,arr,arr,ctypes.c_int,ints,arr,ctypes.c_int,ctypes.c_double];lib.render_schedule.restype=ctypes.c_int;libs[label]=lib
 (O/'audio'/label).mkdir(parents=True)
KEYS=['Output','Fatness','Color','Gain']
def one(pair):
 i,r=pair;sr,x=wavfile.read(r['input']);rr,ref=wavfile.read(r['reference']);assert sr==rr==r['rate'] and x.shape==ref.shape
 x=np.ascontiguousarray(x,np.float32);c=r['case'];initial=np.array([c['parameters'][k] for k in KEYS],np.float32);cur=initial.copy();frames=[];values=[]
 for e in c.get('events',[]):
  for k,v in e['parameters'].items():cur[KEYS.index(k)]=v
  frames.append(e['frame']);values.extend(cur)
 frames=np.array(frames,np.int32);values=np.array(values,np.float32);metrics={};hashes={};out={}
 for label in ['H0','H1']:
  y=np.empty_like(x);status=libs[label].render_schedule(len(x),x,y,initial,len(frames),frames,values,r['block'],float(sr));assert status==0 and np.isfinite(y).all()
  if label=='H0' and r.get('golden'):assert y.tobytes()==np.load(r['golden'],allow_pickle=False).tobytes(),r['id']
  np.save(O/'audio'/label/f'{i:03d}.npy',y);metrics[label]=metric(y,ref);hashes[label]=hashlib.sha256(y.tobytes()).hexdigest();out[label]=y
 row=dict(index=i,id=r['id'],cohort=r['cohort'],rate=sr,frames=len(x),metrics=metrics,hashes=hashes,H0_golden_exact=True if r.get('golden') else None,unchanged=out['H0'].tobytes()==out['H1'].tobytes(),difference=metric(out['H1'],out['H0']))
 row['nonregression']=all(metrics['H1'][k]<=metrics['H0'][k] for k in ['rms_FS','max_FS']) and (not metrics['H0']['pass_1e_6'] or metrics['H1']['pass_1e_6'])
 print(json.dumps(row),flush=True);return row
with ThreadPoolExecutor(max_workers=3) as ex: rows=list(ex.map(one,enumerate(records)))
for p,h in json.loads((O/'FROZEN-BEFORE.json').read_text())['files'].items():assert sha(p)==h,p
dump(O/'RESULTS.json',dict(rows=rows,all_finite=True,all_H0_goldens_exact=True))
summary=dict(decision='REJECT' if any(not r['nonregression'] for r in rows) else 'PROMISING_SELECTION_ONLY',records=len(rows),cache_anchors=sum(r['H0_golden_exact'] is True for r in rows),changed=sum(not r['unchanged'] for r in rows),rms_improved=sum(r['metrics']['H1']['rms_FS']<r['metrics']['H0']['rms_FS'] for r in rows),rms_regressed=sum(r['metrics']['H1']['rms_FS']>r['metrics']['H0']['rms_FS'] for r in rows),peak_regressed=sum(r['metrics']['H1']['max_FS']>r['metrics']['H0']['max_FS'] for r in rows),nonregressions=sum(r['nonregression'] for r in rows),regression_ids=[r['id'] for r in rows if not r['nonregression']],models={label:dict(passes_1e_6=sum(r['metrics'][label]['pass_1e_6'] for r in rows),mean_record_rms=float(np.mean([r['metrics'][label]['rms_FS'] for r in rows])),worst_max=max(r['metrics'][label]['max_FS'] for r in rows)) for label in ['H0','H1']})
dump(O/'SUMMARY.json',summary);print(json.dumps(summary,indent=2),flush=True)
