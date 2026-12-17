#!/usr/bin/env python3
"""One frozen Float reciprocal threshold evaluation experiment; existing audio only."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
import json,hashlib,subprocess,difflib,importlib.util
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy.io import wavfile
OUT=Path(__file__).resolve().parent
ROOT=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc')
CANON=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
PRIOR=Path('/Users/cnolet/Documents/New project 2/fatstack-parallel-20261217/dynamics-precision')
SDK=ROOT.parent/'mpc-plugin-builder-sdk/framework'
sys.path.insert(0,str(ROOT/'tools'))
import validate_idle_gate_regression_v5 as api

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):Path(p).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def metric(a,b):
 e=a.astype(np.float64)-b.astype(np.float64)
 return dict(max_abs_error=float(np.max(abs(e))),rmse=float(np.sqrt(np.mean(e*e))),passes_1e_minus6=bool(np.max(abs(e))<=1e-6),exact=a.tobytes()==b.tobytes())

def prepare():
 assert not (OUT/'FROZEN-BEFORE.json').exists()
 source=CANON/'plugins/Fatstack/src/Fatstack.cpp'
 baseline=source.read_text();assert sha(source)=='677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6'
 old='const double ratio=envelope/(p[n].threshold*detectorNormalization);'
 new='''// Private hypothesis: Float32 reciprocal target evaluation before Double ratio.
                const float inverseThreshold=1.f/p[n].threshold;
                const double ratio=(envelope*double(inverseThreshold))/detectorNormalization;'''
 assert baseline.count(old)==1
 candidate=baseline.replace(old,new)
 (OUT/'H0.cpp').write_text(baseline);(OUT/'H1.cpp').write_text(candidate)
 (OUT/'H1.patch').write_text(''.join(difflib.unified_diff(baseline.splitlines(True),candidate.splitlines(True),fromfile='accepted H2',tofile='Float reciprocal threshold H1')))
 rows=json.loads((PRIOR/'RECORDS.json').read_text());assert len(rows)==107
 dump(OUT/'RECORDS.json',rows)
 protocol=dict(hypothesis='Materialize the reciprocal of the already smoothed Float32 threshold as one Float32 division, then multiply the Double envelope and divide by unchanged P-squared normalization. Detector states, smoothing, mathematical threshold law, Float sample graph, fastpow and all constants unchanged.',basis='A Float reciprocal coefficient is a conventional general gain-control realization; positive-F rounding can differ from dividing by a Double product. This is not a recovered reference implementation. F0/threshold1 is an exact mathematical negative control.',prior_review=['V8 reduction-first graph already constrained and preserved.','V10 rejected detector-input rounding, standard-log/pow substitutions, Float envelope and clock variants; none of these is changed.','First-round continuous-ratio interpolation rejected; no interpolation is used.','Bounded source search of V8/V10/V11 did not find this exact threshold-reciprocal source change.'],selection='107 previously used records:14 V8 C0 dynamics,9 V11 independent mantissa witnesses,84 V7 broad including18 silence. V7 Gain positions already adapted to equal physical dB under accepted H2 range. Known selection/regression only.',gate='All native H0 records must reproduce prior-round H0 outputs exactly. All candidate outputs finite. Require no strict complete RMS or peak regression on any non-silence record, no lost 1e-6 pass, and >1% mean RMS reduction in at least one targeted C0 cohort to call promising. Otherwise reject. No product acceptance from this screen.',primary='Every original stereo frame, no alignment, trimming, fitted gain or normalization. All regressions retained.',scope='One fixed source, no output-driven variants, no reserved material or new reference acquisition.')
 dump(OUT/'PROTOCOL.json',protocol)
 before={str(p):sha(p) for p in [source,CANON/'plugins/Fatstack/src/FastApproxMath.h',Path(__file__),OUT/'H0.cpp',OUT/'H1.cpp',OUT/'H1.patch',OUT/'RECORDS.json',OUT/'PROTOCOL.json',PRIOR/'RECORDS.json',Path(api.__file__)]}
 for i,r in enumerate(rows):
  for k in ['input','reference','golden']:
   if r.get(k):before[r[k]]=sha(r[k])
  before[str(PRIOR/'native'/f'{i:03d}-H0.npy')]=sha(PRIOR/'native'/f'{i:03d}-H0.npy')
 for p in SDK.glob('*.h'):before[str(p)]=sha(p)
 dump(OUT/'FROZEN-BEFORE.json',dict(before_build_or_native_output=True,files=before,source_sha256=sha(source),candidate_sha256=sha(OUT/'H1.cpp')))

def check():
 for p,h in json.loads((OUT/'FROZEN-BEFORE.json').read_text())['files'].items():assert sha(p)==h,p

def run():
 check(); rows=json.loads((OUT/'RECORDS.json').read_text());renderers={}
 for label in ['H0','H1']:
  d=OUT/label;d.mkdir(exist_ok=True)
  (d/'model.cpp').write_bytes((OUT/(label+'.cpp')).read_bytes());(d/'bridge.cpp').write_text(api.BRIDGE)
  (d/'FastApproxMath.h').write_bytes((CANON/'plugins/Fatstack/src/FastApproxMath.h').read_bytes())
  cmd=['/Library/Developer/CommandLineTools/usr/bin/clang++','-std=c++17','-O3','-fno-fast-math','-ffp-contract=off','-fno-associative-math','-fvisibility=hidden','-shared','-dynamiclib','-nostdinc++','-isysroot','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-I'+str(SDK),str(d/'bridge.cpp'),'-o',str(d/'render.dylib')]
  result=subprocess.run(cmd,capture_output=True,text=True);(d/'compile.log').write_text(result.stdout+result.stderr);assert result.returncode==0,result.stderr
  dump(d/'BUILD.json',dict(command=cmd,source_sha256=sha(d/'model.cpp'),library_sha256=sha(d/'render.dylib')))
  renderers[label]=api.NativeRenderer(d/'render.dylib')
 def one(pair):
  index,r=pair;rate,x=wavfile.read(r['input']);sr,y=wavfile.read(r['reference']);assert rate==sr==r['rate']
  c=r['case'];z={k:api.render_audio(v,x,rate,r['block'],c['parameters'],c.get('events',[])) for k,v in renderers.items()}
  assert all(np.isfinite(a).all() for a in z.values())
  previous=np.load(PRIOR/'native'/f'{index:03d}-H0.npy',allow_pickle=False);assert z['H0'].tobytes()==previous.tobytes(),r['id']
  metrics={k:metric(a,y) for k,a in z.items()}
  p=OUT/'native';p.mkdir(exist_ok=True)
  for label,a in z.items():np.save(p/(f'{index:03d}-{label}.npy'),a)
  return dict(index=index,id=r['id'],cohort=r['cohort'],rate=rate,case=c['name'],silence=bool(not np.any(x)),frames=len(x),baseline_cache_exact=True,metrics=metrics,candidate_vs_baseline=metric(z['H1'],z['H0']),output_sha256={k:hashlib.sha256(a.tobytes()).hexdigest() for k,a in z.items()})
 with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(one,enumerate(rows)))
 dump(OUT/'RESULTS.json',dict(rows=results))
 summary=[]
 for cohort in sorted({r['cohort'] for r in results}):
  for rate in sorted({r['rate'] for r in results if r['cohort']==cohort}):
   rr=[r for r in results if r['cohort']==cohort and r['rate']==rate and not r['silence']]
   s=dict(cohort=cohort,rate=rate,recordings=len(rr),models={k:dict(mean_rmse=float(np.mean([r['metrics'][k]['rmse'] for r in rr])),worst_max=max(r['metrics'][k]['max_abs_error'] for r in rr),passes=sum(r['metrics'][k]['passes_1e_minus6'] for r in rr)) for k in renderers},rms_improved=sum(r['metrics']['H1']['rmse']<r['metrics']['H0']['rmse'] for r in rr),rms_regressed=sum(r['metrics']['H1']['rmse']>r['metrics']['H0']['rmse'] for r in rr),max_regressed=sum(r['metrics']['H1']['max_abs_error']>r['metrics']['H0']['max_abs_error'] for r in rr),outputs_unchanged=sum(r['candidate_vs_baseline']['exact'] for r in rr))
   summary.append(s)
 audio=[r for r in results if not r['silence']]
 regress=any(r['metrics']['H1']['rmse']>r['metrics']['H0']['rmse'] or r['metrics']['H1']['max_abs_error']>r['metrics']['H0']['max_abs_error'] or (r['metrics']['H0']['passes_1e_minus6'] and not r['metrics']['H1']['passes_1e_minus6']) for r in audio)
 material=any(s['models']['H1']['mean_rmse']<.99*s['models']['H0']['mean_rmse'] for s in summary if s['cohort'] in ['v8_C0_dynamics','v11_C0_mantissas'])
 check();decision='PROMISING_SELECTION_ONLY' if material and not regress else 'REJECT_NO_PROMOTION'
 dump(OUT/'SUMMARY.json',dict(decision=decision,summary=summary,all107_baseline_caches_exact=True,all_candidate_outputs_finite=True,records=len(results),audio_records=len(audio),rms_regressions=sum(r['metrics']['H1']['rmse']>r['metrics']['H0']['rmse'] for r in audio),peak_regressions=sum(r['metrics']['H1']['max_abs_error']>r['metrics']['H0']['max_abs_error'] for r in audio),material_target_improvement=material,all_frozen_hashes_unchanged=True))
 print(json.dumps(dict(decision=decision,summary=summary),indent=2))
if __name__=='__main__':{'prepare':prepare,'run':run}[sys.argv[1]]()
