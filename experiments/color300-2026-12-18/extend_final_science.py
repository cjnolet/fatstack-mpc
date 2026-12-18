"""Append final analytical ablations and capture receipts; never publish measured tuples."""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import tempfile

S=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v27-2026-12-18/hundred-agents-round3')
O=Path(__file__).resolve().parent
T=S/'ROOT-TRACE-SOLUTION'
def load(p):return json.loads(p.read_text())
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,v):p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n')
pinfile=load(O/'SOURCE-DATA-PINS.json');pins=pinfile['local_files'];extras=[]
def add(mapping):
 for p,h in mapping.items():
  if not Path(p).is_absolute():p=str(S.parents[2]/p)
  assert p not in pins or pins[p]==h,p
  assert sha(p)==h,p
  pins[p]=h
for folder,filename,key in [
 ('ROOT-TRACE-SOLUTION','FINAL-PINS.json','files'),
 ('ROOT-TRACE-SOLUTION','FROZEN-BEFORE.json','files'),
 ('ROOT-TRACE-SOLUTION','STORAGE-FROZEN-BEFORE.json','files'),
 ('ROOT-TRACE-SOLUTION','OWNCLOCK-FROZEN-BEFORE.json','files'),
 ('ROOT-TRACE-SOLUTION','NOSNAP-FROZEN-BEFORE.json','files'),
 ('ROOT-TRACE-SOLUTION','TRACE-FROZEN-BEFORE.json','files'),
 ('ROOT-FIRST-BLOCK','FROZEN.json','pins'),
 ('ROOT-FIRST-BLOCK','HELD-COLORS-FROZEN.json','pins'),
 ('ROOT-FIRST-CALCULATOR','FROZEN-BEFORE.json','files'),
 ('ROOT-LOW-COLOR','PREPARED.json','source_metadata_input_and_plan_pins'),
 ('ROOT-LOW-COLOR','RECEIPT-reference-a.json','files'),
 ('ROOT-LOW-COLOR','RECEIPT-reference-b.json','files'),
 ('ROOT-LOW-COLOR','RECEIPT-summarize.json','files')]:
 p=S/folder/filename;add(load(p)[key]);extras.append(p)
screens=load(O/'AUDIO-SCREENS.json');screens['screens']=[r for r in screens['screens'] if not r['source_result'].startswith('ROOT-TRACE-SOLUTION/')]
count=0
for name in ['RESULT.json','STORAGE-RESULT.json','OWNCLOCK-RESULT.json','NOSNAP-RESULT.json']:
 p=T/name;q=load(p);assert q['technical_pass'] and q['files_reverified'] and not q['accepted']
 screens['screens'].append({'source_result':'ROOT-TRACE-SOLUTION/'+name,'sha256':sha(p),
 'technical_pass':q['technical_pass'],'accepted':q['accepted'],'source_pins_verified':q['files_reverified'],'results':q['results']})
 count+=len(q['results']);extras.append(p)
assert count==180
save(O/'AUDIO-SCREENS.json',screens)
D=O/'current-main-ablations';D.mkdir(exist_ok=True)
for name in ['REPORT.md','MINIMAL-REJECTED-CANDIDATE.patch','ablate_main.py','storage_main.py','ownclock_main.py','nosnap_main.py','trace_events.py']:
 shutil.copyfile(T/name,D/name);extras.append(T/name)
# The patch is relative to the exact owned main commit; validate a clean reconstruction.
repo=Path('/Users/cnolet/.codex/worktrees/fatstack-twenty-round2/fatstack-mpc')
base=subprocess.run(['git','show','43b23c1ae21864eeb88bda70cef6942a70e03935:plugins/Fatstack/src/Fatstack.cpp'],cwd=repo,check=True,capture_output=True).stdout
(D/'main43b23c1a-Fatstack.cpp').write_bytes(base)
with tempfile.TemporaryDirectory(prefix='fatstack-current-color-patch-',dir='/tmp') as td:
 q=Path(td)/'plugins/Fatstack/src/Fatstack.cpp';q.parent.mkdir(parents=True);q.write_bytes(base)
 r=subprocess.run(['patch','--batch','-p1','-i',str(D/'MINIMAL-REJECTED-CANDIDATE.patch')],cwd=td,capture_output=True,text=True)
 assert r.returncode==0,r.stdout+r.stderr
 assert sha(q)==sha(T/'models/storage-pow-float/model.cpp')
