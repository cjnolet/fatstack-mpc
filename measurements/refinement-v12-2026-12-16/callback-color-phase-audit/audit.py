#!/usr/bin/env python3
"""Independent frozen score auditor. No library loading or rendering path."""
import argparse,hashlib,json,math,sys
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy.io import wavfile
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;TRIAL=OUT.parent/'callback-color-phase'
DATA=Path('/Users/cnolet/Documents/New project 2/FATSTACK-three-knob-benchmark-20261215-01a27bbe')
EXPECTED_FREEZE='f662d467b7d6b821bb6d0c28ee013dcbc5f791f858457443e0257141de565b0e'
TARGET='main-r44100-delayed/automation_jumps/probe.wav'
CHUNK=65536
def sha(q):return hashlib.sha256(Path(q).read_bytes()).hexdigest()
def read(q):return json.loads(Path(q).read_text())
def dump(q,v):
 with Path(q).open('x') as f:f.write(json.dumps(v,indent=2,allow_nan=False)+'\n')
def verify(files):
 for q,h in files.items():assert sha(q)==h,q
def freeze():
 assert sha(TRIAL/'FROZEN-BEFORE-BUILD.json')==EXPECTED_FREEZE
 assert not (TRIAL/'renders').exists() and not (TRIAL/'RESULTS.json').exists() and not (TRIAL/'OUTPUTS-FROZEN.json').exists()
 files={str(q):sha(q) for q in [Path(__file__),TRIAL/'FROZEN-BEFORE-BUILD.json',TRIAL/'COMPILED-BEFORE-OUTPUT.json',
  TRIAL/'RECORDS.json',TRIAL/'PROTOCOL.json',TRIAL/'run.py',TRIAL/'ROOT-GO.json',DATA/'RESULTS.json']}
 dump(OUT/'AUDITOR-FROZEN-BEFORE-VARIANT.json',{'status':'AUDITOR_FROZEN_BEFORE_VARIANT_OUTPUTS',
  'candidate_output_directory_absent':True,'candidate_results_and_output_lock_absent':True,'files':files,
  'no_trial_import_library_load_audio_render_or_holdout_access':True,
  'scope':'All822fixedgrid/automationrows, including36oddblockrows; noholdout/repeats.',
  'energy_method':'Eachcomplete/phasefloat64difference flattened in C order; chunk65536values; np.einsum dot perchunk withoutoptimize; math.fsum chunkenergies, divide bywordcount, sqrt. Independent of trial np.mean(d*d). Same for reference energy.',
  'scalar_RMS_comparison':'PublishedRMS/referenceRMS/relativeRMSdB checked at rtol5e-13,atol1e-27 (dB absolute2e-10) for changed summation order. RMSdelta absolute tolerance is sum of component tolerances to account for cancellation. Max/wordcounts/passflags/ties/regressionmembership/gatedecisions require equality; disagreements retained as failures, never silently accepted.',
  'parity_proofs':'Verify822unique source/compiledbound receipts; reread eachactualgolden rawbytes and require native/refactor/golden recordedrawhashes all equal this hash; reportedzeroerrormetrics must agree. Exactnative/refactor outputs aliasgolden per frozen retentionrule; auditor does not rerender missingaliasedarrays.',
  'metrics':'All822completebaseline/reference andcandidate/reference scores; everyfirst100ms/post100ms diagnostic; allstrictregressions/ties,1e-6passloss,perrecordmax/RMSdelta gates,overallmean,18cohortmeans and strict macro targetpeak+RMS.',
  'gate_limits':'Protocolunchanged: eachmax/RMSincrease<=1e-6FS, nooldpeakpassloss; overalland18cohortmeanRMSnonincrease; targetstrictmaxANDRMSimprovement.',
  'execution':'Only after rootnotifies allvariantoutputs/lockscomplete. Bind dynamic parity/output/result receipts in AUDIT-EXECUTION-BEFORE.json before scoring. No output-based auditor/source/criterion revisions.'})
 print('AUDITOR_FROZEN',sha(OUT/'AUDITOR-FROZEN-BEFORE-VARIANT.json'),flush=True)
def load(q,row):
 rate,a=wavfile.read(q)
 assert rate==row['rate'] and a.dtype==np.float32 and a.shape==(row['frames'],2) and np.isfinite(a).all(),str(q)
 return np.ascontiguousarray(a)
