#!/usr/bin/env python3
"""Fixed140-recording public Color b0 schedule study; no fitting/product edits."""
import argparse, csv, hashlib, json, subprocess
from pathlib import Path
import numpy as np
from scipy.io import wavfile
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
HOST=OUT.parent/'unseen-full-plugin/frozen-host/FatstackRender'
REF=Path('/Library/Audio/Plug-Ins/VST3/SausageFattener.vst3')
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x): p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def decl():return json.loads((OUT/'DECLARATION.json').read_text())
def bits(x):return int(np.float32(x).view(np.uint32))
def prepare():
 d=decl(); assert not (OUT/'EXECUTION-LOCK.json').exists()
 files={str(OUT/'DECLARATION.json'):sha(OUT/'DECLARATION.json'),str(Path(__file__)):sha(__file__)}
 for p,h in d['supporting_files_sha256'].items():assert sha(p)==h,p;files[p]=h
 for direction in d['directions']:
  family=direction['name'];folder=OUT/f'input-{family}';folder.mkdir()
  n=np.arange(d['frames']);f=np.where(n<d['event_frame'],direction['guard_before_hz'],direction['guard_after_hz'])
  amp=np.where(n<24000,.03125,9.8e-6)
  right=(amp*np.sin(2*np.pi*f*n/d['rate']+.37)).astype(np.float32)
  probes=[('zero',None,0.)]+[(f'{sign}_{off+1:03d}',off,A) for off in d['pulse_offsets'] for sign,A in [('positive',2.**-17),('negative',-2.**-17)]]
  for name,offset,A in probes:
   x=np.zeros((d['frames'],2),np.float32);x[:,1]=right
   if offset is not None:x[d['event_frame']+offset,0]=A
   p=folder/(name+'.wav');wavfile.write(p,d['rate'],x);files[str(p)]=sha(p)
  cases=[]
  for scalar,gain in [('quarter',.25),('eighth',.125)]:
   cases.append({'name':scalar,'parameters':{'0':0.,'1':direction['before'],'2':d['public_gain_bins'][str(gain)]['normalized']},'events':[{'frame':d['event_frame'],'parameters':{'1':direction['after']}}]})
  p=OUT/f'plan-{family}.json';dump(p,{'cases':cases});files[str(p)]=sha(p)
 predictions={'scope':'Finite boundary diagnostics only, not coefficient/target/BW models or evidence of whole-plugin accuracy.',
  'phase0_integer_increment':{'prediction':'For each direction, observed adjacent b0 float-bit differences are constant within each floor(n/32) group, where n is the later offset. All coefficients remain in positive[1,2) binade. This tests a constant float-add increment applied before each boundary sample.', 'group_rule':'later_offset//32','acceptance':'Every group with at least2 adjacent differences has zero spread in integer float-bit increments.'},
  'phase1_integer_increment':{'prediction':'Same diagnostic with each floor((n-1)/32) group; tests boundary increment change after the boundary sample.', 'group_rule':'(later_offset-1)//32','acceptance':'Every group with at least2 adjacent differences has zero spread in integer float-bit increments.'},
  'phase0_linear_rounded':{'prediction':'Direct start+position*ramp may alternate neighboring float-bit increments. Each floor(n/32) group has at most1ULP increment spread.','acceptance':'All populated groups with2 or more differences have spread<=1.'},
  'phase1_linear_rounded':{'prediction':'Same rounded-ramp diagnostic with floor((n-1)/32).','acceptance':'All populated groups with2 or more differences have spread<=1.'},
  'held32':{'prediction':'Direct b0 bits remain equal within each offset//32 group.','acceptance':'No observed within-group b0-bit change.'},
  'limitations':'Sparse neighborhoods and hidden control history can leave multiple families compatible. Constant-step tests require scalar/headroom/awake/left-right and exact direct-bit corroboration gates first. A unique general update law may not be inferred. No fitted target, formula, source model or postaudio prediction adjustment.'}
 p=OUT/'PREDICTIONS.json';dump(p,predictions);files[str(p)]=sha(p)
 dump(OUT/'EXECUTION-LOCK.json',{'status':'ALL_INPUTS_PLANS_PREDICTIONS_FROZEN_BEFORE_AUDIO','recordings':140,'files':files})
 print('Frozen140-recording scope,70 inputs,4 cases,2 plans and fixed diagnostic predictions.',flush=True)
def check():
 x=json.loads((OUT/'EXECUTION-LOCK.json').read_text())
 for p,h in x['files'].items():assert sha(p)==h,p
 return x
