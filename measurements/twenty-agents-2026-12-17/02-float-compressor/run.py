from pathlib import Path
import ctypes,difflib,hashlib,importlib.util,json,shutil,sys,time
import numpy as np
from scipy.io import wavfile
O=Path(__file__).resolve().parent
P=Path('/Users/cnolet/Documents/New project 2/fatstack-parallel-round2-20261217/main-core')
G=P/'minimal-wake'
MAIN=Path('/Users/cnolet/.codex/worktrees/fatstack-idle-wake-round2/fatstack-mpc/plugins/Fatstack/src')
spec=importlib.util.spec_from_file_location('api',P/'run.py');api=importlib.util.module_from_spec(spec);spec.loader.exec_module(api);api.O=O
sha=api.sha;dump=api.dump

def prepare():
 assert not (O/'FROZEN-BEFORE.json').exists()
 baseline=(MAIN/'Fatstack.cpp').read_text();assert sha(MAIN/'Fatstack.cpp')=='bebedec73e662b133d753cf9fd158788d7734a311f5c66e1614b392fe77102dd'
 old='''                for(int ch=0;ch<2;++ch)
                    b[ch][n]=compAwake?a[ch][n]*linear*reduction*p[n].fatGain/limiterUnityGain:a[ch][n];'''
 new='''                for(int ch=0;ch<2;++ch) {
                    if(compAwake && identifiedHpPair) {
                        const float input=static_cast<float>(a[ch][n]);
                        const float reduced=static_cast<float>(double(input)*static_cast<float>(reduction));
                        b[ch][n]=static_cast<float>(double(reduced)*static_cast<float>(p[n].rawMakeup));
                    } else {
                        b[ch][n]=compAwake?a[ch][n]*linear*reduction*p[n].fatGain/limiterUnityGain:a[ch][n];
                    }
                }'''
 assert baseline.count(old)==1
 candidate=baseline.replace(old,new)
 for label,src in [('H0',baseline),('H1',candidate)]:
  (O/(label+'.cpp')).write_text(src);folder=O/'build'/label;folder.mkdir(parents=True);(folder/'model.cpp').write_text(src)
  shutil.copyfile(MAIN/'FastApproxMath.h',folder/'FastApproxMath.h');shutil.copyfile(P/'build/H0/bridge.cpp',folder/'bridge.cpp')
 (O/'H1.patch').write_text(''.join(difflib.unified_diff(baseline.splitlines(True),candidate.splitlines(True),fromfile='current-main',tofile='private-float-compressor')))
 records=json.loads((G/'RECORDS.json').read_text())
 for i,r in enumerate(records):r['H0_case']=r['H1_case'];r['golden']=None;r['baseline_golden']=str(G/'audio/H1'/f'{i:03d}.npy')
 dump(O/'RECORDS.json',records)
 dump(O/'PROTOCOL.json',{'candidate':'One isolated supported-rate compressor audio path: Float32 input word, Float32 reduction multiply, Float32 raw makeup multiply. Same identifiedHpPair guard as H2; detector, envelope, control, parameter mapping, filters, limiter untouched. Finite ordinary inputs avoid float overflow; full outputs must be finite.','selection':'114 existing known matching-input records; source-main-compatible H1_case physical Gain mapping from prior minimal-wake study. No new unseen claims.','gates':'H0 must equal all114 current-main goldens word-exact. All outputs finite. Every complete record raw stereo RMS and peak must not regress and numeric 1e-6 pass count must not fall; any regression rejects promotion.','primary':'Complete raw recordings without gain fitting, alignment, trim or normalization. All regressions and arrays retained.','scope':'Private native actual-source bounded selection; no product/Git/device/install changes, no proprietary inspection or sealed data.'})
 files=[Path(__file__),P/'run.py',O/'H0.cpp',O/'H1.cpp',O/'H1.patch',O/'RECORDS.json',O/'PROTOCOL.json']+[p for p in (O/'build').rglob('*') if p.is_file()]
 for r in records:files += [Path(r['input']),Path(r['reference']),Path(r['baseline_golden'])]
 dump(O/'FROZEN-BEFORE.json',{'before_build_or_audio':True,'baseline_sha256':sha(O/'H0.cpp'),'candidate_sha256':sha(O/'H1.cpp'),'files':{str(p):sha(p) for p in files}})

