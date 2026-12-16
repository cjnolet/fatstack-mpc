#!/usr/bin/env python3
"""Independent readback of12saved conditions and callback/phase metadata."""
import hashlib,json,math
from pathlib import Path
import numpy as np
from scipy.io import wavfile
OUT=Path(__file__).resolve().parent
DATA=Path('/Users/cnolet/Documents/New project 2/FATSTACK-three-knob-benchmark-20261215-01a27bbe')
def sha(q):return hashlib.sha256(Path(q).read_bytes()).hexdigest()
def read(q):return json.loads(Path(q).read_text())
def dump(q,v):
 with q.open('x') as f:f.write(json.dumps(v,indent=2)+'\n')
def metric(a,b):
 d=a.astype(np.float64)-b.astype(np.float64);flat=d.reshape(-1);e=math.fsum(float(np.einsum('i,i->',flat[k:k+65536],flat[k:k+65536])) for k in range(0,len(flat),65536))
 mag=np.abs(d);where=divmod(int(mag.argmax()),2);nonzero=np.any(d!=0,axis=1);over=np.any(mag>1e-6,axis=1)
 return {'max_FS':float(mag.max()),'RMS_FS':math.sqrt(e/a.size),'different_words':int(np.count_nonzero(a.view(np.uint32)!=b.view(np.uint32))),
  'words':int(a.size),'maximum_frame_channel':list(where),'first_numeric_difference_frame':int(nonzero.argmax()) if nonzero.any() else None,
  'first_over_1e_minus6_frame':int(over.argmax()) if over.any() else None}
def check(a,b):
 for k,v in a.items():
  if k=='RMS_FS':assert math.isclose(v,b[k],rel_tol=5e-13,abs_tol=1e-27)
  else:assert v==b[k],k
def windows(a,b,p,r):
 q={'complete':(0,len(a)),'first512live':(p,p+512),'first100mslive':(p,p+round(.1*r)),'post100ms':(p+round(.1*r),len(a))}
 if p:q['prefix']=(0,p)
 return {k:metric(a[x:y],b[x:y]) for k,(x,y) in q.items()}
def main():
 freeze=read(OUT/'FROZEN-BEFORE.json');done=read(OUT/'COMPLETION.json')
 pins=freeze['files']|done['outputs']|{str(OUT/n):sha(OUT/n) for n in ['RATE-CORRECTED-METADATA.json','RATE-CORRECTION-RECEIPT.json']}
 dump(OUT/'READBACK-AUDIT-BEFORE.json',{'auditor_sha256':sha(Path(__file__)),'files':pins})
 for q,h in pins.items():assert sha(Path(q))==h,q
 jobs=read(OUT/'SELECTION.json')['rows'];result=read(OUT/'PRIMARY-AND-CONTRASTS.json');reported={r['job']:r for r in result['primary']}
 metadata={r['job']:r for r in read(OUT/'RATE-CORRECTED-METADATA.json')['rows']};sampletable={r['job']:r['first512_live'] for r in read(OUT/'FIRST512-LIVE-SAMPLES.json')['rows']}
 audio={};inputs={}
 for j in jobs:
  rate,x=wavfile.read(Path(j['inputs'])/'probe.wav');assert rate==j['rate'];inputs[j['key']]=x
  for role in ['reference','fatstack']:
   r,a=wavfile.read(DATA/'renders'/role/j['key']/j['case']/'probe.wav');assert r==rate and a.shape==x.shape and a.dtype==np.float32 and np.isfinite(a).all();audio[j['key'],role]=a
   assert np.array_equal(np.array(sampletable[j['key']][role],np.float32),a[j['prefix']:j['prefix']+512])
  computed=windows(audio[j['key'],'fatstack'],audio[j['key'],'reference'],j['prefix'],rate)
  for k,v in computed.items():check(v,reported[j['key']]['metrics'][k])
  assert np.array_equal(np.array(sampletable[j['key']]['input'],np.float32),x[j['prefix']:j['prefix']+512])
  # Independent callback boundary walk, no DSP/filter/control arithmetic.
  events=[e['frame'] for e in j['events']];start=0;event=0;calls=[];firsthot=None
  while start<j['prefix']+512:
   while event<len(events) and events[event]==start:event+=1
   end=min(start+j['block'],j['frames'],events[event] if event<len(events) else j['frames'])
   calls.append((start,end))
   for i in range(start,end,64):
    z=min(i+64,end)
    if firsthot is None and np.any(np.max(abs(x[i:z]),axis=1)>float.fromhex('0x1.4f8bp-17')):firsthot=i
   start=end
  m=metadata[j['key']];assert firsthot==m['source_raw_activation_HP1_hot_chunk_start_global']
  assert m['prefix_mod32']==j['prefix']%32 and m['prefix_mod_block']==j['prefix']%j['block']
  assert m['canonical_HP_has_32_sample_ramp']==(rate==44100)
  for k in m['live_first512_phase_metadata']:
   frame=j['prefix']+k['live_frame'];call=next(a for a,b in calls if a<=frame<b)
   assert k['global_phase32']==frame%32 and k['callback_phase32']==(frame-call)%32
   if rate==44100:assert k['source_HP1_phase_from_raw_chunk_only']==min(32,max(frame-firsthot,0))
   else:assert k['source_HP1_phase_from_raw_chunk_only'] is None
 for c in result['contrasts']:
  if c['kind']=='block128_vs63':
   a=next(j for j in jobs if j['rate']==c['rate'] and j['history']==c['history'] and j['block']==128)
   b=next(j for j in jobs if j['rate']==c['rate'] and j['history']==c['history'] and j['block']==63)
   assert inputs[a['key']].tobytes()==inputs[b['key']].tobytes()
   got=windows(audio[a['key'],c['role']],audio[b['key'],c['role']],a['prefix'],a['rate'])
  else:
   a=next(j for j in jobs if j['rate']==c['rate'] and j['history']=='immediate' and j['block']==c['block'])
   b=next(j for j in jobs if j['rate']==c['rate'] and j['history']=='delayed' and j['block']==c['block'])
   assert inputs[a['key']].tobytes()==inputs[b['key']][b['prefix']:].tobytes()
   got=windows(audio[a['key'],c['role']],audio[b['key'],c['role']][b['prefix']:],0,a['rate'])
  for k,v in got.items():check(v,c['metrics'][k])
 for q,h in pins.items():assert sha(Path(q))==h,q
 dump(OUT/'READBACK-AUDIT.json',{'status':'PASS','all12complete_raw_and_all24_rolecontrast_metricgroups_recomputed':True,
  'all_first512samples_and_callback_global_localphase_metadata_reconstructed':True,
  'canonical_HP1phase_only_at44100_rate_correction_verified':True,'all_frozen_originals_and_correction_files_unchanged':True,
  'independence':'Chunkedcompensatedenergy and separatecallbackwalk; noDSP/filtermodel/library/render.',
  'no_reference_or_model_audio_product_Git_UI_device_or_holdout_action':True})
 print('READBACK AUDIT PASS')
if __name__=='__main__':main()
