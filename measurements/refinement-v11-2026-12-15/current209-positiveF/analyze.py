#!/usr/bin/env python3
"""Separately root-gated replay guards, exact inverse and coordinate screen."""
import argparse,hashlib,importlib.util,json,math,struct,sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
sys.dont_write_bytecode=True
import prepare as p
import inverse_float as exact
OUT=p.OUT;V8=p.V8;FEAS=OUT.parent/'compressor-law-feasibility'
def read(q):return p.read(q)
def sha(q):return p.sha(q)
def dump(q,v):
 def scalar(x):
  if isinstance(x,np.generic):return x.item()
  raise TypeError(type(x).__name__)
 with Path(q).open('x') as f:f.write(json.dumps(v,indent=2,allow_nan=False,default=scalar)+'\n')
def verify(files):
 for path,h in files.items():assert sha(path)==h,path
def f(x):return struct.unpack('<f',struct.pack('<f',x))[0]
def u(x):return struct.unpack('<I',struct.pack('<f',x))[0]
def n(x):return struct.unpack('<f',struct.pack('<I',x))[0]
def public_log(x):
 bits=u(x);m=n((bits&0x007fffff)|0x3f000000)
 y=f(f(bits)*f(1.1920928955078125e-7));shifted=f(y-f(124.22551499))
 curved=f(math.fma(m,f(-1.498030302),shifted));rational=f(f(-1.72587999)/f(m+f(.3520887068)))
 return f(curved+rational)
def public_exp(p_):
 offset=1. if p_<0 else 0.;clipped=max(-126.,p_);z=f(f(clipped-f(int(clipped)))+offset)
 base=f(clipped+f(121.2740575));curved=f(math.fma(z,f(-1.49012907),base))
 return int(f(f(curved+f(f(27.7280233)/f(f(4.84252568)-z)))*8388608.))
def current_R(E,T,activated):
 P=1.011566162109375*.9885520935058594;ratio=E/(T*(P*P))
 return public_exp(f(f(-.9)*public_log(f(min(ratio,float.fromhex('0x1.fffffep+127')))))) if activated and ratio>1 else u(1.)
def intersection(a,b):
 out=[];i=j=0
 while i<len(a) and j<len(b):
  low=max(a[i][0],b[j][0]);high=min(a[i][1],b[j][1])
  if low<=high:out.append([low,high])
  if a[i][1]<b[j][1]:i+=1
  else:j+=1
 return out
def freeze():
 assert not (OUT/'ANALYSIS-FROZEN-BEFORE.json').exists()
 source=read(OUT/'SOURCE-FROZEN-BEFORE-BUILD.json');verify(source['files'])
 built=read(OUT/'COMPILED-BEFORE-OUTPUT.json');verify(built['files'])
 receipt=read(OUT/'TRACE-RECEIPT.json');verify(receipt['files']);assert receipt['all9_complete_audio_byte_exact']
 base=read(OUT/'BASELINE-FROZEN.json');verify(base['files']);assert base['all9_finite_current209']
 paths=[Path(__file__),OUT/'inverse_float.py',OUT/'PROTOCOL.json',OUT/'JOBS.json',OUT/'README.md',
  OUT/'TRACE-RECEIPT.json',OUT/'BASELINE-FROZEN.json',OUT/'SOURCE-FROZEN-BEFORE-BUILD.json',OUT/'COMPILED-BEFORE-OUTPUT.json',
  V8/'PUBLIC-MAKEUP-PREDICTIONS.json',V8/'post-primary/reduction-first/CONSTRAINTS.json',
  FEAS/'run.py',FEAS/'DESIGN.md',FEAS/'RESULTS.json',FEAS/'INDEPENDENT-AUDIT.json',OUT.parent/'compressor-law/INPUT.json']
 files={str(q):sha(q) for q in paths}|receipt['files']|base['files']
 for j in read(OUT/'JOBS.json')['jobs']:
  for k in ['input','reference','reference_manifest']:files[j[k]]=sha(j[k])
 dump(OUT/'ANALYSIS-FROZEN-BEFORE.json',{'status':'BEFORE_TRACE_INTERPRETATION_AND_EXACT_INVERSE',
  'source_freeze_sha256':sha(OUT/'SOURCE-FROZEN-BEFORE-BUILD.json'),'compiled_lock_sha256':sha(OUT/'COMPILED-BEFORE-OUTPUT.json'),
  'trace_receipt_sha256':sha(OUT/'TRACE-RECEIPT.json'),'files':files,'query_count_per_case':888,
  'root_GO_required':'ROOT-GO-ANALYSIS.json with analysis_freeze_sha256,trace_receipt_sha256,stages containing analyze',
  'guards':'Original888queries; complete tracearrays finite; Input/Output gain1; activated/compawake; full E/T/R/makeup identity across witnesses; all9rightoutputs identicalwithin cases; querymakeup matches savedpublic predictions; linear/headroom/sign/denominator checks; exactH0word reconstruction; every own inverse contains sourceR before savedreference inference.',
  'inverse':'Complete X/R float-preimage graph in PROTOCOL. Rdomain0..1.0001; preserve unrestricted unions. Restrict newreference common unions to0..1 and require exact equality to oldimmutableH4commonranges atall2664points as independentengine control; stop on mismatch.',
  'collisions':'Samefour fixed maps and all/active/inactive counts from frozen feasibility/run.py; newcurrentpositiveF plus existingcurrentF0 plus conditionalcombined. No newmaps/fit/law.',
  'historical_comparison':'All2664 old207 E/T/R tuples vs current209, plus exact24011/24027 pair; no private-state claim.',
  'raw_metrics':'All9complete original-position stereo current209/reference RMS/max/literalworddiff; no gain fit/trim/alignment.',
  'failure':'Retain all failure receipts/rows; no widening, source retune, newreference, candidate or device action.'})
 print('ANALYSIS_FROZEN',sha(OUT/'ANALYSIS-FROZEN-BEFORE.json'),flush=True)
