from pathlib import Path
import importlib.util,json,shutil,difflib,ctypes,hashlib,sys
import numpy as np
from scipy.io import wavfile
O=Path(__file__).resolve().parent
P=Path('/Users/cnolet/Documents/New project 2/fatstack-parallel-round2-20261217/main-core')
M=Path('/Users/cnolet/.codex/worktrees/fatstack-twenty-short-wake/fatstack-mpc')
R=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
D=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v9-2026-12-15/gain-audit')
spec=importlib.util.spec_from_file_location('api',P/'run.py');api=importlib.util.module_from_spec(spec);spec.loader.exec_module(api);api.O=O
sha=api.sha;dump=api.dump

def prepare():
 assert not (O/'FROZEN-BEFORE.json').exists()
 base=(M/'plugins/Fatstack/src/Fatstack.cpp').read_text()
 assert sha(M/'plugins/Fatstack/src/Fatstack.cpp')=='c655edd3a7a0c4687ef8408e7b8e6c51e4543b8b76605ec5af94f9e021452be6'
 source=base.replace('#include "FastApproxMath.h"','#include "FastApproxMath.h"\n#include "FloatGainMapping.h"').replace('"Gain", -24.f, 24.f','"Gain", -36.f, 36.f').replace('const double result = param(index).toPlain(normalized);','const double result = index == 3 ? fatstackParameters::gainPlain(normalized) : param(index).toPlain(normalized);')
 assert source!=base
 wrap=(M/'desktop/PluginProcessor.cpp').read_text();w=wrap.replace('#include "mpc_plugin.h"','#include "mpc_plugin.h"\n#include "../plugins/Fatstack/src/FloatGainMapping.h"')
 w=w.replace('class FatstackProcessor final', '''namespace {
juce::NormalisableRange<float> parameterRange(const mpc::Param& p) {
    if (p.id == "gain") return {p.min,p.max,
        [](float,float,float n){ return fatstackParameters::gainPlain(n); },
        [](float,float,float plain){ return fatstackParameters::gainNormalised(plain); }};
    return {p.min,p.max};
}
}
class FatstackProcessor final''').replace('juce::NormalisableRange<float>(p.min, p.max)','parameterRange(p)').replace('            dsp.set(static_cast<int>(i), parameters[i]->get());','            if (i == 3) dsp.setNormalised(3, fatstackParameters::gainNormalised(parameters[i]->get()));\n            else dsp.set(static_cast<int>(i), parameters[i]->get());')
 (O/'PluginProcessor.cpp').write_text(w)
 patch=''.join(difflib.unified_diff(base.splitlines(True),source.splitlines(True),fromfile='a/plugins/Fatstack/src/Fatstack.cpp',tofile='b/plugins/Fatstack/src/Fatstack.cpp'))
 patch+=''.join(difflib.unified_diff(wrap.splitlines(True),w.splitlines(True),fromfile='a/desktop/PluginProcessor.cpp',tofile='b/desktop/PluginProcessor.cpp'))
 mapping=(R/'plugins/Fatstack/src/FloatGainMapping.h').read_text();patch+=''.join(difflib.unified_diff([],mapping.splitlines(True),fromfile='/dev/null',tofile='b/plugins/Fatstack/src/FloatGainMapping.h'))
 (O/'candidate.patch').write_text(patch)
 for label,s in [('H0',base),('H1',source)]:
  folder=O/'build'/label;folder.mkdir(parents=True);(folder/'model.cpp').write_text(s);(O/(label+'.cpp')).write_text(s)
  shutil.copyfile(M/'plugins/Fatstack/src/FastApproxMath.h',folder/'FastApproxMath.h');(folder/'FloatGainMapping.h').write_text(mapping)
  bridge=(P/'build/H0/bridge.cpp').read_text()
  if label=='H1':bridge=bridge.replace('#include "model.cpp"','#include "model.cpp"\n#include "FloatGainMapping.h"').replace('        dsp.set(k, plain);','        if (k == 3) dsp.setNormalised(k, fatstackParameters::gainNormalised(plain));\n        else dsp.set(k, plain);')
  (folder/'bridge.cpp').write_text(bridge)
 shared=O.parent/'shared'
 rows=json.loads((shared/'DATASETS.json').read_text())
 if isinstance(rows,dict): rows=rows['records']
 for i,r in enumerate(rows):
  r['H0_case']=r.get('H0_case',r.get('case'));r['H1_case']=api.convert(r['H0_case'],48,72)
  r['golden']=r.get('golden')
 for job in json.loads((D/'JOBS.json').read_text())['jobs']:
  cases=json.loads(Path(job['fatstack_plan']).read_text())['cases']
  for c in cases:
   rows.append({'id':'v9/'+job['name']+'/'+c['name'],'cohort':'v9_equal_position_'+job['family'],'rate':job['rate'],'block':job['block'],'input':str(Path(job['input'])/'probe.wav'),'reference':str(D/'renders/reference'/job['name']/c['name']/'probe.wav'),'H0_case':c,'H1_case':c,'golden':None})
 dump(O/'RECORDS.json',rows)
 dump(O/'PROTOCOL.json',{'hypothesis':'Only extend Gain to measured +/-36dB and preserve explicit float target through normalized inverse from accepted research. Change only Gain decode, not other float parameters or DSP. One candidate, no fit.','selection':'Known main114 matched physical requested Gain plus v9 gain-audit16 equal normalized position static/endpoints and automation. Existing licensed-reference captures only. All original complete stereo samples scored; no alignment trimming or gain fit.','gates':'Baseline must equal all114 cached main outputs. Full raw max/RMS and every regression reported. Expanded endpoint comparisons separately from matched physical overlap. No automatic promotion: range modifies normalized automation meaning, migration/versioning required.','compatibility':'Old normalized n meant 48*n-24dB; new means 72*n-36dB. Preserve physical old normalized automation via n_new=.5+(n_old-.5)*2/3, subject to float quantization. Plain state values retain nearest representable new target. Host automation requires versioned parameter or explicit migration, unresolved.','scope':'Private native raw and desktop-style adapter build; wrapper source backport present but full JUCE actual-plugin not built.','before_output':True,'prospective_successor_gates':{'baseline_cache':'Every shared141 H0 output word exact against current c655 goldens','neutral':'All unchanged Gain0 controls H0/H1 word exact','overlap_encoding':'decoded physical Gain deviation <=2e-5dB','overlap_reference':'Each full raw peak and RMS H1-H0 <=1e-6FS','expanded':'Expanded +/-36 cohort improves; all hot failures retained'},'prior_gate':'Previous strict any-RMS nonregression gate remains FAILED; this is a distinct prospective practical numeric successor, not reclassification of that study.'})
 files=[Path(__file__),O/'candidate.patch',O/'PluginProcessor.cpp',O/'RECORDS.json',O/'PROTOCOL.json']+list((O/'build').rglob('*.cpp'))+list((O/'build').rglob('*.h'))
 for r in rows:
  files.extend([Path(r['input']),Path(r['reference'])]);
  if r['golden']:files.append(Path(r['golden']))
 dump(O/'FROZEN-BEFORE.json',{'files':{str(p):sha(p) for p in files},'before_build_or_audio':True})

