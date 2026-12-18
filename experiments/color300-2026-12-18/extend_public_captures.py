"""Archive only the public-host experiments completed before private binary analysis.

Explicit path whitelist: do not discover or include binary-analysis directories,
assembly, decompilation, or their pin files.
"""
from pathlib import Path
import gzip,hashlib,json,shutil
import numpy as np
S=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v27-2026-12-18/hundred-agents-round3')
O=Path(__file__).resolve().parent

def load(p):return json.loads(p.read_text())
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,v):p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n')
P=load(O/'SOURCE-DATA-PINS.json');pins=P['local_files'];E=load(O/'EVIDENCE.json');extra=[]
def add(mapping):
 for p,h in mapping.items():
  if not Path(p).is_absolute():p=str(S.parents[2]/p)
  assert not any(x in p.lower() for x in ['binary-math-private','binary-private','private-binary','disassembl','decompil']),p
  assert p not in pins or pins[p]==h,p
  assert sha(p)==h,p
  pins[p]=h
for rel,key in [
 ('ROOT-TRACE-SOLUTION/low-color/FINAL-PINS.json','files'),
 ('ROOT-TRACE-SOLUTION/low-color/FROZEN-BEFORE.json','files'),
 ('ROOT-TRACE-SOLUTION/low-color/MODE1-FROZEN-BEFORE.json','files'),
 ('ROOT-SNAP-VALIDATION/AUDIO-FROZEN-BEFORE.json','files'),
 ('ROOT-AMPLITUDE-DISCRIMINATOR/PREPARED.json','source_metadata_input_and_plan_pins'),
 ('ROOT-AMPLITUDE-DISCRIMINATOR/RECEIPT-reference-a.json','files'),
 ('ROOT-AMPLITUDE-DISCRIMINATOR/RECEIPT-reference-b.json','files'),
 ('ROOT-AMPLITUDE-DISCRIMINATOR/RECEIPT-summarize.json','files'),
 ('014/low-color-members/FROZEN-BEFORE.json','files'),
 ('014/control-generation/FROZEN-BEFORE.json','files')]:
 p=S/rel;d=load(p);add(d[key]);extra.append(p)
A=load(O/'AUDIO-SCREENS.json');omit={'ROOT-SNAP-VALIDATION/AUDIO-RESULT.json','ROOT-TRACE-SOLUTION/low-color/RESULT.json','ROOT-TRACE-SOLUTION/low-color/MODE1-RESULT.json'}
A['screens']=[r for r in A['screens'] if r['source_result'] not in omit]
for rel in sorted(omit):
 p=S/rel;q=load(p);assert q['technical_pass'] and not q['accepted']
 rows={'source_result':rel,'sha256':sha(p),'technical_pass':True,'accepted':False,
 'source_pins_verified':q.get('files_reverified',q.get('source_pins_verified')),'results':q['results']}
 if 'differentials' in q:rows['secondary_differentials']=q['differentials']
 if 'full_processor_oracle_controls' in q:rows['full_processor_oracle_controls']=q['full_processor_oracle_controls']
 A['screens'].append(rows);extra.append(p)
save(O/'AUDIO-SCREENS.json',A)
D=O/'public-capture-followups';D.mkdir(exist_ok=True)
for rel,name in [
 ('ROOT-TRACE-SOLUTION/low-color/REPORT.md','LOW-COLOR-QUALIFICATION.md'),
 ('ROOT-TRACE-SOLUTION/low-color/screen.py','screen.py'),
 ('ROOT-TRACE-SOLUTION/low-color/mode1_calculators.py','mode1_calculators.py'),
 ('ROOT-AMPLITUDE-DISCRIMINATOR/CAPTURE-SUMMARY.json','AMPLITUDE-CAPTURE.json'),
 ('ROOT-AMPLITUDE-DISCRIMINATOR/MODEL-PREDICTIONS-FROZEN-BEFORE-CAPTURE.json','AMPLITUDE-PREDICTIONS.json'),
 ('ROOT-AMPLITUDE-DISCRIMINATOR/OBSERVATIONS.json','AMPLITUDE-OBSERVATIONS.json'),
 ('ROOT-SNAP-VALIDATION/TECHNICAL-CORRECTION.json','SNAP-VALIDATION-TECHNICAL-CORRECTION.json')]:
 p=S/rel;shutil.copyfile(p,D/name);extra.append(p)