def render():
 check();d=decl();runs=[]
 for family in ['up','down']:
  dest=OUT/f'reference-{family}';assert not dest.exists()
  command=[str(HOST),'--plugin',str(REF),'--input',str(OUT/f'input-{family}'),'--output',str(dest),'--plan',str(OUT/f'plan-{family}.json'),'--sample-rate',str(d['rate']),'--block-size','128']
  with (OUT/f'render-{family}.log').open('w') as log:r=subprocess.run(command,stdout=log,stderr=subprocess.STDOUT)
  runs.append({'family':family,'command':command,'returncode':r.returncode})
 check();dump(OUT/'RENDER-PROVENANCE.json',{'execution_lock_sha256':sha(OUT/'EXECUTION-LOCK.json'),'runs':runs,'files':{str(p.relative_to(OUT)):sha(p) for p in sorted(OUT.glob('reference-*/*/*')) if p.is_file()}})
 assert all(r['returncode']==0 for r in runs)
 print('Rendered exactly140 reference recordings.',flush=True)
def read(family,scalar,probe):
 d=decl();p=OUT/f'reference-{family}'/scalar/(probe+'.wav');rate,x=wavfile.read(p)
 assert rate==d['rate'] and x.dtype==np.float32 and x.shape==(d['frames'],2) and np.isfinite(x).all(),str(p)
 return x