def run():
 api.check();records=json.loads((O/'RECORDS.json').read_text());libs={};arr=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');ints=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
 for label in ['H0','H1']:
  lib=ctypes.CDLL(str(O/'build'/label/'render.dylib'));lib.render_schedule.argtypes=[ctypes.c_int,arr,arr,arr,ctypes.c_int,ints,arr,ctypes.c_int,ctypes.c_double];lib.render_schedule.restype=ctypes.c_int;libs[label]=lib
 outrows=[]
 for i,r in enumerate(records):
  sr,x=wavfile.read(r['input']);rr,ref=wavfile.read(r['reference']);assert sr==rr==r['rate'];x=np.ascontiguousarray(x,np.float32);ys={};metrics={}
  for label in libs:
   c=r[label+'_case'];initial=np.array([c['parameters'][k] for k in api.KEYS],np.float32);cur=initial.copy();frames=[];values=[]
   for e in c.get('events',[]):
    for k,v in e['parameters'].items():cur[api.KEYS.index(k)]=v
    frames.append(e['frame']);values.extend(cur)
   frames=np.array(frames,np.int32);values=np.array(values,np.float32);y=np.empty_like(x)
   assert libs[label].render_schedule(len(x),x,y,initial,len(frames),frames,values,r['block'],float(sr))==0 and np.isfinite(y).all()
   if label=='H0' and r['golden']:assert y.tobytes()==np.load(r['golden'],allow_pickle=False).tobytes(),r['id']
   dest=O/'audio'/label;dest.mkdir(parents=True,exist_ok=True);np.save(dest/f'{i:03d}.npy',y);ys[label]=y;metrics[label]=api.metric(y,ref)
  outrows.append({'id':r['id'],'cohort':r['cohort'],'frames':len(x),'rate':sr,'metrics':metrics,'candidate_vs_baseline':api.metric(ys['H1'],ys['H0']),'max_regression':metrics['H1']['max_FS']>metrics['H0']['max_FS'],'rms_regression':metrics['H1']['rms_FS']>metrics['H0']['rms_FS'],'hashes':{k:hashlib.sha256(v.tobytes()).hexdigest() for k,v in ys.items()}})
 api.check();dump(O/'RESULTS.json',{'rows':outrows,'all_current_cached_main_exact':True,'all_finite':True})
 dump(O/'SUMMARY.json',{'records':len(outrows),'cohorts':{co:{'count':len(rs),'max_regressions':sum(r['max_regression'] for r in rs),'rms_regressions':sum(r['rms_regression'] for r in rs),'exact_preservation':sum(r['candidate_vs_baseline']['exact'] for r in rs),'baseline_pass_1e6':sum(r['metrics']['H0']['pass_1e_6'] for r in rs),'candidate_pass_1e6':sum(r['metrics']['H1']['pass_1e_6'] for r in rs)} for co in sorted({r['cohort'] for r in outrows}) for rs in [[r for r in outrows if r['cohort']==co]]}})
if __name__=='__main__':
 if sys.argv[1]=='prepare':prepare()
 elif sys.argv[1]=='build':api.build()
 elif sys.argv[1]=='run':run()
