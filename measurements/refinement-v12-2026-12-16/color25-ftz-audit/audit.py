#!/usr/bin/env python3
"""Independent successor auditor after preserved known-native failure; no DSP/renderer path."""
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
sys.dont_write_bytecode=True
import independent_ftz as fm
m=fm.m
OUT=Path(__file__).resolve().parent;STUDY=OUT.parent/'color25-direct-ftz';PRIOR=OUT.parent/'color25-direct';PRIOR_AUDIT=OUT.parent/'color25-direct-audit'
SOURCE_FREEZE=json.loads((OUT/'SUCCESSOR-BINDING.json').read_text())['physical_freeze_sha256']
RATE=96000;N=16384;SUFFIX=256421;THRESHOLD=float.fromhex('0x1.4f8bp-17')
PROBES={'zero.wav':0.,'positive_full.wav':2**-17,'negative_full.wav':-2**-17,'positive_half.wav':2**-18,'negative_half.wav':-2**-18}
GAINS={'quarter':(1051352957,.25),'eighth':(1048518316,.125)}
ROLES=['native-h2','h2-arm64','reference']
def sha(q):return hashlib.sha256(Path(q).read_bytes()).hexdigest()
def read(q):return json.loads(Path(q).read_text())
def dump(q,x):
 def scalar(x):
  if isinstance(x,np.generic):return x.item()
  raise TypeError(type(x).__name__)
 with Path(q).open('x') as f:f.write(json.dumps(x,indent=2,allow_nan=False,default=scalar)+'\n')
def verify(files):
 for q,h in files.items():assert sha(q)==h,q
def jobs():return read(STUDY/'JOBS.json')['jobs']
def records():return [dict(j,case=s,probe=p,key=j['name']+'/'+s+'/'+p) for j in jobs() for s in GAINS for p in j['probes']]
def load(q,j):
 rate,a=wavfile.read(q);assert rate==RATE and a.dtype==np.float32 and a.shape==(j['frames'],2) and np.isfinite(a).all(),str(q)
 return np.ascontiguousarray(a)
def same(a,b):return np.array_equal(np.asarray(a,np.float32).view(np.uint32),np.asarray(b,np.float32).view(np.uint32))
def calls(count,event):
 out=[];begin=0;i=0
 while begin<count:
  end=min(count,begin+128,event if begin<event else count)
  out.append((begin,end,-1 if i%2==0 else 1));begin=end;i+=1
 return out
def phase(j):
 out=np.empty(N,np.int8)
 for a,b,s in calls(j['frames'],j['prefix']+168000):
  low=max(a,j['onset']);high=min(b,j['window_end'])
  if high>low:out[low-j['onset']:high-j['onset']]=s
 return out