def energy(a):
 flat=np.ravel(a,order='C');pieces=[]
 for offset in range(0,len(flat),CHUNK):
  block=flat[offset:offset+CHUNK]
  pieces.append(float(np.einsum('i,i->',block,block,optimize=False,dtype=np.float64)))
 return math.fsum(pieces)
def score(a,b):
 d=a.astype(np.float64)-b.astype(np.float64);mag=np.abs(d);count=a.size
 rms=math.sqrt(energy(d)/count);rr=math.sqrt(energy(b.astype(np.float64))/count)
 peak=float(mag.max());different=int(np.count_nonzero(np.bitwise_xor(a.view(np.uint32),b.view(np.uint32))))
 flat=int(mag.argmax());frame,channel=divmod(flat,2)
 return {'peak_FS':peak,'rms_FS':rms,'reference_rms_FS':rr,
  'relative_rms_db':20*math.log10(rms/rr) if rms and rr else None,
  'equal_words':count-different,'words':count,'bitwise_exact':different==0,
  'peak_pass':peak<=1e-6,'numeric_gate_pass':peak<=1e-6 and (rms==0 or (rr>0 and rms/rr<=1e-5)),
  'count_above_1e_minus6':int(np.count_nonzero(mag>1e-6)),'peak_at_frame_channel':[frame,channel]}
def check_score(got,published,label,issues):
 for k in ['peak_FS','equal_words','words','bitwise_exact','peak_pass','numeric_gate_pass','peak_at_frame_channel']:
  if got[k]!=published[k]:issues.append({'case':label,'field':k,'auditor':got[k],'published':published[k]})
 if 'count_above_1e_minus6' in published and got['count_above_1e_minus6']!=published['count_above_1e_minus6']:
  issues.append({'case':label,'field':'count_above_1e_minus6','auditor':got['count_above_1e_minus6'],'published':published['count_above_1e_minus6']})
 for k in ['rms_FS','reference_rms_FS','relative_rms_db']:
  a,b=got[k],published[k]
  equal=a is None and b is None
  if a is not None and b is not None:equal=math.isclose(a,b,rel_tol=5e-13,abs_tol=2e-10 if k=='relative_rms_db' else 1e-27)
  if not equal:issues.append({'case':label,'field':k,'auditor':a,'published':b})