def run():
 api.check();records=json.loads((O/'RECORDS.json').read_text());arr=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');ints=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS');libs={}
 for label in ['H0','H1']:
  lib=ctypes.CDLL(str(O/'build'/label/'render.dylib'));lib.render_schedule.argtypes=[ctypes.c_int,arr,arr,arr,ctypes.c_int,ints,arr,ctypes.c_int,ctypes.c_double];lib.render_schedule.restype=ctypes.c_int;libs[label]=lib
 rows=[]
 for i,r in enumerate(records):
  sr,x=wavfile.read(r['input']);rr,ref=wavfile.read(r['reference']);assert sr==rr==r['rate'];x=np.ascontiguousarray(x,np.float32);out={};met={};hashes={};c=r['H0_case'];initial=np.array([c['parameters'][k] for k in api.KEYS],np.float32);cur=initial.copy();frames=[];values=[]
  for e in c.get('events',[]):
   for k,v in e['parameters'].items():cur[api.KEYS.index(k)]=v
   frames.append(e['frame']);values.extend(cur)
  frames=np.array(frames,np.int32);values=np.array(values,np.float32)
  for label in ['H0','H1']:
   y=np.empty_like(x);status=libs[label].render_schedule(len(x),x,y,initial,len(frames),frames,values,r['block'],float(sr));assert status==0 and np.isfinite(y).all()
   if label=='H0':assert y.tobytes()==np.load(r['baseline_golden'],allow_pickle=False).tobytes(),r['id']
   dest=O/'audio'/label;dest.mkdir(parents=True,exist_ok=True);np.save(dest/f'{i:03d}.npy',y);out[label]=y;met[label]=api.metric(y,ref);hashes[label]=hashlib.sha256(y.tobytes()).hexdigest()
  rows.append({'index':i,'id':r['id'],'cohort':r['cohort'],'rate':sr,'frames':len(x),'silence':not bool(np.any(x)),'metrics':met,'hashes':hashes,'baseline_golden_exact':True,'candidate_vs_baseline':api.metric(out['H1'],out['H0']),'rms_regressed':met['H1']['rms_FS']>met['H0']['rms_FS'],'peak_regressed':met['H1']['max_FS']>met['H0']['max_FS']})
 api.check();dump(O/'RESULTS.json',{'rows':rows,'all114_baseline_goldens_exact':True,'all_finite':True})
 regress=[r for r in rows if r['rms_regressed'] or r['peak_regressed']];summary={'decision':'REJECT_STRICT_SELECTION_GATE' if regress else 'PROMISING_SELECTION_ONLY','records':len(rows),'baseline_goldens_exact':len(rows),'unchanged':sum(r['candidate_vs_baseline']['exact'] for r in rows),'rms_improved':sum(r['metrics']['H1']['rms_FS']<r['metrics']['H0']['rms_FS'] for r in rows),'rms_regressed':sum(r['rms_regressed'] for r in rows),'peak_regressed':sum(r['peak_regressed'] for r in rows),'passes_1e_6':{label:sum(r['metrics'][label]['pass_1e_6'] for r in rows) for label in ['H0','H1']},'regressions':[{'id':r['id'],'metrics':r['metrics']} for r in regress],'cohorts':{cohort:{'records':len(rs),'mean_rms':{label:float(np.mean([r['metrics'][label]['rms_FS'] for r in rs])) for label in ['H0','H1']},'rms_regressed':sum(r['rms_regressed'] for r in rs),'peak_regressed':sum(r['peak_regressed'] for r in rs)} for cohort in sorted({r['cohort'] for r in rows}) for rs in [[r for r in rows if r['cohort']==cohort]]}}
 dump(O/'SUMMARY.json',summary);print(json.dumps(summary,indent=2))
if __name__=='__main__':{'prepare':prepare,'build':api.build,'run':run}[sys.argv[1]]()