def analyze():
 pin=check();d=decl();provenance=json.loads((OUT/'RENDER-PROVENANCE.json').read_text())
 for p,h in provenance['files'].items():assert sha(OUT/p)==h,p
 rows=[];gates=[];diags=[];raw=[];a,b=d['postsettling_gate_window'];boundary=d['activity_boundary'];T=d['event_frame'];A=2.**-17
 for family in ['up','down']:
  for scalar in ['quarter','eighth']:
   meta=json.loads((OUT/f'reference-{family}'/scalar/'manifest.json').read_text())
   plan=json.loads((OUT/f'plan-{family}.json').read_text());case=next(c for c in plan['cases'] if c['name']==scalar)
   assert meta['sample_rate']==d['rate'] and meta['buffer_size']==128 and meta['warmup_cycles']==0
   assert all(bits(meta['normalized_parameters'][k])==bits(v) for k,v in case['parameters'].items())
   assert len(meta['automation_events'])==1 and meta['automation_events'][0]['frame']==T
   assert bits(meta['automation_events'][0]['parameters']['1'])==bits(case['events'][0]['parameters']['1'])
  zero={s:read(family,s,'zero') for s in ['quarter','eighth']};q0,e0=zero['quarter'],zero['eighth']
  def quiet(start):
   z=q0[start:,1].astype(float)*4;longest=run=0
   for k in range(0,len(z),64):
    if np.max(abs(z[k:k+64]))>boundary:run=0
    else:run+=len(z[k:k+64]);longest=max(longest,run)
   return longest
  gate={'family':family,'right_scalar_exact':bool(np.array_equal(q0[a:b,1].view(np.uint32),(e0[a:b,1]*2).view(np.uint32))),
   'quarter_peak':float(np.max(abs(q0[a:b]))),'longest_quiet_frames_after_prime':quiet(24000),'longest_quiet_frames_postsettling':quiet(a),
   'right_unchanged_by_every_left_probe':True,'left_scalar_max_error':0.,'direct_bits_all_corroborated':True}
  for scalar in ['quarter','eighth']:
   z=zero[scalar];raw.append({'family':family,'scalar':scalar,'probe':'zero','raw_audio_sha256':hashlib.sha256(z.tobytes()).hexdigest(),'wav_sha256':sha(OUT/f'reference-{family}'/scalar/'zero.wav')})
  for off in d['pulse_offsets']:
   outputs={}
   for sign in ['positive','negative']:
    name=f'{sign}_{off+1:03d}'
    for scalar in ['quarter','eighth']:
     x=read(family,scalar,name);outputs[scalar,sign]=x
     raw.append({'family':family,'scalar':scalar,'probe':name,'raw_audio_sha256':hashlib.sha256(x.tobytes()).hexdigest(),'wav_sha256':sha(OUT/f'reference-{family}'/scalar/(name+'.wav'))})
     gate['right_unchanged_by_every_left_probe'] &= bool(np.array_equal(x[:,1].view(np.uint32),zero[scalar][:,1].view(np.uint32)))
     if scalar=='quarter':gate['quarter_peak']=max(gate['quarter_peak'],float(np.max(abs(x[a:b]))))
    q,e=outputs['quarter',sign],outputs['eighth',sign]
    diff=(q[T-1:,0].astype(float)-q0[T-1:,0])*4-(e[T-1:,0].astype(float)-e0[T-1:,0])*8
    gate['left_scalar_max_error']=max(gate['left_scalar_max_error'],float(np.max(abs(diff))))
   estimates=[]
   for scalar,gain in [('quarter',.25),('eighth',.125)]:
    for sign,sgn in [('positive',1),('negative',-1)]:
     v=(float(outputs[scalar,sign][T+off,0])-float(zero[scalar][T+off,0]))/(gain*A*sgn)
     estimates.append({'scalar':scalar,'sign':sign,'b0_unrounded':v,'b0_float':float(np.float32(v)),'b0_bits':bits(v)})
   odd=(float(outputs['quarter','positive'][T+off,0])-float(outputs['quarter','negative'][T+off,0]))/(2*.25*A)
   exact=len({e['b0_bits'] for e in estimates}|{bits(odd)})==1
   gate['direct_bits_all_corroborated'] &= exact
   rows.append({'family':family,'offset':off,'frame':T+off,'mod32':(T+off)%32,'estimates':estimates,
    'signed_odd_b0_float':float(np.float32(odd)),'signed_odd_b0_bits':bits(odd),'direct_bits_corroborated':exact})
  gate['all_pass']=gate['right_scalar_exact'] and gate['quarter_peak']<boundary and gate['longest_quiet_frames_after_prime']<d['rate'] and gate['longest_quiet_frames_postsettling']<d['rate'] and gate['right_unchanged_by_every_left_probe'] and gate['left_scalar_max_error']<=2e-17 and gate['direct_bits_all_corroborated']
  gates.append(gate)
  rr=[r for r in rows if r['family']==family];lookup={r['offset']:r for r in rr};increments=[]
  for r in rr:
   n=r['offset']
   if n-1 in lookup:
    increments.append({'later_offset':n,'bit_increment':r['signed_odd_b0_bits']-lookup[n-1]['signed_odd_b0_bits']})
  hypotheses=[]
  for phase in [0,1]:
   groups={}
   for r in increments:groups.setdefault((r['later_offset']-phase)//32,[]).append(r)
   group_rows=[{'group':k,'increments':v,'spread_bits':max(r['bit_increment'] for r in v)-min(r['bit_increment'] for r in v)} for k,v in groups.items()]
   tested=[r for r in group_rows if len(r['increments'])>=2]
   hypotheses.append({'phase':phase,'groups':group_rows,'groups_with_at_least2_differences':len(tested),'constant_integer_step_compatible':gate['all_pass'] and bool(tested) and all(r['spread_bits']==0 for r in tested),'rounded_linear_step_compatible':gate['all_pass'] and bool(tested) and all(r['spread_bits']<=1 for r in tested)})
  groups={}
  for r in rr:
   if r['offset']>=0:groups.setdefault(r['offset']//32,[]).append(r['signed_odd_b0_bits'])
  diags.append({'family':family,'isolated_interpretation_allowed':gate['all_pass'],'adjacent_increments':increments,'hypotheses':hypotheses,'held32_compatible':gate['all_pass'] and all(len(set(v))==1 for v in groups.values())})
 assert len(raw)==140
 dump(OUT/'RESULTS.json',{'scope':'Complete gate evidence plus fixed-position direct feedthrough; no coefficient formula, target/BW fitting or whole-plugin equivalence claim. Diagnostics become uninterpretable if isolation fails.','all_isolation_checks_pass':all(g['all_pass'] for g in gates),'gates':gates,'b0_trajectory':rows,'fixed_diagnostics':diags,'raw_audio_provenance':raw})
 with (OUT/'B0-TRAJECTORY.csv').open('w',newline='') as f:
  fields=['family','offset','frame','mod32','signed_odd_b0_float','signed_odd_b0_bits','direct_bits_corroborated'];w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
  for r in rows:w.writerow({k:r[k] for k in fields})
 check();dump(OUT/'FROZEN-AFTER.json',{'dependencies_unchanged':True,'execution_lock_sha256':sha(OUT/'EXECUTION-LOCK.json'),'files':{str(p.relative_to(OUT)):sha(p) for p in sorted(OUT.rglob('*')) if p.is_file() and p.name!='FROZEN-AFTER.json'}})
 print(json.dumps({'all_isolation_checks_pass':all(g['all_pass'] for g in gates),'gates':gates,'diagnostics':diags},indent=2),flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('stage',choices=['prepare','render','analyze']);globals()[p.parse_args().stage]()