def preflight():
 assert sha(STUDY/'FROZEN-BEFORE.json')==SOURCE_FREEZE
 lock=read(STUDY/'FROZEN-BEFORE.json');verify(lock['files'])
 assert lock['conditions_per_role']==24
 assert lock['old_failed_gate_unchanged'] and lock['native_predictions_known_and_reused_unchanged']
 assert lock['new_actual_H2_or_reference_absent'] and lock['all_tail_words_and_arithmetic_ambiguities_retained']
 assert lock['raw_source_sha256']=='094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b'
 assert lock['no_coefficient_extraction_or_runtime_Git_UI_device_change']
 priorfreeze=read(PRIOR/'FROZEN-BEFORE.json')
 assert priorfreeze['oldV11_C1_eligibility_remains_false'] and priorfreeze['coefficient_extraction_authorized'] is False
 assert sha(PRIOR/'FROZEN-BEFORE.json')=='474ffbaa95549a2b406a41f99f16d14124cc1b2a2048f1e60a037f4a2506fca4'
 assert read(PRIOR_AUDIT/'AUDIT-native-h2.json')['role_reports']['native-h2']['all_pass'] is False
 assert read(PRIOR/'NATIVE-PREDICTIONS-FROZEN.json')['gates']['all_pass'] is False
 for name in ['JOBS.json','INPUTS.json','ARTIFACT-LOCK.json','CALL-PHASE.json','GAIN-MAPPING.json']:assert (STUDY/name).read_bytes()==(PRIOR/name).read_bytes(),name
 protocol=read(STUDY/'PROTOCOL.json');assert protocol['predecessor']['failed_gate_remains_false']
 assert protocol['conditions']['main']==20 and protocol['conditions']['negative']==4
 assert protocol['main_predicates']['arithmetic_models']==list(fm.MODELS)
 assert sha(PRIOR/'NATIVE-PREDICTIONS-FROZEN.json')==protocol['predecessor']['failed_native_receipt_sha256']
 assert sha(PRIOR/'NATIVE-FAILURE.json')==protocol['predecessor']['failure_sha256']
 mathreview=read(OUT/'MATH-REVIEW.json');assert mathreview['status']=='PASS'
 assert mathreview['producer_math_freeze_sha256']==sha(OUT.parent/'color25-ftz-math'/'FROZEN-BEFORE-MATH.json')
 verify(read(OUT/'MATH-REVIEW-v2-DECLARED-BEFORE.json')['files'])
 synthetic=read(OUT/'SYNTHETIC-CHECK.json');assert synthetic['status']=='PASS' and synthetic['scalar_cases']==23
 for name,value in synthetic['files'].items():
  q=Path(name)
  if q==OUT/'independent_ftz.py':q=OUT/'independent_ftz-synthetic-check-version.py.txt'
  assert sha(q)==value
 assert fm.self_check()['status']=='PASS'
 assert m.self_check()['known_public_quarter_eighth_bins']
 js=jobs();assert [j['name'] for j in js]==['main-cold','negative-cold','main-silent-first','negative-silent-first']
 t=np.arange(SUFFIX,dtype=np.float64)/RATE
 right=(np.where(np.arange(SUFFIX)<24000,.03125,9.8e-6)*np.sin(2*np.pi*117.04457092285156*t+.37)).astype(np.float32)
 items=[];inputs={}
 for j in js:
  assert j['prefix'] in [0,768000] and j['frames']==j['prefix']+SUFFIX and j['rate']==RATE and j['block']==128
  assert j['onset']==j['prefix']+240000 and j['prime_end']==j['prefix']+24000 and j['window_end']==j['onset']+N
  expected=list(PROBES) if j['kind']=='main' else ['zero.wav'];assert j['probes']==expected
  assert {q.name for q in Path(j['input']).iterdir()}==set(expected)
  for probe in expected:
   x=load(Path(j['input'])/probe,j);inputs[j['name'],probe]=x
   assert np.all(x[:j['prefix']].view(np.uint32)==0) and same(x[j['prefix']:,1],right)
   nonzero=np.flatnonzero(x[:,0]);assert nonzero.tolist()==([] if PROBES[probe]==0 else [j['onset']])
   assert m.word(x[j['onset'],0])==m.word(PROBES[probe])
   assert float(abs(x[j['prime_end']:]).max())<THRESHOLD
   items.append({'job':j['name'],'probe':probe,'frames':j['frames'],'input_sha256':sha(Path(j['input'])/probe),
    'raw_audio_sha256':hashlib.sha256(x.tobytes()).hexdigest(),'positive_zero_prefix':True,'exact_declared_sine_and_probe':True,'postprime_raw_subthreshold':True})
  for role,key in [('h2-arm64','own_plan'),('reference','reference_plan')]:
   plan=read(j[key])['cases'];assert [r['name'] for r in plan]==list(GAINS)
   for c,(scalar,(word,gain)) in zip(plan,GAINS.items()):
    color=.25 if j['kind']=='main' else 0.;n=m.value(word)
    expected={'Output':.8,'Fatness':0.,'Color':color,'Gain':n} if role=='h2-arm64' else {'0':0.,'1':color,'2':n}
    assert set(c['parameters'])==set(expected) and all(m.word(c['parameters'][k])==m.word(v) for k,v in expected.items())
    assert c['events']==[{'frame':j['prefix']+168000,'parameters':{'Gain' if role=='h2-arm64' else '2':n}}]
    native=next(x for x in j['native_calls'] if x['case']==scalar)
    assert same(native['initial'],[.8,0,color,n]) and native['event_frames']==[j['prefix']+168000]
    assert same(native['event_values'],[native['initial']])
    assert m.gain_mapping(word)[1]==m.word(gain)
 for kind in ['main','negative']:
  for probe in (PROBES if kind=='main' else ['zero.wav']):assert inputs[kind+'-cold',probe].tobytes()==inputs[kind+'-silent-first',probe][768000:].tobytes()
 for history in ['cold','silent-first']:
  a=next(j for j in js if j['name']=='main-'+history);b=next(j for j in js if j['name']=='negative-'+history)
  assert sha(Path(a['input'])/'zero.wav')==sha(Path(b['input'])/'zero.wav')
 public=read(STUDY/'CALL-PHASE.json')
 for c in public['histories']:
  j=next(j for j in js if j['kind']=='main' and j['history']==c['history']);spans=calls(j['frames'],j['prefix']+168000)
  assert c['process_calls']==len(spans) and c['prefix_calls']==(6000 if j['prefix'] else 0)
  observed=[{'begin':a,'end':b,'call_index':i,'floor_sign':s} for i,(a,b,s) in enumerate(spans) if b>j['onset'] and a<j['window_end']]
  assert observed==c['probe_intersecting_calls']
 return {'status':'PASS','physical_freeze_sha256':SOURCE_FREEZE,'all_source_input_plan_artifact_pins_verified':True,'pin_count':len(lock['files']),'known_native_predecessor_failed_unchanged':True,
  'conditions_per_role':24,'main':20,'C0_negative':4,'input_rows':items,'quarter_eighth_public_bins_independently_confirmed':True,
  'all_actual_host_call_phases_and_prefix_parity_verified':True,'no_DSP_plugin_library_or_new_audio':True,
  'causal_scope':'Common-coordinate/timeout/bypass predicates support an operational model under inherited stage topology; they do not directly observe private HP/Gain states.'}
