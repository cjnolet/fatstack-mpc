#!/usr/bin/env python3
"""Frozen existing-audio and callback/raw-activation metadata, no DSP model."""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;STAGING=OUT.parents[2]
CANONICAL=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
DATA=Path('/Users/cnolet/Documents/New project 2/FATSTACK-three-knob-benchmark-20261215-01a27bbe')
THRESHOLD=float.fromhex('0x1.4f8bp-17')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def dump(p,v):
 def scalar(x):
  if isinstance(x,np.generic):return x.item()
  raise TypeError(type(x).__name__)
 with Path(p).open('x') as f:f.write(json.dumps(v,indent=2,allow_nan=False,default=scalar)+'\n')
def freeze():
 assert sha(CANONICAL/'plugins/Fatstack/src/Fatstack.cpp')=='094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b'
 jobs=[]
 for job in read(DATA/'JOBS.json'):
  if job['kind'] not in ['main','odd-block']:continue
  case=next(c for c in job['cases'] if c['name']=='automation_jumps')
  row={k:job[k] for k in ['key','kind','rate','history','prefix','frames','block','inputs']}
  row.update(initial=case['initial'],events=case['events'],case=case['name']);jobs.append(row)
 assert len(jobs)==12
 dump(OUT/'SELECTION.json',{'rows':jobs,'case':'automation_jumps','complete_raw_records':12,
  'rates':[44100,48000,96000],'histories':['immediate','delayed'],'blocks':[128,63],'holdouts':0})
 paths=[Path(__file__),OUT/'PRIOR.md',OUT/'SELECTION.json',DATA/'JOBS.json',DATA/'RESULTS.json',DATA/'FROZEN-BEFORE.json',DATA/'benchmark.py',
  CANONICAL/'plugins/Fatstack/src/Fatstack.cpp',CANONICAL/'desktop/OfflineRender.cpp',
  STAGING/'measurements/refinement-v9-2026-12-15/gain-parameter-candidate/native209-build/bridge.cpp',
  CANONICAL/'tools/research_sample_color_schedule.py',CANONICAL/'measurements/sample-accuracy-2026-12-14/color-schedule/results.json',
  CANONICAL/'measurements/sample-accuracy-2026-12-14/color-schedule/README.md',
  CANONICAL/'measurements/refinement-v4-2026-12-15/hp-startup/README.md',
  CANONICAL/'measurements/refinement-v6-2026-12-15/startup/hp44100-discriminator/README.md',
  CANONICAL/'measurements/refinement-v6-2026-12-15/startup/hp2-cold44100/README.md',
  CANONICAL/'measurements/refinement-v6-2026-12-15/startup/hp-stage-wake/README.md',
  CANONICAL/'measurements/refinement-v7-2026-12-15/color-first-active-clock/README.md',
  STAGING/'measurements/refinement-v11-2026-12-15/color-own-wake/REPORT.md']
 files={str(p):sha(p) for p in paths}
 for j in jobs:
  p=Path(j['inputs'])/'probe.wav';files[str(p)]=sha(p)
  for role in ['reference','fatstack']:
   folder=DATA/'renders'/role/j['key']/j['case']
   for name in ['probe.wav','manifest.json']:files[str(folder/name)]=sha(folder/name)
 dump(OUT/'FROZEN-BEFORE.json',{'status':'DESCRIPTIVE_EXISTING_DATA_ONLY_BEFORE_COMPUTATION','files':files,
  'root_authorization':'Freeze+compute descriptive saved audio/control/canonical-source callback metadata only; no model/reference audio without rootGO.',
  'primary':'All12complete raw stereo FATSTACK/reference comparisons, allprefixes/tails retained.',
  'diagnostics':'Rolewise128vs63 complete output contrasts; knownprefix live-history intervention contrasts only after exactinput/timelinecheck; live0..511 sampletable; prefix/first512/first100ms/post100ms windows never replace primary.',
  'callback_metadata':'Mirror public host and byte-verified native bridge schedule: end=min(offset+block,nextevent,frames); event at start; canonical internal chunks<=64. First raw/HP1 input hot is strictthreshold. Metadata-only source HP1 phase counter starts at hotchunk beginning and advances32 samples, possibly pre-livezeros. No HP2/Color wake inference without stage audio.',
  'phase_metadata':'Globalphase=absolute frame mod32; proposedcallbackphase=(frame-callstart)mod32. Report opportunitytimes/differences, not coefficient/audio prediction. No filter/controlgain function evaluation.',
  'selection':'Exactly12 coarseautomationjumps records; no holdouts/repeats or additional functions/models.'})
 print('FROZEN',sha(OUT/'FROZEN-BEFORE.json'),flush=True)