def average(xs):return math.fsum(xs)/len(xs)
def audit():
 freeze=read(OUT/'AUDITOR-FROZEN-BEFORE-VARIANT.json');verify(freeze['files'])
 source=read(TRIAL/'FROZEN-BEFORE-BUILD.json');compiled=read(TRIAL/'COMPILED-BEFORE-OUTPUT.json')
 parity=read(TRIAL/'BASELINE-REFACTOR-PARITY.json');output=read(TRIAL/'OUTPUTS-FROZEN.json');result=read(TRIAL/'RESULTS.json')
 assert source['records']==822 and source['holdout_records']==0
 assert compiled['source_freeze_sha256']==parity['source_freeze_sha256']==output['source_freeze_sha256']==result['source_freeze_sha256']==EXPECTED_FREEZE
 assert parity['compiled_lock_sha256']==output['compiled_lock_sha256']==sha(TRIAL/'COMPILED-BEFORE-OUTPUT.json')
 assert result['output_lock_sha256']==sha(TRIAL/'OUTPUTS-FROZEN.json')
 assert parity['all822_byte_exact'] and output['outputs']==822 and len(parity['records'])==len(result['rows'])==822
 assert not parity['failure_files'],'Unexpected baseline/refactor failurefiles'
 verify(source['files'])
 for entry in compiled['libraries'].values():assert sha(entry['path'])==entry['sha256']
 assert sha(compiled['baseline_library'])==compiled['baseline_library_sha256']
 records=read(TRIAL/'RECORDS.json');rows=records['records'];assert len(rows)==822 and records['holdout_selected']==records['repeat_selected']==0
 keys={r['key'] for r in rows};assert len(keys)==822 and keys=={r['key'] for r in parity['records']}=={r['key'] for r in result['rows']}
 assert {r['kind'] for r in rows}<={'main','odd-block'} and {r['family'] for r in rows}<={'grid','automation'}
 receipts={str(TRIAL/n):sha(TRIAL/n) for n in ['BASELINE-REFACTOR-PARITY.json','OUTPUTS-FROZEN.json','RESULTS.json']}
 dump(OUT/'AUDIT-EXECUTION-BEFORE.json',{'auditor_freeze_sha256':sha(OUT/'AUDITOR-FROZEN-BEFORE-VARIANT.json'),
  'dynamic_receipts':receipts,'parity_rows':822,'candidate_outputs':822,'no_rerender_or_candidate_load':True})
 old={r['key']+'/'+r['case']+'/probe.wav':r for r in read(DATA/'RESULTS.json')['records'] if r['kind'] in ['main','odd-block'] and r['family'] in ['grid','automation']}
 assert set(old)==keys
 pr={r['key']:r for r in parity['records']};published={r['key']:r for r in result['rows']}
 audited=[];issues=[];totalwords=0;candidate_files=set()
 for number,row in enumerate(rows,1):
  key=row['key'];reported=published[key];candidate=Path(reported['output']);expected=TRIAL/'renders/callback-phase'/key
  assert candidate==expected and candidate not in candidate_files;candidate_files.add(candidate)
  assert sha(row['golden'])==row['golden_sha256'] and sha(row['reference'])==row['reference_sha256']
  assert str(candidate) in output['files'] and sha(candidate)==output['files'][str(candidate)]==reported['sha256']
  gold=load(row['golden'],row);ref=load(row['reference'],row);after=load(candidate,row)
  rawgold=hashlib.sha256(gold.tobytes()).hexdigest();rawafter=hashlib.sha256(after.tobytes()).hexdigest()
  proof=pr[key];assert proof['native_raw_sha256']==proof['refactor_raw_sha256']==proof['golden_raw_sha256']==rawgold
  assert rawafter==reported['raw_audio_sha256'];totalwords+=gold.size
  zero=score(gold,gold)
  check_score(zero,proof['native_vs_actual_golden'],key+'/nativeproof',issues)
  check_score(zero,proof['refactor_vs_native'],key+'/refactorproof',issues)
  before=score(gold,ref);new=score(after,ref)
  check_score(before,old[key]['metrics'],key+'/oldgolden',issues)
  check_score(before,reported['before'],key+'/before',issues);check_score(new,reported['after'],key+'/after',issues)
  onset=row['prefix'];split=onset+round(.1*row['rate'])
  early=score(after[onset:split],ref[onset:split]);late=score(after[split:],ref[split:])
  check_score(early,reported['first100ms'],key+'/first100ms',issues);check_score(late,reported['post100ms'],key+'/post100ms',issues)
  maxdelta=new['peak_FS']-before['peak_FS'];rmsdelta=new['rms_FS']-before['rms_FS']
  statuses={'strict_max_regression':maxdelta>0,'strict_RMS_regression':rmsdelta>0,'max_tie':maxdelta==0,'RMS_tie':rmsdelta==0,
   'passes_per_record_gate':maxdelta<=1e-6 and rmsdelta<=1e-6 and not(before['peak_pass'] and not new['peak_pass'])}
  for k,v in statuses.items():
   if reported[k]!=v:issues.append({'case':key,'field':k,'auditor':v,'published':reported[k]})
  if maxdelta!=reported['max_delta_FS']:issues.append({'case':key,'field':'max_delta_FS','auditor':maxdelta,'published':reported['max_delta_FS']})
  if not math.isclose(rmsdelta,reported['RMS_delta_FS'],rel_tol=5e-13,abs_tol=5e-13*(abs(before['rms_FS'])+abs(new['rms_FS']))+2e-27):
   # Tiny cancellation differences are retained even when all component RMS values pass.
   issues.append({'case':key,'field':'RMS_delta_FS','auditor':rmsdelta,'published':reported['RMS_delta_FS']})
  assert reported['public_requested_initial']==row['initial'] and reported['public_requested_events']==row['events']
  audited.append({k:row[k] for k in ['key','kind','family','rate','history','block']}|{'before':before,'after':new,
   'max_delta_FS':maxdelta,'RMS_delta_FS':rmsdelta,**statuses,'peak_pass_lost':before['peak_pass'] and not new['peak_pass'],
   'first100ms':early,'post100ms':late,'native_refactor_golden_raw_hash_verified':True,'candidate_raw_hash_verified':True})
  if number%100==0:print('independent scoreaudit',number,'/822',flush=True)
 assert {str(q) for q in candidate_files}==set(output['files'])
 groups=defaultdict(list)
 for r in audited:groups[(r['kind'],r['family'],r['rate'],r['history'],r['block'])].append(r)
 assert len(groups)==18
 cohorts=[]
 for key,pop in sorted(groups.items()):
  before=average([r['before']['rms_FS'] for r in pop]);after=average([r['after']['rms_FS'] for r in pop])
  cohorts.append({'key':list(key),'records':len(pop),'before_mean_RMS_FS':before,'after_mean_RMS_FS':after,'nonincrease':after<=before})
 pubco={tuple(c['key']):c for c in result['cohorts']};assert len(pubco)==18
 for c in cohorts:
  other=pubco[tuple(c['key'])]
  for k in ['records','nonincrease']:
   if c[k]!=other[k]:issues.append({'cohort':c['key'],'field':k,'auditor':c[k],'published':other[k]})
  for k in ['before_mean_RMS_FS','after_mean_RMS_FS']:
   if not math.isclose(c[k],other[k],rel_tol=5e-13,abs_tol=1e-27):issues.append({'cohort':c['key'],'field':k,'auditor':c[k],'published':other[k]})
 beforemean=average([r['before']['rms_FS'] for r in audited]);aftermean=average([r['after']['rms_FS'] for r in audited]);target=next(r for r in audited if r['key']==TARGET)
 gates={'all822_record_max_RMS_and_passloss':all(r['passes_per_record_gate'] for r in audited),
  'overall_mean_RMS_nonincrease':aftermean<=beforemean,'all18_cohort_mean_RMS_nonincrease':all(c['nonincrease'] for c in cohorts),
  'macro441_delayed_jumps_complete_max_strictly_improved':target['max_delta_FS']<0,
  'macro441_delayed_jumps_complete_RMS_strictly_improved':target['RMS_delta_FS']<0}
 if gates!=result['gates']:issues.append({'field':'gates','auditor':gates,'published':result['gates']})
 if all(gates.values())!=result['passed_existing_data_mechanism_gate']:issues.append({'field':'overall_decision_mismatch'})
 for name,field in [('strict_max_regressions','strict_max_regression'),('strict_RMS_regressions','strict_RMS_regression')]:
  expected=[r['key'] for r in audited if r[field]]
  if expected!=result[name]:issues.append({'field':name,'auditor':expected,'published':result[name]})
 for k,x in [('before_overall_mean_RMS_FS',beforemean),('after_overall_mean_RMS_FS',aftermean)]:
  if not math.isclose(x,result[k],rel_tol=5e-13,abs_tol=1e-27):issues.append({'field':k,'auditor':x,'published':result[k]})
 verify(freeze['files']);verify(receipts)
 summary={'records':822,'candidate_channels_words':totalwords,'all822_parity_rawhash_proofs_verified':True,
  'independent_energy_method':'chunked einsum squarednorms + math.fsum, not fullarray mean',
  'gates':gates,'passed_existing_data_mechanism_gate':all(gates.values()),'cohorts':cohorts,
  'before_overall_mean_RMS_FS':beforemean,'after_overall_mean_RMS_FS':aftermean,
  'strict_max_regressions':[r['key'] for r in audited if r['strict_max_regression']],
  'strict_RMS_regressions':[r['key'] for r in audited if r['strict_RMS_regression']],
  'max_ties':[r['key'] for r in audited if r['max_tie']],'RMS_ties':[r['key'] for r in audited if r['RMS_tie']],
  'lost_peak_passes':[r['key'] for r in audited if r['peak_pass_lost']],
  'macro_target':target,'issues':issues,'rows':audited}
 dump(OUT/'RECOMPUTED-RESULTS.json',summary)
 dump(OUT/'INDEPENDENT-AUDIT.json',{'status':'PASS' if not issues else 'DISCREPANCIES_RETAINED',
  'auditor_freeze_sha256':sha(OUT/'AUDITOR-FROZEN-BEFORE-VARIANT.json'),'execution_lock_sha256':sha(OUT/'AUDIT-EXECUTION-BEFORE.json'),
  'all822_candidate_golden_reference_hashes_shapes_finite_checked':True,'all822_reported_parity_proofs_bound_to_rawgolden_bytes':True,
  'all_raw_and_phase_metrics_counts_regressions_ties_and_gates_recomputed':True,'issues':len(issues),
  'recomputed_results_sha256':sha(OUT/'RECOMPUTED-RESULTS.json'),'no_render_library_load_holdout_model_source_Git_device_action':True,
  'parity_limit':'Exactbaseline/refactor PCM is aliasedtoactualgolden under frozen retentionrule; auditor independently checks each recordedrawhash/equalityproof but doesnotrerender unretainedarrays.'})
 print('AUDIT',('PASS' if not issues else 'DISCREPANCIES'),len(issues),'issues',gates,flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('stage',choices=['freeze','audit']);a=p.parse_args();{'freeze':freeze,'audit':audit}[a.stage]()
