#!/usr/bin/env python3
"""Preregistered static settled-control history check, public audio only."""
import argparse, csv, hashlib, json, subprocess
from pathlib import Path
import numpy as np
from scipy.io import wavfile
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
HOST=ROOT/'measurements/refinement-v6-2026-12-15/unseen-full-plugin/frozen-host/FatstackRender'
REF=Path('/Library/Audio/Plug-Ins/VST3/SausageFattener.vst3')
BUNDLE=ROOT/'dist/0.2.6/FATSTACK.vst3'
PRODUCT='reference'
RATE=96000; PERIOD=4800; FINAL=384000; WINDOW=24000; FRAMES=2328000
COLORS=[0.,.04,.11,1.]; WAITS=[2,10,20]
FREQUENCIES=[20,40,80,160,320,640,1280,2560,5120,6720,10240,15360,20000]
BOUNDARY=float.fromhex('0x1.4f8bp-17')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def bits(x):return int(np.float32(x).view(np.uint32))
def name(c,h):return 'C'+str(c).replace('.','p')+'_'+h
def plans(product=None):
 product=PRODUCT if product is None else product
 cases=[]
 for c in COLORS:
  for history in ['static','fromlow','fromhigh','cycled']:
   initial=c if history in ['static','cycled'] else 0. if history=='fromlow' else 1.
   events=[]
   for index,frame in enumerate(range(48000,FINAL+1,48000)):
    value=c if frame==FINAL or history=='static' else initial if history in ['fromlow','fromhigh'] else float(index%2)
    events.append({'frame':frame,'parameters':{'1':value}})
   cases.append({'name':name(c,history),'parameters':{'0':0.,'1':initial,'2':.5},'events':events})
 if product=='fatstack':
  for case in cases:
   case['parameters']={'Output':.8,'Fatness':0.,'Color':case['parameters']['1'],'Gain':.5}
   for event in case['events']:event['parameters']={'Color':event['parameters']['1']}
 return {'cases':cases}