def verify(files):
 for p,h in files.items():assert sha(p)==h,p
def load(path,j):
 rate,a=wavfile.read(path);assert rate==j['rate'] and a.dtype==np.float32 and a.shape==(j['frames'],2) and np.isfinite(a).all()
 return a
def metric(a,b):
 d=a.astype(np.float64)-b.astype(np.float64);mag=abs(d);i=int(mag.argmax());where=divmod(i,2)
 return {'max_FS':float(mag.max()),'RMS_FS':float(np.sqrt(np.mean(d*d))),
  'different_words':int(np.count_nonzero(a.view(np.uint32)!=b.view(np.uint32))),'words':int(a.size),
  'maximum_frame_channel':list(where),'first_numeric_difference_frame':int(np.flatnonzero(np.any(d!=0,axis=1))[0]) if np.any(d!=0) else None,
  'first_over_1e_minus6_frame':int(np.flatnonzero(np.any(mag>1e-6,axis=1))[0]) if np.any(mag>1e-6) else None}
def windowmetrics(a,b,prefix,rate):
 windows={'complete':(0,len(a)),'first512live':(prefix,min(len(a),prefix+512)),
  'first100mslive':(prefix,min(len(a),prefix+round(.1*rate))),'post100ms':(prefix+round(.1*rate),len(a))}
 if prefix:windows['prefix']=(0,prefix)
 return {k:metric(a[x:y],b[x:y]) for k,(x,y) in windows.items()}
def schedule(j,x):
 events=[e['frame'] for e in j['events']];offset=event=0;calls=[];chunks=[];activation=None
 while offset<j['frames']:
  while event<len(events) and events[event]==offset:event+=1
  end=min(offset+j['block'],j['frames'],events[event] if event<len(events) else j['frames'])
  assert end>offset
  if end>j['prefix']-128 and offset<j['prefix']+512:calls.append({'start':offset,'end_exclusive':end,'live_start':offset-j['prefix'],'count':end-offset})
  for begin in range(offset,end,64):
   stop=min(begin+64,end);hot=bool(np.any(np.max(abs(x[begin:stop]),axis=1)>THRESHOLD))
   if hot and activation is None:activation=begin
   if stop>j['prefix']-128 and begin<j['prefix']+512:chunks.append({'start':begin,'end_exclusive':stop,'live_start':begin-j['prefix'],
    'count':stop-begin,'raw_HP1_input_hot':hot})
  offset=end
  if offset>=j['prefix']+512:break
 first=int(np.flatnonzero(np.max(abs(x),axis=1)>THRESHOLD)[0])
 assert activation is not None
 sample=[]
 for frame in range(j['prefix'],j['prefix']+512):
  call=next(c for c in calls if c['start']<=frame<c['end_exclusive'])
  sample.append({'live_frame':frame-j['prefix'],'global_phase32':frame&31,'callback_phase32':(frame-call['start'])&31,
   'source_HP1_phase_from_raw_chunk_only':min(max(frame-activation,0),32)})
 return {'job':j['key'],'prefix':j['prefix'],'block':j['block'],'prefix_mod32':j['prefix']%32,'prefix_mod_block':j['prefix']%j['block'],
  'first_raw_input_hot_global':first,'first_raw_input_hot_live':first-j['prefix'],
  'source_raw_activation_HP1_hot_chunk_start_global':activation,'source_raw_activation_HP1_hot_chunk_start_live':activation-j['prefix'],
  'source_HP1_phase_at_first_live_sample':min(max(j['prefix']-activation,0),32),
  'host_calls':calls,'internal_raw_chunks':chunks,'live_first512_phase_metadata':sample,
  'first512_global_update_liveframes':[r['live_frame'] for r in sample if r['global_phase32']==0],
  'first512_callback_update_liveframes':[r['live_frame'] for r in sample if r['callback_phase32']==0],
  'first512_phase_disagreement_samples':sum(r['global_phase32']!=r['callback_phase32'] for r in sample),
  'HP2_Color_wake':'Not inferred: their inputs require unavailable internalstageaudio.'}
