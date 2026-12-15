#!/usr/bin/env python3
"""428 reused actual ARM conditions, old/new FATSTACK audio preservation only."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import argparse,hashlib,json,subprocess
import numpy as np
from scipy.io import wavfile

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
V7=OUT.parent
V6=ROOT/'measurements/refinement-v6-2026-12-15'
STATIC=V7/'fatstack-static-contract'
COLOR=V7/'settled-controls'
FRESH=V6/'unseen-full-plugin'
SPECTRUM=V6/'spectrum'
HOST=FRESH/'frozen-host/FatstackRender'
HOST_SHA='245ccd388752bd79bbe64f10119592878f562d112175e264897fb1668b3ab341'

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,v):Path(p).write_text(json.dumps(v,indent=2,allow_nan=False)+'\n')

def specs():
 rr=[]
 for rate in [44100,48000,96000]:
  rr.append({'cohort':'static72','name':f'static-{rate}','rate':rate,'block':128,'warmup':0,
    'input':str(STATIC/f'input-{rate}'),'plan':str(STATIC/f'plan-{rate}.json'),'golden':str(STATIC/f'actual-fatstack-{rate}'),'expected':24})
 rr.append({'cohort':'color32','name':'color-96000','rate':96000,'block':128,'warmup':0,
   'input':str(COLOR/'inputs'),'plan':str(COLOR/'plan-fatstack.json'),'golden':str(COLOR/'fatstack'),'expected':32})
 for rate in [44100,48000,96000]:
  for suite,block in [('main',128),('odd',63),('odd',65)]:
   name=f'candidate-fresh-{suite}-{rate}-b{block}'
   rr.append({'cohort':'fresh243','name':name,'rate':rate,'block':block,'warmup':0,
     'input':str(FRESH/f'input-{rate}'),'plan':str(FRESH/f'plan-native-{"odd-" if suite=="odd" else ""}{rate}.json'),
     'golden':str(FRESH/'actual-vst/generated-renders'/name),'expected':63 if suite=='main' else 9})
 for rate in [44100,48000,96000]:
  rr.append({'cohort':'spectrum81','name':f'spectrum-{rate}','rate':rate,'block':128,'warmup':1,
    'input':str(SPECTRUM/f'input-{rate}'),'plan':str(SPECTRUM/'plan-candidate.json'),'golden':str(SPECTRUM/f'v026-{rate}'),'expected':27})
 assert sum(r['expected'] for r in rr)==428
 return rr

def prior_hashes():
 expected={};metadata=[]
 p=STATIC/'RENDER-PROVENANCE.json';metadata.append(p)
 for run in json.loads(p.read_text())['runs']:
  expected.update({str(STATIC/f):h for f,h in run['outputs'].items()})
 p=COLOR/'RENDER-PROVENANCE-fatstack.json';metadata.append(p)
 expected.update({str(COLOR/f):h for f,h in json.loads(p.read_text())['files'].items()})
 p=FRESH/'actual-vst/RENDER-PROVENANCE.json';metadata.append(p)
 for run in json.loads(p.read_text())['runs']:
  if run['name'].startswith('candidate-fresh-'):
   expected.update({str(FRESH/'actual-vst'/f):h for f,h in run['outputs'].items()})
 for rate in [44100,48000,96000]:
  p=SPECTRUM/f'checksums-v026-{rate}.json';metadata.append(p)
  expected.update({str(SPECTRUM/r['file']):r['sha256'] for r in json.loads(p.read_text())['files']})
 return expected,metadata

def prepare(bundle,digest):
 assert not (OUT/'FROZEN-BEFORE.json').exists()
 bundle=Path(bundle).resolve();binary=bundle/'Contents/MacOS/FATSTACK'
 assert sha(binary)==digest
 assert sha(HOST)==HOST_SHA
 expected,metadata=prior_hashes();jobs=specs();common={str(HOST):sha(HOST),str(Path(__file__)):sha(__file__)}
 for p in metadata+[V7/'candidate/Fatstack-v027.cpp',V7/'candidate/PluginProcessor-v027.cpp',V7/'candidate/MODEL-LOCK.json',V7/'candidate/PROJECT-SOURCES.json',
   bundle.parent/'SOURCE-SHA256.json',bundle.parent/'SHA256.json',
   ROOT/'plugins/Fatstack/src/Fatstack.cpp',ROOT/'desktop/PluginProcessor.cpp',ROOT/'plugins/Fatstack/src/FastApproxMath.h',
   ROOT.parent/'mpc-plugin-builder-sdk/framework/mpc_plugin.h',ROOT/'tools/validate_fatstack_static_contract_v7.py',COLOR/'run.py',
   STATIC/'RESULTS.json',STATIC/'FROZEN-BEFORE.json',COLOR/'RESULTS-fatstack.json',COLOR/'FROZEN-BEFORE.json']:
  common[str(p)]=sha(p)
 for p in bundle.rglob('*'):
  if p.is_file():common[str(p)]=sha(p)
 assert common[str(V7/'candidate/Fatstack-v027.cpp')]=='ced2fbc53d2e99fdeddacf2992fad0de21e7e36ca637c7840bc34cf210213857'
 assert common[str(V7/'candidate/PluginProcessor-v027.cpp')]=='9dfd6ca5538d1c3bfdd1eb94b2cdb39c750ffb99ab66ad951955ffafdc12fcc7'
 cohorts={};recordings=0
 for job in jobs:
  files=cohorts.setdefault(job['cohort'],{})
  files[job['plan']]=sha(job['plan'])
  for p in Path(job['input']).glob('*.wav'):files[str(p)]=sha(p)
  pp=list(Path(job['golden']).rglob('*.wav'));assert len(pp)==job['expected'],job['name'];recordings+=len(pp)
  for p in pp:
   assert sha(p)==expected[str(p)],str(p)
   files[str(p)]=expected[str(p)]
  for p in Path(job['golden']).rglob('manifest.json'):files[str(p)]=sha(p)
  job['outputs']=[str(p.relative_to(job['golden'])) for p in sorted(pp)]
 assert recordings==428
 dump(OUT/'FROZEN-BEFORE.json',{'scope':'Old/new actual ARM FATSTACK 428 reused conditions. No new input/plan/reference/plugin fitting. Exact complete raw audio required; all failures retained.',
  'new_bundle':str(bundle),'new_binary_sha256':digest,'common_files':common,'cohort_files':cohorts,'jobs':jobs,
  'architecture':'Explicit /usr/bin/arch -arm64 execution of unchanged frozen universal host',
  'acceptance':'All428 old/new complete raw stereo recordings must be byte-identical. Static prior window criteria are separately recomputed, without changing them. Warm spectrum requires exact existing one-cycle warmup.'})
 print('Pinned428oldgoldens/exactinputs/plans/host/207sources/newbundlebeforeoutputs.',flush=True)

def check(cohort=None):
 pin=json.loads((OUT/'FROZEN-BEFORE.json').read_text())
 for p,digest in pin['common_files'].items():assert sha(p)==digest,p
 for name,files in pin['cohort_files'].items():
  if cohort is None or name==cohort:
   for p,digest in files.items():assert sha(p)==digest,p
 return pin

def render():
 pin=check()
 for name in pin['cohort_files']:check(name)
 def one(job):
  destination=OUT/'actual-arm'/job['name'];assert not destination.exists()
  command=['/usr/bin/arch','-arm64',str(HOST),'--plugin',pin['new_bundle'],'--input',job['input'],'--output',str(destination),
   '--plan',job['plan'],'--sample-rate',str(job['rate']),'--block-size',str(job['block'])]
  if job['warmup']:command+=['--warmup-cycles',str(job['warmup'])]
  log=OUT/(job['name']+'.log')
  with log.open('w') as f:p=subprocess.run(command,stdout=f,stderr=subprocess.STDOUT)
  assert p.returncode==0,(job['name'],p.returncode)
  files={str(p.relative_to(OUT)):sha(p) for p in destination.rglob('*') if p.is_file()}
  assert len(list(destination.rglob('*.wav')))==job['expected'],job['name']
  print('Rendered',job['name'],job['expected'],flush=True)
  return {'name':job['name'],'cohort':job['cohort'],'command':command,'returncode':p.returncode,'outputs':files}
 with ThreadPoolExecutor(max_workers=4) as pool:runs=list(pool.map(one,pin['jobs']))
 for name in pin['cohort_files']:check(name)
 dump(OUT/'RENDER-PROVENANCE.json',{'frozen_before_sha256':sha(OUT/'FROZEN-BEFORE.json'),'runs':runs})

def raw_metric(a,b):
 e=a.astype(float)-b.astype(float)
 return {'exact':a.tobytes()==b.tobytes(),'max_abs':float(np.max(abs(e))),'rmse':float(np.sqrt(np.mean(e*e))),
  'samples':int(a.size),'different_float_words':int(np.count_nonzero(a.view(np.uint32)!=b.view(np.uint32)))}

def analyze():
 pin=check();provenance=json.loads((OUT/'RENDER-PROVENANCE.json').read_text())
 for run in provenance['runs']:
  for path,digest in run['outputs'].items():assert sha(OUT/path)==digest,path
 rows=[];static_windows=[];color_windows=[]
 for job in pin['jobs']:
  new=OUT/'actual-arm'/job['name'];old=Path(job['golden'])
  for rel in job['outputs']:
   rp,x=wavfile.read(new/rel);op,y=wavfile.read(old/rel)
   assert rp==op==job['rate'] and x.shape==y.shape and x.dtype==y.dtype==np.float32 and np.isfinite(x).all()
   rows.append({'cohort':job['cohort'],'job':job['name'],'file':rel,'rate':rp,'frames':len(x),
    'audio_sha256':hashlib.sha256(x.tobytes()).hexdigest(),'golden_audio_sha256':hashlib.sha256(y.tobytes()).hexdigest(),**raw_metric(x,y)})
  for p in old.rglob('manifest.json'):
   a=json.loads(p.read_text());b=json.loads((new/p.relative_to(old)).read_text())
   for key in ['sample_rate','buffer_size','warmup_cycles','normalized_parameters','automation_events']:
    assert a.get(key)==b.get(key),(job['name'],str(p),key)
  if job['cohort']=='static72':
   rate=job['rate']
   for index in range(6):
    _,baseline=wavfile.read(new/f'set{index:02d}_static/continuous_periodic_stereo.wav')
    for history in ['static','from_all_min','from_all_max','cycled']:
     _,audio=wavfile.read(new/f'set{index:02d}_{history}/continuous_periodic_stereo.wav')
     for wait in [2,10,20]:
      lo=(4+wait)*rate;hi=lo+rate//4
      static_windows.append({'rate':rate,'set_index':index,'history':history,'seconds_after_final':wait,**raw_metric(audio[lo:hi],baseline[lo:hi])})
  if job['cohort']=='color32':
   for c in [0.,.04,.11,1.]:
    tag='C'+str(c).replace('.','p')
    for label in ['full','half']:
     _,baseline=wavfile.read(new/(tag+'_static')/(label+'.wav'))
     for history in ['static','fromlow','fromhigh','cycled']:
      _,audio=wavfile.read(new/(tag+'_'+history)/(label+'.wav'))
      for wait in [2,10,20]:
       lo=(4+wait)*96000;hi=lo+24000
       color_windows.append({'final_color':c,'history':history,'input':label,'wait_seconds':wait,**raw_metric(audio[lo:hi],baseline[lo:hi])})
 assert len(rows)==428 and len(static_windows)==216 and len(color_windows)==96
 oldstatic=json.loads((STATIC/'RESULTS.json').read_text())['cross_history_windows']
 for r in static_windows:
  q=next(q for q in oldstatic if all(q[k]==r[k] for k in ['rate','set_index','history','seconds_after_final']))
  assert q['raw_max_error_fs']==r['max_abs'] and q['raw_rmse_fs']==r['rmse'],'Static window metric changed'
 oldcolor=json.loads((COLOR/'RESULTS-fatstack.json').read_text())['history_windows']
 for r in color_windows:
  q=next(q for q in oldcolor if all(q[k]==r[k] for k in ['final_color','history','input','wait_seconds']))
  assert q['raw']['max_abs_difference']==r['max_abs'] and q['raw']['rms_difference']==r['rmse'],'Color window metric changed'
 meaningful=[r for r in static_windows if r['history']!='static']
 summaries={}
 for cohort in pin['cohort_files']:
  rr=[r for r in rows if r['cohort']==cohort]
  summaries[cohort]={'recordings':len(rr),'exact':sum(r['exact'] for r in rr),'samples':sum(r['samples'] for r in rr),
   'different_float_words':sum(r['different_float_words'] for r in rr),'max_abs':max(r['max_abs'] for r in rr)}
 check();dump(OUT/'RESULTS.json',{'status':'PASS' if all(r['exact'] for r in rows) else 'FAIL_AUDIO_PRESERVATION','cohorts':summaries,
  'total_recordings':len(rows),'total_samples':sum(r['samples'] for r in rows),'rows':rows,
  'static_cross_history_162_pass':all(r['max_abs']<=1e-6 for r in meaningful),'static_cross_history_worst_max':max(r['max_abs'] for r in meaningful),
  'static_cross_history_metrics_unchanged':True,'static_cross_history_windows':static_windows,
  'color_history_metrics_unchanged':True,'color_history_windows':color_windows,
  'all_frozen_dependencies_unchanged':True,'limitation':'Same prior input/settings/history conditions only. Full bytes preserve earlier static and temporal observations; this does not establish new reference equality, all-control mathematical invariance or audibility.'})
 print(json.dumps(summaries,indent=2),flush=True)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('stage',choices=['prepare','render','analyze']);p.add_argument('--bundle');p.add_argument('--sha256');a=p.parse_args()
 if a.stage=='prepare':prepare(a.bundle,a.sha256)
 elif a.stage=='render':render()
 else:analyze()