save(D/'INDEX.json',{'base_commit':'43b23c1ae21864eeb88bda70cef6942a70e03935','base_sha256':sha(D/'main43b23c1a-Fatstack.cpp'),
 'candidate_sha256':sha(T/'models/storage-pow-float/model.cpp'),'patch_sha256':sha(D/'MINIMAL-REJECTED-CANDIDATE.patch'),
 'exact_source_reconstruction_verified':True,'source_configurations':15,'full_original_timelines_each':12,
 'total_full_native_renders':180,'candidate_accepted':False,
 'source_role':'Own analytical current-main ablations; no measured coefficient tuples; excluded from product build',
 'retained_results':[{'name':name,'sha256':sha(T/name)} for name in ['RESULT.json','STORAGE-RESULT.json','OWNCLOCK-RESULT.json','NOSNAP-RESULT.json','TRACE-RESULT.json']]})
q=load(S/'ROOT-FIRST-BLOCK/RESULT.json');h=load(S/'ROOT-FIRST-BLOCK/HELD-COLORS-RESULT.json');c=load(S/'ROOT-FIRST-CALCULATOR/RESULT.json')
save(O/'FIRST-BLOCK-SUMMARY.json',{'purpose':'Conditional early block diagnostic; coefficient tuples omitted',
 'source_known_recovery_pass':q['source_known_recovery_pass'],'source_pins_verified':q['source_pins_verified'],
 'initial_graphs':[{'name':r['name'],'point_matches':r['point_matches'],'total':r['total']} for r in q['results'] if 'point_matches' in r],
 'four_Color_member_checks':[{'Color_normalized':r['color'],'candidates':[{'model':x['model'],'center_matches':x['center_matches'],'training_words':x['train_words'],'held_matches':x['held_matches'],'held_words':x['held_words'],'bounded_member_found':x['return_code']==1} for x in r['candidates']]} for r in h['rows']],
 'public_calculator_source_known_40_words_exact':c['source_known_full_processor_40_words_exact'],
 'public_calculator_pins_verified':c['pins_verified'],
 'public_calculator_graphs':[{'amplitude':r['amplitude'],'graph':r['graph'],'exact_fields':r['exact'],'squared_word_loss':r['sse']} for r in c['rows']],
 'no_20_of_20_first_snapshot_calculator_match':max(r['exact'] for r in c['rows'])<20,
 'no_candidate_promotion_or_from_reset_identity':True})
for rel in ['ROOT-FIRST-BLOCK/RESULT.json','ROOT-FIRST-BLOCK/HELD-COLORS-RESULT.json','ROOT-FIRST-CALCULATOR/RESULT.json','ROOT-LOW-COLOR/CAPTURE-SUMMARY.json']:
 extras.append(S/rel)
shutil.copyfile(S/'ROOT-LOW-COLOR/CAPTURE-SUMMARY.json',O/'LOW-COLOR-CAPTURE.json')
pinfile['local_files']=pins;pinfile['total_with_final_science_pins_verified']=len(pins);save(O/'SOURCE-DATA-PINS.json',pinfile)
e=load(O/'EVIDENCE.json');seen={r['local_path'] for r in e['receipt_files']}
for p in extras:
 if str(p) not in seen:e['receipt_files'].append({'local_path':str(p),'sha256':sha(p),'bytes':p.stat().st_size});seen.add(str(p))
e['audit']['final_science_pin_union_verified']=len(pins)
e['current_main_ablation']={'source_configurations':15,'original_timelines_each':12,'total_native_renders':180,'candidate_accepted':False,'minimal_patch_exact_source_reconstruction_verified':True}
e['low_Color_capture']=load(O/'LOW-COLOR-CAPTURE.json')
save(O/'EVIDENCE.json',e)
print(json.dumps({'technical_pass':True,'all_final_source_data_pins':len(pins),'current_main_full_renders':count,'minimal_patch_reconstruction':True,'first_snapshot_graphs':len(c['rows'])}))