frozen=S/'ROOT-AMPLITUDE-DISCRIMINATOR/MODEL-PREDICTIONS-FROZEN-BEFORE-CAPTURE.json'
assert sha(frozen)=='4758273dfb2818bc7efe11d57cf17a21530be28f7e0dd5fd82f1cca55f435405'
save(D/'AMPLITUDE-PROVENANCE.json',{'frozen_prediction_sha256':sha(frozen),
 'provenance':'Root recorded this exact hash in tool history before acquisition and verified it afterward. The prediction file was not an entry in the acquisition host source-pin maps; this archive does not claim otherwise.',
 'secondary_quotients_rank_amplitude_graphs_only':True,'no_full_identity_or_private_coefficient_claim':True,
 'public_capture_guards':load(S/'ROOT-AMPLITUDE-DISCRIMINATOR/CAPTURE-SUMMARY.json')})
low=load(S/'014/low-color-members/RESULT.json');assert low['technical_pass'] and low['source_data_pins_reverified']
checks=[];total=0
for r in low['results']:
 assert r['source_known_control']['passed']
 for q in r['checks']:
  assert q['complete_stereo']['unequal_words']==0
  p=Path(q['archive']);assert sha(p)==q['archive_sha256']
  with gzip.open(p,'rb') as f:x=np.load(f,allow_pickle=False)
  assert x.dtype==np.float32 and x.shape==(137535,2) and np.isfinite(x).all()
  assert hashlib.sha256(x.tobytes()).hexdigest()==q['raw_sha256']
  total+=x.size
  checks.append({'history':r['history'],'Color_normalized':r['color'],'probe':q['probe'],
   'complete_stereo':q['complete_stereo'],'channels':q['channels'],
   'archive_local_path':str(p),'archive_sha256':sha(p),'raw_sha256':q['raw_sha256'],
   'independent_checkpoint_roundtrip_verified':True})
assert total==1100280
save(D/'LOW-COLOR-CONDITIONAL.json',{'technical_pass':True,'source_known_controls_passed':True,
 'complete_conditioned_Float_words':int(total),'unequal_words':0,'checks':checks,
 'initial_state':'Two public input/output lags at late conditioned start; measured stationary members remain local.',
 'forcing':'Predeclared current-only Float alternating1e-18,32frame half-period,initial-positive phase0.',
 'no_from_reset_or_Controller_identity':True,
 'independent_coordinator_report_receipt_pending_at_snapshot':True})
extra.append(S/'014/low-color-members/RESULT.json')
c=load(S/'014/control-generation/RESULT.json');assert c['technical_pass'] and c['no_fit']
save(D/'CONTROL-GENERATION-SUMMARY.json',{'technical_pass':True,'no_fit':True,
 'first_block':[{'mode':r['mode'],'Color_normalized':r['color'],'exact_fields':r['exact_fields']} for r in c['first_block']],
 'old_both_snap_rows_preserved':c['old_both_snap_rows_preserved'],
 'source_known_fullprocessor_control':c['independent_fullprocessor_control'],
 'no_release_acceptance':True,'endpoint_tuples_omitted':True})
extra.append(S/'014/control-generation/RESULT.json')
P['local_files']=pins;P['preinspection_whitelisted_pin_union_verified']=len(pins);save(O/'SOURCE-DATA-PINS.json',P)
seen={r['local_path'] for r in E['receipt_files']}
for p in extra:
 if str(p) not in seen:E['receipt_files'].append({'local_path':str(p),'sha256':sha(p),'bytes':p.stat().st_size});seen.add(str(p))
E['public_host_preinspection_only']=True
E['audit']['preinspection_whitelisted_pin_union_verified']=len(pins)
E['low_Color_conditional_archive_checks']={'archives':4,'Float_words':int(total),'all_raw_hash_and_roundtrip_checks_pass':True}
E['later_public_host_qualification']={'frozen_models_low_Color_full_renders':102,'new_mode1_training_full_renders':224,'new_snap_calibrated_full_renders':54,'none_accepted':True}
E['prospective_amplitude_discriminator']={'conditions':10,'public_latency_queries':72670,'all_zero':True,'frozen_prediction_sha256':sha(frozen),'host_source_pins_contain_prediction_file':False}
save(O/'EVIDENCE.json',E)
print(json.dumps({'technical_pass':True,'source_data_pin_union_verified':len(pins),'low_Color_conditioned_words':int(total),'full_audio_records_in_archive':sum(len(r['results']) for r in A['screens'])}))