def describe():
 lock=read(OUT/'FROZEN-BEFORE.json');verify(lock['files']);jobs=read(OUT/'SELECTION.json')['rows']
 audio={};inputs={};primary=[];schedules=[];samples=[];old={(r['key'],r['case']):r for r in read(DATA/'RESULTS.json')['records'] if r['kind'] in ['main','odd-block'] and r['family']=='automation'}
 for j in jobs:
  key=j['key'];x=load(Path(j['inputs'])/'probe.wav',j);inputs[key]=x
  values={role:load(DATA/'renders'/role/key/j['case']/'probe.wav',j) for role in ['reference','fatstack']}
  for role,a in values.items():audio[key,role]=a
  m=windowmetrics(values['fatstack'],values['reference'],j['prefix'],j['rate']);published=old[key,j['case']]['metrics']
  assert m['complete']['max_FS']==published['peak_FS'] and np.isclose(m['complete']['RMS_FS'],published['rms_FS'],rtol=5e-13,atol=1e-27)
  primary.append({'job':key,'rate':j['rate'],'history':j['history'],'block':j['block'],'metrics':m})
  schedules.append(schedule(j,x))
  samples.append({'job':key,'first512_live':{'input':x[j['prefix']:j['prefix']+512].tolist(),
   **{role:a[j['prefix']:j['prefix']+512].tolist() for role,a in values.items()}}})
 contrasts=[]
 for rate in [44100,48000,96000]:
  for history in ['immediate','delayed']:
   a=next(j for j in jobs if j['rate']==rate and j['history']==history and j['block']==128)
   b=next(j for j in jobs if j['rate']==rate and j['history']==history and j['block']==63)
   assert inputs[a['key']].tobytes()==inputs[b['key']].tobytes() and a['initial']==b['initial'] and a['events']==b['events']
   for role in ['reference','fatstack']:contrasts.append({'kind':'block128_vs63','rate':rate,'history':history,'role':role,
    'same_input_and_controls':True,'metrics':windowmetrics(audio[a['key'],role],audio[b['key'],role],a['prefix'],rate)})
  for block in [128,63]:
   a=next(j for j in jobs if j['rate']==rate and j['history']=='immediate' and j['block']==block)
   b=next(j for j in jobs if j['rate']==rate and j['history']=='delayed' and j['block']==block)
   assert inputs[a['key']].tobytes()==inputs[b['key']][b['prefix']:].tobytes() and a['initial']==b['initial']
   assert [(e['frame'],e['values']) for e in a['events']]==[(e['frame']-b['prefix'],e['values']) for e in b['events']]
   for role in ['reference','fatstack']:contrasts.append({'kind':'known_zero_prefix_intervention','rate':rate,'block':block,'role':role,
    'same_live_input_and_controls':True,'diagnostic_only_known_prefix_not_fitted_alignment':True,
    'metrics':windowmetrics(audio[a['key'],role],audio[b['key'],role][b['prefix']:],0,rate)})
 dump(OUT/'PRIMARY-AND-CONTRASTS.json',{'primary':primary,'contrasts':contrasts,'no_model_audio_or_holdout_scoring':True})
 dump(OUT/'HOST-CHUNK-METADATA.json',{'threshold':THRESHOLD,'rows':schedules,'no_filtered_stageaudio_or_coefficients_simulated':True})
 dump(OUT/'FIRST512-LIVE-SAMPLES.json',{'rows':samples})
 verify(lock['files']);dump(OUT/'COMPLETION.json',{'freeze_sha256':sha(OUT/'FROZEN-BEFORE.json'),'all12_primary_scores_reproduce_saved_benchmark':True,
  'all_inputs_controls_match_for_paired_interventions':True,'all_frozen_dependencies_unchanged':True,
  'outputs':{str(OUT/n):sha(OUT/n) for n in ['PRIMARY-AND-CONTRASTS.json','HOST-CHUNK-METADATA.json','FIRST512-LIVE-SAMPLES.json']},
  'no_new_model_reference_audio_product_source_Git_UI_device_or_otherchat_action':True})
 for s in schedules:
  if '44100' in s['job']:print(s['job'],'rawactivationlive',s['source_raw_activation_HP1_hot_chunk_start_live'],'HP1phase0live',s['source_HP1_phase_at_first_live_sample'],'phasedifferences',s['first512_phase_disagreement_samples'],flush=True)
 for c in contrasts:
  if c['rate']==44100 and c['kind']=='block128_vs63':print(c['kind'],c['history'],c['role'],c['metrics']['first100mslive'],flush=True)
if __name__=='__main__':
 q=argparse.ArgumentParser();q.add_argument('stage',choices=['freeze','describe']);a=q.parse_args();{'freeze':freeze,'describe':describe}[a.stage]()