def go():
 lock=read(OUT/'ANALYSIS-FROZEN-BEFORE.json');verify(lock['files'])
 approved=read(OUT/'ROOT-GO-ANALYSIS.json')
 assert approved['analysis_freeze_sha256']==sha(OUT/'ANALYSIS-FROZEN-BEFORE.json')
 assert approved['trace_receipt_sha256']==sha(OUT/'TRACE-RECEIPT.json') and 'analyze' in approved['stages']
 return lock
def wave(path):
 rate,a=wavfile.read(path);assert rate==96000 and a.dtype==np.float32 and a.shape==(96017,2) and np.isfinite(a).all()
 return a
def metrics(a,b):
 d=a.astype(np.float64)-b.astype(np.float64)
 return {'maximum_FS':float(np.max(abs(d))),'RMS_FS':float(np.sqrt(np.mean(d*d))),
  'different_words':int(np.count_nonzero(a.view(np.uint32)!=b.view(np.uint32))),'channel_words':int(a.size)}
def analyze():
 lock=go();protocol=read(OUT/'PROTOCOL.json');points=np.array(protocol['queries'],np.int64)
 traces={};audio={};refs={};public=read(V8/'PUBLIC-MAKEUP-PREDICTIONS.json');guardrows=[];raw=[]
 for j in read(OUT/'JOBS.json')['jobs']:
  key=j['key'];traces[key]=dict(np.load(OUT/'traces'/(key+'.npz')))
  audio[key]=wave(OUT/'renders/baseline'/(key+'.wav'));refs[key]=wave(j['reference'])
  t=traces[key]
  finite=all(a.shape==(96017,) and np.isfinite(a).all() for a in t.values())
  gains=bool(np.all(t['input_gain']==1.) and np.all(t['output_gain']==1.))
  activity=bool(np.all(t['activated'][points]==1) and np.all(t['awake'][points]==1))
  makeup=bool(np.array_equal(t['makeup'][points].view(np.uint32),np.array([r['makeup_gain_word'] for r in public[j['case']]],np.uint32)))
  h0=all(current_R(float(t['envelope'][i]),float(t['threshold'][i]),bool(t['activated'][i]))==u(t['reduction'][i]) for i in points)
  guardrows.append({'key':key,'all_trace_fields_finite':finite,'Input_Output_gain_exact1':gains,
   'all_query_activation_compawake':activity,'all888_makeup_words_match_public':makeup,'all888_H0_words_exact':h0,
   'all_pass':finite and gains and activity and makeup and h0})
  raw.append({'key':key,**metrics(audio[key],refs[key])})
 commonchecks=[]
 for case in ['F0','F100','F0_to100']:
  anchor=traces[case+'/w9'];same=all(np.array_equal(traces[case+'/'+probe][field],anchor[field])
   for probe in ['w11','w13'] for field in ['envelope','threshold','reduction','makeup'])
  same_audio=all(np.array_equal(pop[case+'/'+probe][:,1].view(np.uint32),pop[case+'/w9'][:,1].view(np.uint32))
   for pop in [audio,refs] for probe in ['w11','w13'])
  commonchecks.append({'case':case,'all_complete_E_T_R_makeup_equal_across_witnesses':same,
   'all_complete_right_outputs_equal_within_each_role':same_audio,'all_pass':same and same_audio})
 conditioning=[]
 for role,pop in [('current209',audio),('reference',refs)]:
  for case in ['F0','F100','F0_to100']:
   for probe in ['w9','w11','w13']:
    x=pop['F0/'+probe][:,0];y=pop[case+'/'+probe][:,0]
    ok=bool(np.min(abs(x))>1e-6 and np.max(abs(y))<.8 and np.all(np.signbit(x[points])==np.signbit(y[points])))
    conditioning.append({'role':role,'case':case,'probe':probe,'complete_F0_left_min':float(np.min(abs(x))),
     'complete_processed_left_max':float(np.max(abs(y))),'query_signs_match':bool(np.all(np.signbit(x[points])==np.signbit(y[points]))),'all_pass':ok})
 guards={'rows':guardrows,'common_checks':commonchecks,'conditioning':conditioning,
  'all_pass':all(r['all_pass'] for r in guardrows+commonchecks+conditioning),'all9_capture_audio_parity_precedes_interpretation':True}
 dump(OUT/'WITNESS-GUARDS.json',guards);dump(OUT/'RAW-CURRENT209-REFERENCE.json',{'rows':raw,'all_frames_raw_stereo':True})
 if not guards['all_pass']:raise AssertionError('Witnessguardfailure: stopbeforeinverse')
 old=read(OUT.parent/'compressor-law/INPUT.json')['rows'];historical=[r for r in old if r['dataset']=='v8-historical207-C0']
 hist=[]
 for r in historical:
  i=r['frame'];t=traces[r['case']+'/w9']
  hist.append({'case':r['case'],'frame':i,'old_E_hex':r['E_hex'],'new_E_hex':float(t['envelope'][i]).hex(),
   'old_T_word':r['T_word'],'new_T_word':u(t['threshold'][i]),'old_R_word':r['expected_H0_word'],'new_R_word':u(t['reduction'][i]),
   'E_exact':float.fromhex(r['E_hex'])==float(t['envelope'][i]),'T_exact':r['T_word']==u(t['threshold'][i]),'R_exact':r['expected_H0_word']==u(t['reduction'][i])})
 dump(OUT/'HISTORICAL-COMPARISON.json',{'rows':hist,'counts':{k:sum(r[k] for r in hist) for k in ['E_exact','T_exact','R_exact']},'points':len(hist),
  'conflict_pair':[r for r in hist if r['case']=='F100' and r['frame'] in [24011,24027]]})
 oldconstraints={(r['case'],r['frame']):r['common_ranges'] for r in read(V8/'post-primary/reduction-first/CONSTRAINTS.json')['rows'] if r['role']=='reference'}
 inverse_rows={};common_rows={}
 for role,pop in [('current209',audio),('reference',refs)]:
  witnessed=[];commons=[]
  for case in ['F0','F100','F0_to100']:
   D=traces[case+'/w9']['makeup'][points];answers={}
   for probe in ['w9','w11','w13']:
    key=case+'/'+probe;answer=exact.exact(abs(pop[key][points,0]),abs(pop['F0/'+probe][points,0]),D);answers[probe]=answer
    for frame,record in zip(points,answer):
     ownword=u(traces[key]['reduction'][frame]);ownpass=any(a<=ownword<=b for a,b in record['R_word_union']) if role=='current209' else None
     witnessed.append({'role':role,'case':case,'probe':probe,'frame':int(frame),'inverse':record,
      'source_R_word':ownword,'source_control_pass':ownpass})
   for k,frame in enumerate(points):
    union=[[0,exact.R_LAST]]
    for probe in ['w9','w11','w13']:union=intersection(union,answers[probe][k]['R_word_union'])
    ownword=u(traces[case+'/w9']['reduction'][frame])
    row={'role':role,'case':case,'frame':int(frame),'R_word_union':union,'source_R_word':ownword,
     'source_control_pass':any(a<=ownword<=b for a,b in union) if role=='current209' else None}
    if role=='reference':row['old_0_1_union_exact']=intersection(union,[[0,u(1.)]])==oldconstraints[(case,int(frame))]
    commons.append(row)
  dump(OUT/('INVERSE-'+role+'.json'),{'witness_rows':witnessed,'common_rows':commons,'R_last_word':exact.R_LAST,'all_queries_retained':True})
  inverse_rows[role]=witnessed;common_rows[role]=commons
  if role=='current209':assert all(r['source_control_pass'] for r in witnessed+commons),'Owninversefailure: stopbeforereference'
  else:assert all(r['R_word_union'] and r['old_0_1_union_exact'] for r in commons),'Recomputedreferenceinversecontrolfailure'
 rows=[dict(r) for r in old if r['dataset']=='v10-current209-F0']
 for r in common_rows['reference']:
  t=traces[r['case']+'/w9'];i=r['frame']
  rows.append({'dataset':'v11-current209-positiveF','job':r['case'],'rate':96000,'frame':i,'live_frame':i,
   'case':r['case'],'legacy_cohort':None,'E_hex':float(t['envelope'][i]).hex(),'T_word':u(t['threshold'][i]),
   'expected_H0_word':u(t['reduction'][i]),'reference_R_word_union':r['R_word_union']})
 spec=importlib.util.spec_from_file_location('frozen_collision_maps',FEAS/'run.py');collision=importlib.util.module_from_spec(spec);spec.loader.exec_module(collision)
 coords=[{'row_index':i,'dataset':r['dataset'],'job':r['job'],'frame':r['frame'],'active':n(r['expected_H0_word'])<1.,'coordinates':collision.coordinates(r)} for i,r in enumerate(rows)]
 groups={}
 for dataset in ['v10-current209-F0','v11-current209-positiveF','conditional_combined']:
  indices=[i for i,r in enumerate(rows) if dataset=='conditional_combined' or r['dataset']==dataset]
  for cohort in ['all','active','inactive']:
   subset=indices if cohort=='all' else [i for i in indices if coords[i]['active']==(cohort=='active')]
   for mapname in collision.MAPS:groups[dataset+'/'+cohort+'/'+mapname]=collision.summarize(rows,subset,mapname,coords)
 dump(OUT/'CURRENT-COORDINATE-INPUT.json',{'rows':rows})
 dump(OUT/'CURRENT-COLLISIONS.json',{'groups':groups,'coordinates':coords,'all_7662_rows_preserved':len(rows)==7662})
 verify(lock['files'])
 dump(OUT/'ANALYSIS-RECEIPT.json',{'analysis_freeze_sha256':sha(OUT/'ANALYSIS-FROZEN-BEFORE.json'),
  'all9_audio_exact_before_state_interpretation':True,'all_witness_guards_pass':True,
  'all7992_own_witness_and2664_common_R_controls_pass':True,'all2664_reference_restricted_unions_equal_old_H4':True,
  'outputs':{str(q):sha(q) for q in OUT.glob('*.json') if q.name in ['WITNESS-GUARDS.json','RAW-CURRENT209-REFERENCE.json','HISTORICAL-COMPARISON.json','INVERSE-current209.json','INVERSE-reference.json','CURRENT-COORDINATE-INPUT.json','CURRENT-COLLISIONS.json']},
  'no_candidate_retune_reference_render_Git_UI_device_action':True})
 print('Allguards/owninverse/oldreferenceinversecontrolsPASS',flush=True)
 print('Historicaltupleequalcounts',read(OUT/'HISTORICAL-COMPARISON.json')['counts'],flush=True)
 for key,g in groups.items():
  if key.startswith('v11-current209-positiveF/active/'):print(key,{k:v for k,v in g.items() if k!='all_repeated_groups'},flush=True)
if __name__=='__main__':
 q=argparse.ArgumentParser();q.add_argument('stage',choices=['freeze','analyze']);a=q.parse_args()
 {'freeze':freeze,'analyze':analyze}[a.stage]()