def freeze():
 assert not (STUDY/'renders').exists() and not (STUDY/'ROOT-GO.json').exists()
 assert not (PRIOR/'renders'/'h2-arm64').exists() and not (PRIOR/'renders'/'reference').exists()
 review=preflight();dump(OUT/'PREPARATION-REVIEW.json',review)
 paths=[Path(__file__),OUT/'independent_ftz.py',OUT/'SUCCESSOR-BINDING.json',OUT/'PREPARATION-REVIEW.json',
  PRIOR_AUDIT/'exact_cells.py',PRIOR_AUDIT/'AUDITOR-FROZEN-BEFORE-OUTPUT.json',PRIOR_AUDIT/'AUDIT-native-h2.json',PRIOR_AUDIT/'NATIVE-AUDIT-SUMMARY.json',PRIOR_AUDIT/'SOURCE-FZ-MODE.json',
  OUT/'SYNTHETIC-EXPANDED-DECLARED-BEFORE.json',OUT/'SYNTHETIC-SDK-RETRY-DECLARED-BEFORE.json',OUT/'SYNTHETIC-BUILT-BEFORE-EXECUTION.json',OUT/'SYNTHETIC-RESULT.json',OUT/'SYNTHETIC-CHECK.json',
  OUT/'synthetic_fp_mode.cpp',OUT/'synthetic_fp_mode',OUT/'SYNTHETIC-BUILD-FAILURE-1.json',OUT/'check_synthetic.py',OUT/'independent_ftz-synthetic-check-version.py.txt',OUT/'MIN-NORMAL-BOUNDARY-CORRECTION.json',
  OUT/'MATH-REVIEW-DECLARED-BEFORE.json',OUT/'MATH-REVIEW-FAILURE-1.json',OUT/'review_math.py',OUT/'MATH-REVIEW-v2-DECLARED-BEFORE.json',OUT/'review_math_v2.py',OUT/'MATH-REVIEW.json',
  STUDY/'FROZEN-BEFORE.json',STUDY/'PROTOCOL.json',STUDY/'JOBS.json',STUDY/'INPUTS.json',STUDY/'ARTIFACT-LOCK.json',STUDY/'prepare.py',STUDY/'predicates.py',STUDY/'driver.py',STUDY/'CALL-PHASE.json']
 dump(OUT/'AUDITOR-FROZEN-BEFORE-ACTUAL.json',{'status':'INDEPENDENT_SUCCESSOR_AUDITOR_FROZEN_AFTER_KNOWN_NATIVE_BEFORE_ACTUAL',
  'physical_freeze_sha256':SOURCE_FREEZE,'files':{str(q):sha(q) for q in paths},'successor_adoption_and_actual_outputs_and_GO_absent':True,
  'chronology':'Old native outputs/failure are known and preserved. New successor uses them unchanged by explicit adoption; no blind-native claim. No actual H2/reference output exists.',
  'exact_predicates':'Three independently implemented exact rational cells plus complete symbolic Float rank intervals; a SINGLE role-global model intersection. Signedzero/subnormal/FTZ/minimum-normal boundary ambiguity and strict interior-normal criteria retained. C0 ONE global b only, none selected/applied.',
  'scope':'No renderer/DSP/plugin load, kernel/coefficient extraction, forced LTI, fitted bias, source/Git/UI/device or holdout action.',
  'metrics':'Complete raw stereo/perchannel/windows/ordered words, known suffix comparisons, raw/even and matched-zero diagnostics; no output correction.',
  'legacy_V11_eligibility_false_unchanged':True,'numeric_comparison':'Exact max/words/gates/cells and complete Float endpoint/count comparisons. RMS rtol5e-13 atol1e-27; dB atol2e-10 for compensated summation.'})
 print('SUCCESSOR_AUDITOR_FREEZE',sha(OUT/'AUDITOR-FROZEN-BEFORE-ACTUAL.json'),flush=True)
def energy(x):
 x=np.ravel(x);return math.fsum(float(np.einsum('i,i->',x[k:k+65536],x[k:k+65536])) for k in range(0,len(x),65536))
