#!/usr/bin/env python3
"""Bounded owned-DSP precision experiment on existing black-box audio."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
import json,hashlib,subprocess,difflib,ctypes
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy.io import wavfile

OUT=Path(__file__).resolve().parent
ROOT=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc')
CANON=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
SDK=ROOT.parent/'mpc-plugin-builder-sdk/framework'
sys.path.insert(0,str(ROOT/'tools'))
import validate_idle_gate_regression_v5 as api

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):Path(p).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def metric(a,b):
 e=a.astype(np.float64)-b.astype(np.float64)
 return dict(max_abs_error=float(np.max(abs(e))),rmse=float(np.sqrt(np.mean(e*e))),passes_1e_minus6=bool(np.max(abs(e))<=1e-6),exact=a.tobytes()==b.tobytes())

helper='''// General continuous-ratio precision hypothesis; no fitted constants.
static double continuousReduction(double ratio) {
    const double x=std::min(ratio,double(std::numeric_limits<float>::max()));
    float lo=static_cast<float>(x);
    if(double(lo)>x)lo=std::nextafter(lo,-std::numeric_limits<float>::infinity());
    const float hi=std::nextafter(lo,std::numeric_limits<float>::infinity());
    const double a=fatstackMath::pow(lo,-.9f),b=fatstackMath::pow(hi,-.9f);
    if(!std::isfinite(hi))return a;
    const double fraction=(x-double(lo))/(double(hi)-double(lo));
    return std::fma(fraction,b-a,a);
}

'''

def records():
 rows=[]
 d8=ROOT/'measurements/refinement-v8-2026-12-15/dynamics-isolation'
 for c in json.loads((d8/'plan-fatstack.json').read_text())['cases']:
  for probe in ['strong_right_key','weak_uncompressed']:
   rows.append(dict(id='v8/'+c['name']+'/'+probe,cohort='v8_C0_dynamics',rate=96000,block=1,case=c,input=str(d8/'input-96000'/(probe+'.wav')),reference=str(d8/'renders/reference/b1'/c['name']/(probe+'.wav'))))
 d11=ROOT/'measurements/refinement-v11-2026-12-15/current209-positiveF'
 for j in json.loads((d11/'JOBS.json').read_text())['jobs']:
  initial=dict(zip(['Output','Fatness','Color','Gain'],j['initial_normalized_Output_Fatness_Color_Gain']))
  events=[dict(frame=e['frame'],parameters=dict(zip(['Output','Fatness','Color','Gain'],e['normalized']))) for e in j['events']]
  rows.append(dict(id='v11/'+j['key'],cohort='v11_C0_mantissas',rate=j['rate'],block=j['block'],case=dict(name=j['case'],parameters=initial,events=events),input=j['input'],reference=j['reference'],golden=str(d11/'renders/baseline'/(j['key']+'.wav'))))
 for r in json.loads((ROOT/'measurements/refinement-v8-2026-12-15/stage-rounding/DATASETS.json').read_text())['records']:
  if r['cohort']=='v7ref84':
   # v7 used -24..24 dB; accepted H2 exposes -36..36 dB.
   # Preserve each declared physical Gain target and automation value.
   c=json.loads(json.dumps(r['case']))
   for mapping in [c['parameters']]+[e['parameters'] for e in c.get('events',[])]:
    if 'Gain' in mapping:mapping['Gain']=.5+(mapping['Gain']-.5)*(2./3.)
   rows.append(dict(r,id='broad/'+r['id'],cohort='v7_broad84',case=c,golden=None,control_adaptation='Gain normalized .5+(v7-.5)*2/3 preserves old physical dB targets; rounding consequences retained.'))
 return rows

def main():
 source=CANON/'plugins/Fatstack/src/Fatstack.cpp'
 baseline=source.read_text();assert sha(source)=='677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6'
 needle='fatstackMath::pow(static_cast<float>(std::min(ratio,double(std::numeric_limits<float>::max()))),-.9f)'
 assert baseline.count(needle)==1
 candidate=baseline.replace('class Fatstack : public mpc::Plugin {',helper+'class Fatstack : public mpc::Plugin {').replace(needle,'continuousReduction(ratio)')
 (OUT/'H0.cpp').write_text(baseline);(OUT/'H1.cpp').write_text(candidate)
 (OUT/'H1.patch').write_text(''.join(difflib.unified_diff(baseline.splitlines(True),candidate.splitlines(True),fromfile='H2 accepted',tofile='continuous-ratio H1')))
 rows=records();dump(OUT/'RECORDS.json',rows)
 before={str(source):sha(source),str(CANON/'plugins/Fatstack/src/FastApproxMath.h'):sha(CANON/'plugins/Fatstack/src/FastApproxMath.h')}
 for r in rows:
  for k in ['input','reference','golden']:
   if r.get(k):before[r[k]]=sha(r[k])
 dump(OUT/'FROZEN-BEFORE.json',dict(hypothesis='Preserve double ratio information through linear interpolation between neighboring public-fastpow Float32 abscissae. All detector states, threshold, clocks, constants, audio rounding and controls unchanged.',selection_only=True,new_reference_audio=False,source_sha256=sha(source),candidate_sha256=sha(OUT/'H1.cpp'),files=before,gate='Require every complete-record peak/RMS nonregression; require improved aggregate error in both targeted corpora. Broad screen descriptive and cannot override a targeted regression. No production promotion.'))
 renderers={}
 for label in ['H0','H1']:
  d=OUT/label;d.mkdir(exist_ok=True)
  (d/'model.cpp').write_bytes((OUT/(label+'.cpp')).read_bytes());(d/'bridge.cpp').write_text(api.BRIDGE)
  (d/'FastApproxMath.h').write_bytes((CANON/'plugins/Fatstack/src/FastApproxMath.h').read_bytes())
  cmd=['clang++','-std=c++17','-O3','-fvisibility=hidden','-shared','-dynamiclib','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-I'+str(SDK),str(d/'bridge.cpp'),'-o',str(d/'render.dylib')]
  result=subprocess.run(cmd,capture_output=True,text=True);(d/'compile.log').write_text(result.stdout+result.stderr);assert result.returncode==0,result.stderr
  dump(d/'BUILD.json',dict(command=cmd,source_sha256=sha(d/'model.cpp'),library_sha256=sha(d/'render.dylib')))
  renderers[label]=api.NativeRenderer(d/'render.dylib')
 def one(r):
  rate,x=wavfile.read(r['input']);sr,y=wavfile.read(r['reference']);assert rate==sr==r['rate']
  c=r['case'];z={k:api.render_audio(v,x,rate,r['block'],c['parameters'],c.get('events',[])) for k,v in renderers.items()}
  assert all(np.isfinite(a).all() for a in z.values())
  golden=None
  if r.get('golden'):
   _,g=wavfile.read(r['golden']);golden=metric(z['H0'],g);assert golden['exact'],r['id']
  metrics={k:metric(a,y) for k,a in z.items()}
  # Retain complete native output words, with each file keyed by frozen record index.
  index=next(i for i,t in enumerate(rows) if t['id']==r['id']);p=OUT/'native';p.mkdir(exist_ok=True)
  for label,a in z.items():np.save(p/(f'{index:03d}-{label}.npy'),a)
  return dict(id=r['id'],cohort=r['cohort'],rate=rate,case=c['name'],silence=bool(not np.any(x)),frames=len(x),baseline_golden=golden,metrics=metrics,witness_left={k:metric(a[:,0],y[:,0]) for k,a in z.items()},candidate_vs_baseline=metric(z['H1'],z['H0']),output_sha256={k:hashlib.sha256(a.tobytes()).hexdigest() for k,a in z.items()})
 with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(one,rows))
 dump(OUT/'RESULTS.json',dict(rows=results))
 summary=[]
 for cohort in sorted({r['cohort'] for r in results}):
  for rate in sorted({r['rate'] for r in results if r['cohort']==cohort}):
   rr=[r for r in results if r['cohort']==cohort and r['rate']==rate and not r['silence']]
   s=dict(cohort=cohort,rate=rate,recordings=len(rr),models={k:dict(mean_rmse=float(np.mean([r['metrics'][k]['rmse'] for r in rr])),worst_max=max(r['metrics'][k]['max_abs_error'] for r in rr),passes=sum(r['metrics'][k]['passes_1e_minus6'] for r in rr)) for k in renderers},rms_improved=sum(r['metrics']['H1']['rmse']<r['metrics']['H0']['rmse'] for r in rr),rms_regressed=sum(r['metrics']['H1']['rmse']>r['metrics']['H0']['rmse'] for r in rr),max_regressed=sum(r['metrics']['H1']['max_abs_error']>r['metrics']['H0']['max_abs_error'] for r in rr))
   summary.append(s)
 for p,h in before.items():assert sha(p)==h,p
 decision='REJECT' if any(r['metrics']['H1']['rmse']>r['metrics']['H0']['rmse'] or r['metrics']['H1']['max_abs_error']>r['metrics']['H0']['max_abs_error'] for r in results if r['cohort']!='v7_broad84') else 'RESEARCH_ONLY'
 dump(OUT/'SUMMARY.json',dict(decision=decision,summary=summary,all_baseline_golden_controls_exact=True,baseline_golden_controls=9,frozen_files_unchanged=True))
 print(json.dumps(dict(decision=decision,summary=summary),indent=2))
if __name__=='__main__':main()
