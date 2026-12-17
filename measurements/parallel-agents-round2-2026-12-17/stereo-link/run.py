#!/usr/bin/env python3
"""One frozen stereo-linked detector topology experiment; retained audio only."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
import json,hashlib,subprocess,difflib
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
 source=CANON/'plugins/Fatstack/src/Fatstack.cpp';baseline=source.read_text()
 assert sha(source)=='677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6'
 old='''                const double level=std::max(std::abs(a[0][n]),std::abs(a[1][n]))*linear;
                envelope=std::fma(level>envelope?attack:release,level-envelope,envelope);'''
 new='''                // Private topology hypothesis: channel envelopes precede stereo linking.
                for(int detectorChannel=0;detectorChannel<2;++detectorChannel) {
                    const double level=std::abs(a[detectorChannel][n])*linear;
                    double& channelEnvelope=stereoEnvelope[detectorChannel];
                    channelEnvelope=std::fma(level>channelEnvelope?attack:release,
                                             level-channelEnvelope,channelEnvelope);
                }
                envelope=std::max(stereoEnvelope[0],stereoEnvelope[1]);'''
 assert baseline.count(old)==1
 candidate=baseline.replace(old,new)
 point='        envelope = 0; thresholdState = 1.f;';assert candidate.count(point)==1
 candidate=candidate.replace(point,'        stereoEnvelope[0]=stereoEnvelope[1]=0;\n'+point)
 point='    double sampleRate = 44100,';assert candidate.count(point)==1
 candidate=candidate.replace(point,'    double stereoEnvelope[2] = {};\n'+point)
 (OUT/'H0.cpp').write_text(baseline);(OUT/'H1.cpp').write_text(candidate)
 (OUT/'H1.patch').write_text(''.join(difflib.unified_diff(baseline.splitlines(True),candidate.splitlines(True),fromfile='accepted H2',tofile='independent envelopes before stereo max H1')))
 rows=json.loads((PRIOR/'RECORDS.json').read_text());assert len(rows)==107
 for i,r in enumerate(rows):r['baseline_cache']=str(PRIOR/'native'/f'{i:03d}-H0.npy')
 all_legacy=json.loads((ROOT/'measurements/refinement-v8-2026-12-15/stage-rounding/DATASETS.json').read_text())['records']
 target_probes={'unequal_stereo_transients.wav','cross_channel_keyed_release.wav','synthetic_drum_bass_loop.wav'}
 target_cases={'F0_C0_G0','F50_C50_G0','F100_C100_G0','F100_C0_G0'}
 for original in all_legacy:
  if original['cohort']!='legacy616' or Path(original['input']).name not in target_probes or original['case']['name'] not in target_cases:continue
  r=json.loads(json.dumps(original));r['id']='legacy/'+original['id'];r['cohort']='legacy_stereo'
  r.pop('golden',None)
  for params in [r['case']['parameters']]+[e['parameters'] for e in r['case'].get('events',[])]:
   if 'Gain' in params:params['Gain']=.5+(params['Gain']-.5)*(2./3.)
  r['baseline_cache']=None
  rows.append(r)
 assert len(rows)>107
 dump(OUT/'RECORDS.json',rows)
 protocol={'hypothesis':'Two independent channel envelopes with inherited attack/release followed by maximum for one shared stereo gain reduction, replacing one envelope of the instantaneous channel maximum. All detector level/scalar/threshold/makeup/power constants, clocks, channel audio processing and reset rules otherwise unchanged.',
 'prior_review':'Bounded search of tools/research*.py and V8/V10/V11 source/reports found no exact independent-envelope topology trial. Prior squared-power/gain-domain/pre-envelope and ratio precision trials are distinct. This is not a private implementation claim.',
 'selection':f'{len(rows)} existing records:107 exact H2-cache controls from prior round plus{len(rows)-107} legacy unequal-stereo, cross-channel-key release and drum-loop records at selected settings. No fresh reference, reserved set or held-out claim.',
 'gate':'Every prior H0 cache must match whole output words. All outputs finite. Require no strict full stereo RMS or peak regression and no lost1e-6 pass on any audio record; at least1percent lower mean RMS on legacy_stereo to call promising. Otherwise reject without variant.',
 'primary':'Every original stereo frame, prefixes, events and tails; no fitted gain, alignment, trim or normalization. Gain encoding from old legacy range adapted to matched physical dB; rounding retained.',
 'controls':'One-key v8/v11 and silence are negative controls. Mono/dual-mono identity is an algebraic expectation; generic independent stereo can diverge and every change remains in scores.'}
 dump(OUT/'PROTOCOL.json',protocol)
 paths=[source,CANON/'plugins/Fatstack/src/FastApproxMath.h',Path(__file__),OUT/'H0.cpp',OUT/'H1.cpp',OUT/'H1.patch',OUT/'RECORDS.json',OUT/'PROTOCOL.json',Path(api.__file__)]
 for r in rows:
  paths.extend(Path(r[k]) for k in ['input','reference','baseline_cache'] if r.get(k))
 paths.extend(SDK.glob('*.h'))
 dump(OUT/'FROZEN-BEFORE.json',{'before_build_or_new_native_output':True,'files':{str(p):sha(p) for p in paths},'source_sha256':sha(source),'candidate_sha256':sha(OUT/'H1.cpp')})
 print('Frozen',len(rows),'records',flush=True)

def check():
 for p,h in json.loads((OUT/'FROZEN-BEFORE.json').read_text())['files'].items():assert sha(p)==h,p

def run():
 check();rows=json.loads((OUT/'RECORDS.json').read_text());renderers={}
 for label in ['H0','H1']:
  d=OUT/label;d.mkdir(exist_ok=True)
  (d/'model.cpp').write_bytes((OUT/(label+'.cpp')).read_bytes());(d/'bridge.cpp').write_text(api.BRIDGE)
  (d/'FastApproxMath.h').write_bytes((CANON/'plugins/Fatstack/src/FastApproxMath.h').read_bytes())
  cmd=['/Library/Developer/CommandLineTools/usr/bin/clang++','-std=c++17','-O3','-fno-fast-math','-ffp-contract=off','-fno-associative-math','-fvisibility=hidden','-shared','-dynamiclib','-nostdinc++','-isysroot','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-I'+str(SDK),str(d/'bridge.cpp'),'-o',str(d/'render.dylib')]
  result=subprocess.run(cmd,capture_output=True,text=True);(d/'compile.log').write_text(result.stdout+result.stderr);assert result.returncode==0,result.stderr
  dump(d/'BUILD.json',dict(command=cmd,source_sha256=sha(d/'model.cpp'),library_sha256=sha(d/'render.dylib')))
  renderers[label]=api.NativeRenderer(d/'render.dylib')
 def one(pair):
  i,r=pair;rate,x=wavfile.read(r['input']);sr,y=wavfile.read(r['reference']);assert rate==sr==r['rate']
  c=r['case'];z={k:api.render_audio(v,x,rate,r['block'],c['parameters'],c.get('events',[])) for k,v in renderers.items()}
  assert all(np.isfinite(a).all() for a in z.values())
  cache_exact=None
  if r.get('baseline_cache'):
   previous=np.load(r['baseline_cache'],allow_pickle=False);cache_exact=z['H0'].tobytes()==previous.tobytes();assert cache_exact,r['id']
  metrics={k:metric(a,y) for k,a in z.items()};dest=OUT/'native';dest.mkdir(exist_ok=True)
  for label,a in z.items():np.save(dest/f'{i:03d}-{label}.npy',a)
  return dict(index=i,id=r['id'],cohort=r['cohort'],rate=rate,case=c['name'],silence=bool(not np.any(x)),frames=len(x),baseline_cache_exact=cache_exact,metrics=metrics,candidate_vs_baseline=metric(z['H1'],z['H0']),output_sha256={k:hashlib.sha256(a.tobytes()).hexdigest() for k,a in z.items()})
 with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(one,enumerate(rows)))
 dump(OUT/'RESULTS.json',{'rows':results});summary=[]
 for cohort in sorted({r['cohort'] for r in results}):
  for rate in sorted({r['rate'] for r in results if r['cohort']==cohort}):
   rr=[r for r in results if r['cohort']==cohort and r['rate']==rate and not r['silence']]
   summary.append(dict(cohort=cohort,rate=rate,recordings=len(rr),models={k:dict(mean_rmse=float(np.mean([r['metrics'][k]['rmse'] for r in rr])),worst_max=max(r['metrics'][k]['max_abs_error'] for r in rr),passes=sum(r['metrics'][k]['passes_1e_minus6'] for r in rr)) for k in renderers},rms_improved=sum(r['metrics']['H1']['rmse']<r['metrics']['H0']['rmse'] for r in rr),rms_regressed=sum(r['metrics']['H1']['rmse']>r['metrics']['H0']['rmse'] for r in rr),max_regressed=sum(r['metrics']['H1']['max_abs_error']>r['metrics']['H0']['max_abs_error'] for r in rr),outputs_unchanged=sum(r['candidate_vs_baseline']['exact'] for r in rr)))
 audio=[r for r in results if not r['silence']]
 regress=any(r['metrics']['H1']['rmse']>r['metrics']['H0']['rmse'] or r['metrics']['H1']['max_abs_error']>r['metrics']['H0']['max_abs_error'] or (r['metrics']['H0']['passes_1e_minus6'] and not r['metrics']['H1']['passes_1e_minus6']) for r in audio)
 legacy=[r for r in audio if r['cohort']=='legacy_stereo'];material=np.mean([r['metrics']['H1']['rmse'] for r in legacy])<.99*np.mean([r['metrics']['H0']['rmse'] for r in legacy])
 check();decision='PROMISING_SELECTION_ONLY' if material and not regress else 'REJECT_NO_PROMOTION'
 dump(OUT/'SUMMARY.json',dict(decision=decision,summary=summary,records=len(results),audio_records=len(audio),baseline_cache_controls=sum(r['baseline_cache_exact'] is True for r in results),all_candidate_outputs_finite=True,rms_regressions=sum(r['metrics']['H1']['rmse']>r['metrics']['H0']['rmse'] for r in audio),peak_regressions=sum(r['metrics']['H1']['max_abs_error']>r['metrics']['H0']['max_abs_error'] for r in audio),lost_passes=sum(r['metrics']['H0']['passes_1e_minus6'] and not r['metrics']['H1']['passes_1e_minus6'] for r in audio),frozen_files_unchanged=True))
 print(json.dumps({'decision':decision,'summary':summary},indent=2),flush=True)
if __name__=='__main__':{'prepare':prepare,'run':run}[sys.argv[1]]()