def metric(a,b):
 d=a.astype(np.float64)-b.astype(np.float64);v=np.abs(d);rms=math.sqrt(energy(d)/a.size);rr=math.sqrt(energy(b.astype(np.float64))/a.size)
 au=a.view(np.uint32);bu=b.view(np.uint32);ar=np.where(au&0x80000000,~au,au^0x80000000).astype(np.int64);br=np.where(bu&0x80000000,~bu,bu^0x80000000).astype(np.int64)
 return {'max_FS':float(v.max()),'RMS_FS':rms,'reference_RMS_FS':rr,'relative_RMS_db':20*math.log10(rms/rr) if rms and rr else None,
  'equal_words':int(np.count_nonzero(au==bu)),'words':int(a.size),'byte_exact':a.tobytes()==b.tobytes(),
  'max_ordered_float_word_distance_including_zeros':int(np.max(abs(ar-br))),
  'count_above_1e_minus6':int(np.count_nonzero(v>1e-6)),'passes_1e_minus6':bool(v.max()<=1e-6),
  'maximum_frame_channel':list(map(int,np.unravel_index(v.argmax(),v.shape)))}
def check_metric(a,b):
 for k,v in a.items():
  if k in ['RMS_FS','reference_RMS_FS','relative_RMS_db']:
   assert (v is None and b[k] is None) or (v is not None and b[k] is not None and math.isclose(v,b[k],rel_tol=5e-13,abs_tol=2e-10 if k=='relative_RMS_db' else 1e-27)),k
  else:assert v==b[k],k
def streaks(peaks):
 quiet=largest=0
 for peak in peaks:quiet=quiet+64 if peak<=THRESHOLD else 0;largest=max(largest,quiet)
 return largest
def show_equal(a,b):
 if a is None or b is None:return a is None and b is None
 return all(a[k]==b[k] for k in ['low_exact','high_exact','low_closed','high_closed'])
def gates(role,arrays):
 flags={k:True for k in ['postprime_raw_inputs_below_HP_boundary','main_complete_right_invariance','main_probe_right_quarter_twice_eighth_words',
  'main_probe_common_coordinate_under_ONE_global_arithmetic_model','main_quarter_probe_stereo_below_boundary','main_conditional_preGain_activity','main_quarter_downstream_quiet_timeout',
  'negative_probe_quarter_eighth_words_equal','negative_probe_stereo_below_boundary','negative_bypass_model']}
 words=[];cells={};activity=[];negative=[];legacy=[];globalb=m.old_A_cell();bconstraints={};bdetails=[];firstempty=None;globalmodels=set(fm.MODELS)
 for j in jobs():
  w=slice(j['onset'],j['window_end']);x=load(Path(j['input'])/'zero.wav',j)
  for probe in j['probes']:flags['postprime_raw_inputs_below_HP_boundary'] &= bool(np.max(abs(load(Path(j['input'])/probe,j)[j['prime_end']:]))<THRESHOLD)
  q=arrays[j['name'],'quarter','zero.wav'];e=arrays[j['name'],'eighth','zero.wav']
  if j['kind']=='negative':
   flags['negative_probe_quarter_eighth_words_equal'] &= q[w].tobytes()==e[w].tobytes()
   flags['negative_probe_stereo_below_boundary'] &= max(float(abs(q[w]).max()),float(abs(e[w]).max()))<THRESHOLD
   raw_exact=all(a[w].tobytes()==x[w].tobytes() for a in [q,e]);negative.append({'job':j['name'],'raw_exact':raw_exact})
   if role!='reference':flags['negative_bypass_model'] &= raw_exact
   else:
    signs=phase(j)
    for scalar in GAINS:
     a=arrays[j['name'],scalar,'zero.wav'][w];bad=[];local=m.old_A_cell()
     for i in range(N):
      for ch in range(2):
       raw=m.word(x[j['onset']+i,ch]);obs=m.word(a[i,ch]);s=int(signs[i]);key=f'{raw:08x}/{obs:08x}/{s:+d}'
       if key not in bconstraints:bconstraints[key]=m.c0_bias_cell(raw,obs,s)
       c=bconstraints[key]
       if m.intersect(m.old_A_cell(),c) is None:bad.append([i,ch,key])
       local=m.intersect(local,c);globalb=m.intersect(globalb,c)
       if globalb is None and firstempty is None:firstempty={'job':j['name'],'scalar':scalar,'probe_offset':i,'channel':ch,'constraint_key':key}
     bdetails.append({'job':j['name'],'scalar':scalar,'prior_incompatible_offsets':bad,'local_unsigned_b_interval':m.show(local),'samples':int(a.size)})
   continue
  for scalar,(word,gain) in GAINS.items():
   z=arrays[j['name'],scalar,'zero.wav'];a=z[j['prime_end']:j['window_end'],1].astype(np.float64)/gain
   peaks=np.max(abs(a).reshape((-1,64)),axis=1);longest=streaks(peaks)
   flags['main_conditional_preGain_activity'] &= longest<RATE
   stereo=z[j['prime_end']:j['onset']];pk=np.max(abs(stereo).reshape((-1,64,2)),axis=(1,2));trailing=0
   for peak in pk[::-1]:
    if peak>=THRESHOLD:break
    trailing+=64
   if scalar=='quarter':flags['main_quarter_downstream_quiet_timeout'] &= trailing>=RATE
   activity.append({'job':j['name'],'scalar':scalar,'longest_quiet_frames':longest,'observed_stereo_trailing_strictquiet_frames':trailing})
   responses={probe:(arrays[j['name'],scalar,probe][w,0].astype(np.float64)-z[w,0].astype(np.float64))/gain for probe in PROBES}
   for probe in PROBES:
    y=arrays[j['name'],scalar,probe]
    flags['main_complete_right_invariance'] &= y[:,1].tobytes()==z[:,1].tobytes()
    if scalar=='quarter':flags['main_quarter_probe_stereo_below_boundary'] &= float(abs(y[w]).max())<THRESHOLD
   for name,d in [('sign_full',responses['positive_full.wav']+responses['negative_full.wav']),('sign_half',responses['positive_half.wav']+responses['negative_half.wav']),
    ('positive_full_half',responses['positive_full.wav']-2*responses['positive_half.wav']),('negative_full_half',responses['negative_full.wav']-2*responses['negative_half.wav'])]:
    legacy.append({'job':j['name'],'scalar':scalar,'diagnostic':name,'max_FS':float(abs(d).max()),'RMS_FS':math.sqrt(energy(d)/len(d)),
     'passes_legacy_statistic':bool(abs(d).max()<=2e-17),'unchanged_legacy_limit_FS':2e-17,'not_a_new_eligibility_gate':True})
  for probe in PROBES:
   a=arrays[j['name'],'quarter',probe][w];b=arrays[j['name'],'eighth',probe][w]
   right=a[:,1].tobytes()==np.asarray(2*b[:,1],np.float32).tobytes();flags['main_probe_right_quarter_twice_eighth_words'] &= right
   bad=[];unresolved=[]
   for i in range(N):
    for ch in range(2):
     qa=m.word(a[i,ch]);eb=m.word(b[i,ch]);key=f'{qa:08x}/{eb:08x}'
     if key not in cells:cells[key]=fm.pair(qa,eb)
     c=cells[key]
     if not c['surviving_models']:bad.append([i,ch,key])
     globalmodels.intersection_update(c['surviving_models'])
     if c['boundary_or_underflow_ambiguity']:unresolved.append([i,ch,key])
   flags['main_probe_common_coordinate_under_ONE_global_arithmetic_model'] &= not bad
   words.append({'job':j['name'],'probe':probe,'right_quarter_twice_eighth_words':right,'stereo_word_pairs':int(a.size),'incompatible_offsets':bad,'unresolved_precision_offsets':unresolved})
 flags['main_probe_common_coordinate_under_ONE_global_arithmetic_model'] &= bool(globalmodels)
 if role=='reference':flags['negative_bypass_model'] &= globalb is not None
 return {'role':role,'passes':{k:bool(v) for k,v in flags.items()},'all_pass':all(flags.values()),'word_rows':words,'cells':cells,
  'global_surviving_main_arithmetic_models':sorted(globalmodels),'activity':activity,'negative':negative,'global_b':m.show(globalb) if role=='reference' else None,'b_records':bdetails,
  'b_cells':{k:m.show(v) for k,v in bconstraints.items()},'first_empty_b':firstempty,'legacy':legacy,
  'no_bias_selected_or_applied':True,'coefficient_extraction_authorized':False}