def prepare():
 assert not (OUT/'FROZEN-BEFORE.json').exists()
 OUT.mkdir(parents=True,exist_ok=True);folder=OUT/'inputs';folder.mkdir(exist_ok=True)
 rng=np.random.default_rng(2026121581);t=np.arange(PERIOD)/RATE
 phases=rng.uniform(-np.pi,np.pi,(2,len(FREQUENCIES)))
 period=np.column_stack([sum(np.sin(2*np.pi*f*t+phases[ch,k]) for k,f in enumerate(FREQUENCIES)) for ch in range(2)])
 period=(period*(.04/np.max(abs(period)))).astype(np.float32)
 audio=np.tile(period,(FRAMES//PERIOD,1));assert audio.shape==(FRAMES,2)
 for label,x in [('full',audio),('half',audio*np.float32(.5))]:wavfile.write(folder/(label+'.wav'),RATE,x)
 dump(OUT/'plan-reference.json',plans('reference'));dump(OUT/'plan-fatstack.json',plans('fatstack'))
 declaration={'scope':'Static settled-control history convergence under continuous periodic audio. No implication of audible/static target dependence is assumed. No candidate/source/LUT/target/BW fitting or device change.',
  'rate':RATE,'block':128,'warmup_cycles':0,'seed':2026121581,'period_frames':PERIOD,'frames':FRAMES,'seconds':FRAMES/RATE,
  'frequencies_hz':FREQUENCIES,'phases_radians':phases.tolist(),'input_peak_fs':.04,'input_control':'Exact float32 half amplitude; same periodic words and phase. Independent new plugin instance for every case/input.',
  'fixed_parameters':{'Fatness':0.,'Gain_normalized':.5},'final_colors':COLORS,'histories':['cold final requested before first audio; held throughout','up from0','down from1','four alternating0/1 events pairs ending in same final request at4s; initial final value'],
  'events':'All cases receive explicit Color setter at every .5s from.5 through4s, including unchanged values, with identical event/host splits. See exact product-specific plans.',
  'final_event_frame':FINAL,'windows':[{'wait_seconds':s,'start':FINAL+s*RATE,'end':FINAL+s*RATE+WINDOW,'length_frames':WINDOW,'input_phase':(FINAL+s*RATE)%PERIOD} for s in WAITS],
  'primary':'Complete unaligned/unscaled raw stereo final windows at2/10/20s after final request; compare every history to cold at same time and compare each history across waits. Full recordings retained separately. No gain fit, delay, latency correction, or startup exclusion to claim whole-plugin equality.',
  'diagnostics':'Per-tone amplitude and complex response differences are descriptive only. Report exact byte equality, maximum/RMS absolute difference and relative RMS, including both amplitude controls. No numeric tolerance establishes audibility or perceptual identity.',
  'gates':['Verify every manifest parameters, events, sample rate, buffer size and zero warmup. Verify all final requested Color float bits match.',
   'After initial .25s, every64-frame input/output stereo chunk peak remains above established activity boundary9.999959729611874e-6, for full and half input; retain minimum per channel and stereo. These are inferred activity conditions, not direct hidden-state observation.',
   'Every output sample after initial .25s has absolute value below.2FS. F0 and low peaks avoid expected compression/limiting; complete raw full/half exactpower2 residuals test linearity rather than assuming it.',
   'Report full-versus2*half complete postinitial and per-window raw differences. If exact scaling fails, preserve failures and do not assume a purely linear isolated interpretation. No retuned waveform or scope expansion under this lock.'],
  'finite_scope':'Only96kHz, these4final controls and4defined histories, this periodic signal and20s settling. Persistent numerical differences over these windows do not prove infinite-time target dependence or audibility; equality does not prove all possible settings/music/sample rates.',
  'recordings_per_product':32,'products':['SausageFattener1.4.1 publicVST3','FATSTACK0.2.6 actualARMVST3'],
  'endpoint_duplicates':'Final0 fromlow equals static; final1 fromhigh equals static. Intentional negativecontrols, not distinct transition cases.',
  'parameter_mapping':{'reference':{'Fatness_ID0':0.,'Color_ID1':'normalized0..1','Gain_ID2':.5},'fatstack':{'Fatness':'0normalized=0percent','Color':'normalizedc maps viaSDKfloat to0..100percent; normalizedrequestedbits pinned','Gain':'.5normalized=exact0dB','Output':'.8floatnormalized is nominal0dB. GenericJUCErange manifest text reports+3.5762786865234375e-7dB; own c6f value(index0) explicitly anchors this normalized representation of plain0 to exact0dB, so DSP output gain is unity. No output fitting.'}}}
 dump(OUT/'DECLARATION.json',declaration)
 deps=[Path(__file__),OUT/'DECLARATION.json',OUT/'plan-reference.json',OUT/'plan-fatstack.json',OUT/'PREPARATION-ATTEMPT1.json',HOST,REF/'Contents/MacOS/SausageFattener',
  ROOT/'measurements/refinement-v6-2026-12-15/candidate/Fatstack-v026.cpp',
  ROOT/'measurements/refinement-v6-2026-12-15/color-closed-loop/README.md',ROOT/'measurements/refinement-v6-2026-12-15/color-closed-loop/RESULTS.json']+sorted(folder.glob('*.wav'))
 assert sha(ROOT/'measurements/refinement-v6-2026-12-15/candidate/Fatstack-v026.cpp')=='c6f67baa4009195b02f52ef749c23173df394e5e8076b35b53e7954ca5ac9167'
 deps += [p for p in sorted(BUNDLE.rglob('*')) if p.is_file()]
 assert sha(BUNDLE/'Contents/MacOS/FATSTACK')=='0a162d987e0995a6db562529514728681937e189944463c2c4b5874569120e24'
 dump(OUT/'FROZEN-BEFORE.json',{'status':'BEFORE_ANY_NEW_REFERENCE_AUDIO','files':{str(p):sha(p) for p in deps}})
 print('Frozen32recordings:16cases×2fixedpower2inputs,2/10/20ssettledwindows.',flush=True)
def check():
 p=json.loads((OUT/'FROZEN-BEFORE.json').read_text())
 for f,h in p['files'].items():assert sha(f)==h,f
 return p
def render():
 check();dest=OUT/PRODUCT;assert not dest.exists()
 cmd=[str(HOST),'--plugin',str(REF if PRODUCT=='reference' else BUNDLE),'--input',str(OUT/'inputs'),'--output',str(dest),'--plan',str(OUT/f'plan-{PRODUCT}.json'),'--sample-rate',str(RATE),'--block-size','128']
 with (OUT/f'render-{PRODUCT}.log').open('w') as log:r=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT)
 check();dump(OUT/f'RENDER-PROVENANCE-{PRODUCT}.json',{'command':cmd,'returncode':r.returncode,'frozen_before_sha256':sha(OUT/'FROZEN-BEFORE.json'),'files':{str(p.relative_to(OUT)):sha(p) for p in sorted(dest.rglob('*')) if p.is_file()}})
 assert r.returncode==0
 print('Rendered32fixedreferenceWAVs.',flush=True)
def read(case,label):
 p=OUT/PRODUCT/case/(label+'.wav');sr,x=wavfile.read(p)
 assert sr==RATE and x.dtype==np.float32 and x.shape==(FRAMES,2) and np.isfinite(x).all(),str(p)
 return x
def metric(a,b):
 e=a.astype(np.float64)-b.astype(np.float64);rms=float(np.sqrt(np.mean(e*e)));ref=float(np.sqrt(np.mean(b.astype(np.float64)**2)))
 return {'max_abs_difference':float(np.max(abs(e))),'rms_difference':rms,'relative_rms_db':float(20*np.log10(max(rms,1e-300)/max(ref,1e-300))),
  'bitwise_equal':a.tobytes()==b.tobytes(),'equal_raw_samples':int(np.count_nonzero(a.view(np.uint32)==b.view(np.uint32))),'raw_samples':int(a.size)}
def chunks(x,start):
 z=abs(x[start:]);n=len(z)//64;z=z[:n*64].reshape(n,64,2)
 return {'minimum64frame_stereo_peak':float(np.min(np.max(z,axis=(1,2)))),'minimum64frame_left_peak':float(np.min(np.max(z[:,:,0],axis=1))),
  'minimum64frame_right_peak':float(np.min(np.max(z[:,:,1],axis=1))),'stereo_chunks_below_boundary':int(np.count_nonzero(np.max(z,axis=(1,2))<=BOUNDARY)),
  'left_chunks_below_boundary':int(np.count_nonzero(np.max(z[:,:,0],axis=1)<=BOUNDARY)),'right_chunks_below_boundary':int(np.count_nonzero(np.max(z[:,:,1],axis=1)<=BOUNDARY)),
  'peak':float(np.max(z)),'chunks':n}
def spectrum(a,b):
 fa=np.fft.rfft(a.astype(np.float64),axis=0);fb=np.fft.rfft(b.astype(np.float64),axis=0);out=[]
 for freq in FREQUENCIES:
  k=round(freq*len(a)/RATE);aa=fa[k];bb=fb[k]
  for ch in range(2):
   ratio=aa[ch]/bb[ch]
   out.append({'frequency_hz':freq,'channel':ch,'amplitude_delta_db':float(20*np.log10(abs(ratio))),
    'phase_delta_degrees':float(np.angle(ratio,deg=True)),'complex_difference_amplitude_fs':float(2*abs(aa[ch]-bb[ch])/len(a))})
 return out
def analyze():
 pin=check();provenance=json.loads((OUT/f'RENDER-PROVENANCE-{PRODUCT}.json').read_text())
 assert provenance['returncode']==0
 for p,h in provenance['files'].items():assert sha(OUT/p)==h,p
 inputs={}
 for label in ['full','half']:
  sr,x=wavfile.read(OUT/'inputs'/(label+'.wav'));assert sr==RATE;inputs[label]=chunks(x,24000)
 rows=[];times=[];gates=[];raw=[];complete=[];windows={}
 for case in plans()['cases']:
  cname=case['name'];meta=json.loads((OUT/PRODUCT/cname/'manifest.json').read_text())
  assert meta['sample_rate']==RATE and meta['buffer_size']==128 and meta['warmup_cycles']==0
  assert all(bits(meta['normalized_parameters'][k])==bits(v) for k,v in case['parameters'].items())
  assert len(meta['automation_events'])==len(case['events'])
  for a,b in zip(meta['automation_events'],case['events']):assert a['frame']==b['frame'] and all(bits(a['parameters'][k])==bits(v) for k,v in b['parameters'].items())
  assert all(bits(meta['automation_events'][-1]['parameters'][k])==bits(v) for k,v in case['events'][-1]['parameters'].items())
  arrays={s:read(cname,s) for s in ['full','half']}
  g={'case':cname,'output_activity':{s:chunks(x,24000) for s,x in arrays.items()},'power2_postinitial':metric(arrays['full'][24000:],arrays['half'][24000:]*np.float32(2)),'power2_windows':[]}
  for label,x in arrays.items():
   raw.append({'case':cname,'input':label,'wav_sha256':sha(OUT/PRODUCT/cname/(label+'.wav')),'raw_audio_sha256':hashlib.sha256(x.tobytes()).hexdigest(),'frames':len(x)})
   windows[cname,label]={s:x[FINAL+s*RATE:FINAL+s*RATE+WINDOW].copy() for s in WAITS}
  for s in WAITS:g['power2_windows'].append({'wait_seconds':s,**metric(windows[cname,'full'][s],windows[cname,'half'][s]*np.float32(2))})
  g['activity_and_headroom_pass']=all(z['left_chunks_below_boundary']==z['right_chunks_below_boundary']==0 and z['peak']<.2 for z in g['output_activity'].values())
  g['exact_power2_pass']=g['power2_postinitial']['bitwise_equal'] and all(z['bitwise_equal'] for z in g['power2_windows'])
  gates.append(g)
 for c in COLORS:
  for history in ['static','fromlow','fromhigh','cycled']:
   cname=name(c,history);cold=name(c,'static')
   for label in ['full','half']:
    for s in WAITS:
     x,y=windows[cname,label][s],windows[cold,label][s]
     rows.append({'final_color':c,'history':history,'input':label,'wait_seconds':s,'raw':metric(x,y),'tone_differences':spectrum(x,y)})
    for first,last in [(2,10),(10,20),(2,20)]:times.append({'final_color':c,'history':history,'input':label,'first_wait_seconds':first,'last_wait_seconds':last,'raw':metric(windows[cname,label][last],windows[cname,label][first])})
  # Full recording history contrasts are retained separately from static-window conclusions.
  for label in ['full','half']:
   cold=read(name(c,'static'),label)
   for h in ['fromlow','fromhigh','cycled']:complete.append({'final_color':c,'history':h,'input':label,'raw_complete':metric(read(name(c,h),label),cold)})
 summary={}
 for s in WAITS:
  rr=[r for r in rows if r['wait_seconds']==s and r['history']!='static' and r['input']=='full']
  summary[str(s)]={'noncold_full_cases':len(rr),'bitwise_equal_to_cold':sum(r['raw']['bitwise_equal'] for r in rr),'max_abs_difference':max(r['raw']['max_abs_difference'] for r in rr),
   'max_rms_difference':max(r['raw']['rms_difference'] for r in rr),'largest_absolute_tone_amplitude_delta_db':max(abs(t['amplitude_delta_db']) for r in rr for t in r['tone_differences'])}
 dump(OUT/f'RESULTS-{PRODUCT}.json',{'scope':'Static-specific raw windows at matching periodic signal phase, not full-plugin sample-equivalence or perceptual proof. Complete recording history differences are separate.','input_activity':inputs,'gates':gates,
  'all_activity_headroom_gates_pass':all(g['activity_and_headroom_pass'] for g in gates),'all_exact_power2_gates_pass':all(g['exact_power2_pass'] for g in gates),
  'window_summary':summary,'history_windows':rows,'within_history_convergence':times,'complete_history_contrasts':complete,'raw_provenance':raw})
 with (OUT/f'WINDOWS-{PRODUCT}.csv').open('w',newline='') as f:
  fields=['final_color','history','input','wait_seconds','max_abs_difference','rms_difference','relative_rms_db','bitwise_equal','equal_raw_samples','raw_samples'];w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
  for r in rows:w.writerow({**{k:r[k] for k in fields[:4]},**r['raw']})
 check();dump(OUT/f'FROZEN-AFTER-{PRODUCT}.json',{'all_frozen_dependencies_unchanged':True,'frozen_before_sha256':sha(OUT/'FROZEN-BEFORE.json'),'results_sha256':sha(OUT/f'RESULTS-{PRODUCT}.json'),'render_provenance_sha256':sha(OUT/f'RENDER-PROVENANCE-{PRODUCT}.json')})
 print(json.dumps({'window_summary':summary,'all_activity_headroom_gates_pass':all(g['activity_and_headroom_pass'] for g in gates),'all_exact_power2_gates_pass':all(g['exact_power2_pass'] for g in gates)},indent=2),flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('stage',choices=['prepare','render','analyze']);p.add_argument('--product',choices=['reference','fatstack'],default='reference');a=p.parse_args();PRODUCT=a.product;globals()[a.stage]()
