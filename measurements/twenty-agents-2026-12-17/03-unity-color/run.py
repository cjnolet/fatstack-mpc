from pathlib import Path
import ctypes,difflib,hashlib,importlib.util,json,shutil,sys
import numpy as np
from scipy.io import wavfile
O=Path(__file__).resolve().parent
P=Path('/Users/cnolet/Documents/New project 2/fatstack-parallel-round2-20261217/main-core/minimal-wake')
spec=importlib.util.spec_from_file_location('api',P.parent/'run.py');api=importlib.util.module_from_spec(spec);spec.loader.exec_module(api);api.O=O
sha=api.sha;dump=api.dump

def prepare():
 assert not (O/'FROZEN-BEFORE.json').exists()
 baseline=(P/'H1.cpp').read_text()
 assert sha(P/'H1.cpp')=='bebedec73e662b133d753cf9fd158788d7734a311f5c66e1614b392fe77102dd'
 helper='''    // Preserve the exact identity subspace without generating a numerical tail.
    // Unequal audio state may contain a real tail and uses the original kernel.
    double processUnityAware(double x) {
        if(c.b0==1. && c.b1==c.a1 && c.b2==c.a2 && x1==y1 && x2==y2) {
            x2=y2=x1;x1=y1=x;
            return x;
        }
        return process(x);
    }
'''
 anchor='};\nCoefficients highpass';assert baseline.count(anchor)==1
 source=baseline.replace(anchor,helper+anchor)
 old='                        :filters[ch][stage].process(a[ch][n]);'
 new='''                        :(stage==2 && identifiedHpPair)
                            ?filters[ch][stage].processUnityAware(a[ch][n])
                            :filters[ch][stage].process(a[ch][n]);'''
 assert source.count(old)==1;source=source.replace(old,new)
 for label,src in [('H0',baseline),('H1',source)]:
  (O/(label+'.cpp')).write_text(src);f=O/'build'/label;f.mkdir(parents=True);(f/'model.cpp').write_text(src)
  for n in ['bridge.cpp','FastApproxMath.h']:shutil.copyfile(P/'build/H1'/n,f/n)
 (O/'H1.patch').write_text(''.join(difflib.unified_diff(baseline.splitlines(True),source.splitlines(True),fromfile='current-main',tofile='color-exact-unity')))
 rows=json.loads((P/'RECORDS.json').read_text())
 for i,r in enumerate(rows):r['H1_case']=r['H0_case'];r['golden']=None;r['baseline_cache']=str(P/'audio/H1'/f'{i:03d}.npy')
 dump(O/'RECORDS.json',rows)
 dump(O/'PROTOCOL.json',{'hypothesis':'Port only H2 exact-unity-subspace Biquad helper; route Color only at measured identifiedHpPair rates. Exact neutral coefficients and matched x/y state emit x and shift matched states, otherwise inherited double kernel.','selection':'114 known main-core records: broad84, neutral static18, automation4, neutral prefixes8; includes return-to-neutral events already present. No new/unseen validation claim.','frozen_gate':'All114 baseline complete words must equal minimal-wake/H1 cache. All finite. Complete raw peak and RMS nonregression and no 1e-6 pass loss on every record, and at least one strict improvement required to be promising. Otherwise reject or no benefit.','primary':'Complete stereo recordings, no trimming/alignment/fitted gains. Full outputs, per-record raw RMS/max/pass and all regressions retained.','unchanged':'Targets, coefficients, scheduler, highpass, audio rounding, detector, dynamics, Gain range, stage gates, idle semantics unchanged.'})
 files=[Path(__file__),O/'H0.cpp',O/'H1.cpp',O/'H1.patch',O/'RECORDS.json',O/'PROTOCOL.json']+list((O/'build').rglob('*.cpp'))+list((O/'build').rglob('*.h'))
 for r in rows:files += [Path(r[k]) for k in ['input','reference','baseline_cache']]
 dump(O/'FROZEN-BEFORE.json',{'files':{str(p):sha(p) for p in files},'before_build_or_audio':True})

def run():
 api.check();rows=json.loads((O/'RECORDS.json').read_text());libs={};arr=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');inte=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
 for label in ['H0','H1']:
  lib=ctypes.CDLL(str(O/'build'/label/'render.dylib'));lib.render_schedule.argtypes=[ctypes.c_int,arr,arr,arr,ctypes.c_int,inte,arr,ctypes.c_int,ctypes.c_double];lib.render_schedule.restype=ctypes.c_int;libs[label]=lib
 results=[]
 for i,r in enumerate(rows):
  rate,x=wavfile.read(r['input']);rs,ref=wavfile.read(r['reference']);assert rate==rs==r['rate'];x=np.ascontiguousarray(x,np.float32)
  c=r['H0_case'];initial=np.array([c['parameters'][k] for k in api.KEYS],np.float32);cur=initial.copy();frames=[];values=[]
  for e in c.get('events',[]):
   for k,v in e['parameters'].items():cur[api.KEYS.index(k)]=v
   frames.append(e['frame']);values.extend(cur)
  frames=np.array(frames,np.int32);values=np.array(values,np.float32);outs={};metrics={}
  for label in ['H0','H1']:
   y=np.empty_like(x);assert libs[label].render_schedule(len(x),x,y,initial,len(frames),frames,values,r['block'],float(rate))==0;assert np.isfinite(y).all()
   if label=='H0':assert y.tobytes()==np.load(r['baseline_cache']).tobytes(),r['id']
   dest=O/'audio'/label;dest.mkdir(parents=True,exist_ok=True);np.save(dest/f'{i:03d}.npy',y);outs[label]=y;metrics[label]=api.metric(y,ref)
  results.append({'index':i,'id':r['id'],'cohort':r['cohort'],'rate':rate,'frames':len(x),'silence':not bool(np.any(x)),'metrics':metrics,'candidate_vs_baseline':api.metric(outs['H1'],outs['H0']),'baseline_cache_exact':True})
 api.check();dump(O/'RESULTS.json',{'rows':results,'all_finite':True,'all_baseline_cache_words_exact':True})
 reg=[r for r in results if any(r['metrics']['H1'][k]>r['metrics']['H0'][k] for k in ['rms_FS','max_FS'])];imp=[r for r in results if any(r['metrics']['H1'][k]<r['metrics']['H0'][k] for k in ['rms_FS','max_FS'])]
 summary={'records':len(results),'decision':'REJECT_REGRESSIONS' if reg else 'PROMISING_KNOWN_SELECTION_ONLY' if imp else 'NO_MEASURED_BENEFIT','baseline_cache_exact':len(results),'changed_records':[r['id'] for r in results if not r['candidate_vs_baseline']['exact']],'improved_ids':[r['id'] for r in imp],'all_regressions':reg,'models':{label:{'mean_record_rms_FS':float(np.mean([r['metrics'][label]['rms_FS'] for r in results])),'worst_max_FS':max(r['metrics'][label]['max_FS'] for r in results),'passes_1e_6':sum(r['metrics'][label]['pass_1e_6'] for r in results),'exact_records':sum(r['metrics'][label]['exact'] for r in results)} for label in ['H0','H1']}}
 dump(O/'SUMMARY.json',summary);print(json.dumps(summary,indent=2))
if __name__=='__main__':{'prepare':prepare,'build':api.build,'run':run}[sys.argv[1]]()