def compare_pair(ours,theirs):
 assert ours['surviving_models']==theirs['surviving_models']
 assert ours['boundary_or_underflow_ambiguity']==theirs['boundary_or_underflow_ambiguity']
 assert set(ours['models'])==set(theirs['models'])==set(fm.MODELS)
 for mode,a in ours['models'].items():
  b=theirs['models'][mode];v=a['Float_preimage']
  assert a['real_compatible']==b['real_compatible'] and a['Float_compatible']==b['float_compatible']
  assert show_equal(a['common_real_cell'],b['real_interval'])
  assert v['count']==b['float_word_count']
  assert b['float_rank_intervals']==([] if not v['count'] else [[v['first_rank'],v['last_rank']]])
  assert b['float_interval_endpoint_bits']==([] if not v['count'] else [[int(v['first_word'],16),int(v['last_word'],16)]])
  assert b['no_interval_member_selected'] and b['daz32_options_equivalent']==(mode!='gradual')
def compare_gates(ours,theirs):
 assert ours['passes']==theirs['passes'] and ours['all_pass']==theirs['all_pass']
 assert ours['word_rows']==theirs['main_word_rows']
 assert set(ours['cells'])==set(theirs['main_word_pair_cells'])
 assert ours['global_surviving_main_arithmetic_models']==theirs['global_surviving_main_arithmetic_models']
 for key,c in ours['cells'].items():
  compare_pair(c,theirs['main_word_pair_cells'][key])
 for a,b in zip(ours['activity'],theirs['conditional_activity_traces']):
  assert a['job']==b['job'] and a['scalar']==b['scalar'] and a['longest_quiet_frames']==b['conditional_preGain_right']['longest_quiet_frames']
  assert a['observed_stereo_trailing_strictquiet_frames']==b['observed_stereo_trailing_strictquiet_frames']
 assert len(ours['legacy'])==len(theirs['legacy_sign_half_diagnostics'])
 for a,b in zip(ours['legacy'],theirs['legacy_sign_half_diagnostics']):
  assert a['max_FS']==b['max_FS'] and a['passes_legacy_statistic']==b['passes_legacy_statistic']
  assert math.isclose(a['RMS_FS'],b['RMS_FS'],rel_tol=5e-13,abs_tol=1e-27)
 if ours['role']=='reference':
  b=theirs['negative_floor_model'];assert bool(ours['global_b'])==b['ONE_global_unsigned_b_exists'] and b['no_b_value_selected']
  assert show_equal(ours['global_b'],b['global_unsigned_b_interval']) and ours['first_empty_b']==b['first_empty_intersection']
  assert len(ours['b_records'])==len(b['records'])
  for x,y in zip(ours['b_records'],b['records']):
   assert all(x[k]==y[k] for k in ['job','scalar','prior_incompatible_offsets','samples'])
   assert show_equal(x['local_unsigned_b_interval'],y['local_unsigned_b_interval'])
  assert set(ours['b_cells'])==set(b['constraint_cells']) and all(show_equal(v,b['constraint_cells'][k]) for k,v in ours['b_cells'].items())
def cell_activity(arrays):
 diagnostics=[]
 def bounds(a,scale):
  prev=np.nextafter(a,np.float32(-np.inf)).astype(np.float64);nxt=np.nextafter(a,np.float32(np.inf)).astype(np.float64);x=a.astype(np.float64)
  low=(prev+x)*(.5*scale);high=(x+nxt)*(.5*scale);u=a.view(np.uint32);closed=(u&1)==0
  low=np.where(u==0,0.,low);high=np.where(u==0x80000000,0.,high)
  return low,high,closed
 for j in jobs():
  if j['kind']!='main':continue
  q=arrays[j['name'],'quarter','zero.wav'][j['prime_end']:j['window_end'],1];e=arrays[j['name'],'eighth','zero.wav'][j['prime_end']:j['window_end'],1]
  al,ah,ac=bounds(q,4);bl,bh,bc=bounds(e,8);low=np.maximum(al,bl);high=np.minimum(ah,bh)
  lc=((low!=al)|ac)&((low!=bl)|bc);hc=((high!=ah)|ac)&((high!=bh)|bc)
  valid=(low<high)|((low==high)&lc&hc)
  hot=valid&((low>THRESHOLD)|((low==THRESHOLD)&~lc)|(high< -THRESHOLD)|((high== -THRESHOLD)&~hc))
  quiet=valid&(low>=-THRESHOLD)&(high<=THRESHOLD);amb=valid&~hot&~quiet
  chunkhot=hot.reshape((-1,64)).any(axis=1);maxrun=run=0
  for h in chunkhot:run=0 if h else run+64;maxrun=max(maxrun,run)
  diagnostics.append({'job':j['name'],'begin':j['prime_end'],'end':j['window_end'],
   'incompatible_sample_offsets':np.flatnonzero(~valid).tolist(),'threshold_ambiguous_sample_offsets':np.flatnonzero(amb).tolist(),
   'chunks_without_definite_hot_longest_frames':maxrun,'conditional_activity_corrob_if_common_coordinate_holds':maxrun<RATE,
   'non_gating_and_not_private_state_observation':True})
 return diagnostics
def metadata(role,lock):
 result=[]
 for j in jobs():
  plan=read(j['reference_plan' if role=='reference' else 'own_plan'])['cases']
  for c in plan:
   folder=STUDY/'renders'/role/j['name']/c['name'];a=read(folder/'manifest.json')
   assert Path(a['plugin']).resolve()==Path(lock['bindings']['reference_bundle' if role=='reference' else 'h2_bundle']).resolve()
   assert a['plugin_name']==('SausageFattener' if role=='reference' else 'Fatstack') and a['plugin_version']==('1.4.1.0' if role=='reference' else '0.2.9')
   assert a['host']=='JUCE 8.0.12' and a['sample_rate']==RATE and a['buffer_size']==128 and a['warmup_cycles']==0 and a['latency_compensation'] is False
   assert set(a['normalized_parameters'])==set(c['parameters']) and all(m.word(a['normalized_parameters'][k])==m.word(v) for k,v in c['parameters'].items())
   assert a['automation_events']==c['events'] and [str(x['id']) for x in a['actual_parameters']]==lock['public_parameter_ids'][role]
   for key,v in c['parameters'].items():
    hits=[x for x in a['actual_parameters'] if x['id']==key or x['name']==key];assert len(hits)==1 and m.word(hits[0]['normalized'])==m.word(v)
   if role=='h2-arm64':assert all(m.word(x['normalized'])==0 for x in a['actual_parameters'] if x['name'] in ['Bypass','Program'])
   assert {x['file'] for x in a['files']}==set(j['probes']) and {q.name for q in folder.glob('*.wav')}==set(j['probes'])
   for f in a['files']:
    y=load(folder/f['file'],j);assert f['frames']==j['frames'] and f['latency_samples']==0 and Path(f['input']).resolve()==(Path(j['input'])/f['file']).resolve()
    assert m.word(f['peak'])==m.word(abs(y).max()) and math.isclose(f['rms'],math.sqrt(energy(y.astype(float))/y.size),rel_tol=1e-10,abs_tol=1e-18)
   result.append({'job':j['name'],'scalar':c['name'],'manifest_sha256':sha(folder/'manifest.json'),'metadata_pass':True})
 return result
def raw_even(arrays):
 rows=[]
 for j in jobs():
  if j['kind']!='main':continue
  for scalar,(_,gain) in GAINS.items():
   a={probe:arrays[j['name'],scalar,probe][j['onset']:j['window_end'],0].astype(np.float64)for probe in PROBES}
   P=a['positive_full.wav'];M=a['negative_full.wav'];H=a['positive_half.wav'];K=a['negative_half.wav'];Z=a['zero.wav']
   for label,v in [('raw_sign',(P+M)/gain),('raw_even',(P+M)/(2*gain)),('raw_positive_full_half',(P-2*H)/gain),('raw_negative_full_half',(M-2*K)/gain),('normalized_zero',Z/gain)]:
    rows.append({'job':j['name'],'scalar':scalar,'diagnostic':label,'max_FS':float(abs(v).max()),'RMS_FS':math.sqrt(energy(v)/len(v)),'max_location':int(abs(v).argmax()),'old2e_minus17_diagnostic_only':bool(abs(v).max()<=2e-17),'non_gating':True})
 return rows
def verify_adoption(receipt):
 origin=PRIOR/'NATIVE-PREDICTIONS-FROZEN.json';old=read(origin)
 assert receipt['origin_native_receipt']==str(origin) and receipt['origin_native_receipt_sha256']==sha(origin)
 assert receipt['native_predictions_reused_unchanged'] and receipt['new_native_renderer_or_plugin_load'] is False
 assert receipt['known_native_arithmetic_feasibility_not_blind_prediction'] and receipt['original_failure_remains_immutable']
 assert old['gates']['all_pass'] is False and sha(PRIOR/'FROZEN-BEFORE.json')=='474ffbaa95549a2b406a41f99f16d14124cc1b2a2048f1e60a037f4a2506fca4'
 verify(old['files'])
 for r in records():
  oldrow=next(x for x in old['records']if x['key']==r['key']);newrow=next(x for x in receipt['records']if x['key']==r['key']);source=PRIOR/'renders'/'native-h2'/r['key'];dest=STUDY/'renders'/'native-h2'/r['key']
  assert newrow['immutable_origin']==str(source) and newrow['origin_sha256']==oldrow['sha256']==sha(source)==sha(dest)
  assert source.read_bytes()==dest.read_bytes() and oldrow['raw_audio_sha256']==newrow['raw_audio_sha256']
def audit(last_role):
 frozen=read(OUT/'AUDITOR-FROZEN-BEFORE-ACTUAL.json');verify(frozen['files']);preflight();lock=read(STUDY/'FROZEN-BEFORE.json')
 wanted=ROLES[:ROLES.index(last_role)+1];receipts={};allarrays={};reports={};metas={}
 for role in wanted:
  name='NATIVE-PREDICTIONS-FROZEN.json' if role=='native-h2' else 'RENDER-'+role+'.json'
  r=read(STUDY/name);assert r['source_freeze_sha256']==SOURCE_FREEZE and r['outputs']==24;verify(r['files']);receipts[str(STUDY/name)]=sha(STUDY/name)
 dump(OUT/('EXECUTION-BEFORE-'+last_role+'.json'),{'auditor_freeze_sha256':sha(OUT/'AUDITOR-FROZEN-BEFORE-ACTUAL.json'),'receipts':receipts,'no_render_or_library_load':True})
 for role in wanted:
  if role!='native-h2':assert reports['native-h2']['all_pass'],'Actualoutputs despite failednativeinstrument'
  if role=='reference':assert reports['h2-arm64']['all_pass'],'Referenceoutputs despite failedactualinstrument'
  arr={(r['name'],r['case'],r['probe']):load(STUDY/'renders'/role/r['key'],r) for r in records()};allarrays[role]=arr
  receipt=read(STUDY/('NATIVE-PREDICTIONS-FROZEN.json' if role=='native-h2' else 'RENDER-'+role+'.json'))
  assert len(list((STUDY/'renders'/role).rglob('*.wav')))==24
  if role=='native-h2':
   assert receipt['actual_outputs_absent_at_publication'] and len(receipt['records'])==24
   verify_adoption(receipt)
   for r in records():
    entry=next(x for x in receipt['records'] if x['key']==r['key']);a=arr[r['name'],r['case'],r['probe']]
    assert entry['status']==0 and entry['sha256']==sha(STUDY/'renders'/role/r['key']) and entry['raw_audio_sha256']==hashlib.sha256(a.tobytes()).hexdigest()
  else:
   metas[role]=metadata(role,lock);assert len(receipt['runs'])==4 and all(x['returncode']==0 for x in receipt['runs'])
   assert receipt['native_lock_sha256']==sha(STUDY/'NATIVE-PREDICTIONS-FROZEN.json')
   assert receipt['prior_receipts_sha256']==({} if role=='h2-arm64' else {'h2-arm64':sha(STUDY/'RENDER-h2-arm64.json')})
  computed=gates(role,arr);compare_gates(computed,receipt['gates']);computed['conservative_real_cell_activity']=cell_activity(arr);reports[role]=computed
  if role=='h2-arm64':
   parity={x['key']:x['metric'] for x in receipt['native_parity']['rows']};assert len(parity)==24
   for r in records():
    own=arr[r['name'],r['case'],r['probe']];native=allarrays['native-h2'][r['name'],r['case'],r['probe']]
    assert own.tobytes()==native.tobytes();check_metric(metric(own,native),parity[r['key']])
   assert receipt['native_parity']['all24_byte_exact']
  print('independent gates reconstructed',role,computed['all_pass'],flush=True)
 raw=[];interventions=[]
 if last_role=='reference':
  producer=read(STUDY/'RESULTS.json');assert producer['source_freeze_sha256']==SOURCE_FREEZE and producer['coefficient_extraction_authorized'] is False
  assert producer['V11_C1_extraction_failure_unchanged'] and producer['main_and_negative_reference_instrument_feasible']==reports['reference']['all_pass']
  bykey={x['key']:x for x in producer['raw_rows']};assert len(bykey)==24
  for r in records():
   key=(r['name'],r['case'],r['probe']);a=allarrays['h2-arm64'][key];b=allarrays['reference'][key];got=metric(a,b);other=bykey[r['key']]
   check_metric(got,other['complete_raw_stereo']);channels=[metric(a[:,ch],b[:,ch]) for ch in range(2)]
   for x,y in zip(channels,other['per_channel']):check_metric(x,y)
   spans={'prime':(r['prefix'],r['prime_end']),'postprime_preprobe':(r['prime_end'],r['onset']),'probe':(r['onset'],r['window_end']),'extra_tail':(r['window_end'],r['frames'])}
   if r['prefix']:spans['prefix']=(0,r['prefix'])
   windows={k:metric(a[x:y],b[x:y]) for k,(x,y) in spans.items()}
   for k,x in windows.items():check_metric(x,other['windows'][k])
   raw.append({'key':r['key'],'complete_raw_stereo':got,'per_channel':channels,'windows':windows})
  for row in producer['cold_silent_interventions']:
   silent=next(j for j in jobs() if j['kind']==row['kind'] and j['history']=='silent-first');cold=next(j for j in jobs() if j['kind']==row['kind'] and j['history']=='cold')
   data={}
   for role,label in [('h2-arm64','H2'),('reference','reference')]:
    a=allarrays[role][silent['name'],row['scalar'],row['probe']][silent['prefix']:];b=allarrays[role][cold['name'],row['scalar'],row['probe']]
    data[label]=metric(a,b);check_metric(data[label],row[label])
   interventions.append({'kind':row['kind'],'scalar':row['scalar'],'probe':row['probe'],**data})
  receipts[str(STUDY/'RESULTS.json')]=sha(STUDY/'RESULTS.json')
 verify(frozen['files']);verify(receipts)
 result={'status':'PASS','last_role':last_role,'all24_inputs_and_requested_controls_artifacts_verified':True,'all_producer_gates_exactly_recomputed':True,
  'metadata':metas,'role_reports':reports,'raw_complete_rows':raw,'cold_silent_interventions':interventions,'raw_even_non_gating':{role:raw_even(arr)for role,arr in allarrays.items()},
  'native_actual24_byte_exact':last_role!='native-h2','coefficient_extraction_authorized':False,'legacy_V11_failure_unchanged':True,
  'no_selected_or_applied_bias_no_forced_LTI_no_private_state_observation':True,'receipts':receipts,
  'known_native_adoption_audited':True,'no_DSP_render_library_load_source_Git_UI_device_or_holdout_action':True}
 dump(OUT/('AUDIT-'+last_role+'.json'),result)
 print('AUDIT PASS',last_role,'referencefeasible',reports.get('reference',{}).get('all_pass'),flush=True)
if __name__=='__main__':
 q=argparse.ArgumentParser();q.add_argument('stage',choices=['freeze','audit']);q.add_argument('--role',choices=ROLES);a=q.parse_args()
 if a.stage=='freeze':assert a.role is None;freeze()
 else:assert a.role is not None;audit(a.role)
