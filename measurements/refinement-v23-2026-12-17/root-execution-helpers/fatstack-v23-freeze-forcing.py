from pathlib import Path
import hashlib,json
p=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v23-2026-12-17/callback-and-active-feedback-floor');m=p.parent/'color-zero-clock-guard';a=p.parent/'color-zero-clock-period256-addendum'
def sha(q):return hashlib.sha256(q.read_bytes()).hexdigest()
def read(q):return json.loads(q.read_text())
def put(q,d):
 with q.open('x')as f:json.dump(d,f,indent=2);f.write('\n')
pins={}
for stage in ('inputs','native','actual','reference','analysis'):
 r=read(m/('RECEIPT-'+stage+'.json'));e=read(m/('RUNTIME-'+stage+'.json'))
 assert r['all_pass'] and e['all_pass'] and e['call_error'] is None and e['post_error'] is None
 for q in (m/('RECEIPT-'+stage+'.json'),m/('RUNTIME-'+stage+'.json')):pins[str(q)]=sha(q)
 if stage in ('native','actual','reference'):assert r['all4_Aoldcachewords_exact'] is True
 if stage=='actual':assert r['all12_native_words_exact'] is True
 if stage in ('actual','reference'):assert all(z['reported_latency_samples']==0 for row in r['metadata']for z in row['latency_observations'])
contrasts=read(m/'analysis/RESULTS.json')['context_contrasts'];first=read(a/'analysis/FIRST-CONTEXT-DIFFERENCES.json')['rows']
for row in contrasts:
 if row['role']=='reference' and row['comparison']=='B minus A':assert row['per_channel'][0]['byte_exact'] is True
for row in first:
 if row['role']=='reference':
  if row['context']=='B':assert row['first_LEFT_numeric_difference_frame'] is None and row['first_LEFT_word_difference_frame'] is None
  else:assert row['first_LEFT_numeric_difference_frame']==64 and row['first_LEFT_word_difference_frame']==64
assert read(a/'RUNTIME.json')['all_pass'] is True and read(a/'COMPLETE.json')['all_source_data_and_runtime_controls_pass'] is True
for q in (m/'analysis/RESULTS.json',a/'analysis/FIRST-CONTEXT-DIFFERENCES.json',a/'COMPLETE.json',a/'RUNTIME.json'):pins[str(q)]=sha(q)
put(p/'ROOT-CLOCK-EVIDENCE-REVIEW.json',dict(all_required_clock_evidence_reviewed=True,files=pins,findings=['All four fresh oldA cache controls are wordexact in eachrole; all12 actual/native recordings wordexact beforeReference','Changing RIGHT period192 to194 leaves complete reference LEFT words identical atC0/C25 in bothrepeats','Changing hostblock128 to64 with sameRIGHT194 input produces first LEFT word/numeric difference atframe64 in all4 referencecases','All24 actual/reference manifest latencies zero, no compensation or shift'],decision='One fixed source hypothesis may be tested. These observations are consistent with its callback component; they do not identify internal32clock, placement, precision or privateforcing. All data are known selection evidence.',protocol_wording_qualification='Candidate deliberately adds a deterministic parametric bias. No waveform injection means no measured or fitted output trace is inserted; no private-topology identification is claimed.'))
review=p.parent/'callback-and-active-feedback-floor-source-review/REVIEW.json'
assert sha(review)=='e7c3c813b40787a6541dd384757d834894c282a2d7222c94ba1356f958e8c21e'
assert sha(p/'SOURCE-LOCK.json')=='9f0fecb34c41944cd1de5feab09355bc83bf5eb3dab26ce932a389a50f92f05f'
lock=read(p/'SOURCE-LOCK.json')
for field in ('files','external_source_files'):
 for q,h in lock[field].items():assert sha(Path(q))==h,q
put(p/'SOURCE-FROZEN.json',dict(source_lock_sha256=sha(p/'SOURCE-LOCK.json'),independent_review=dict(path=str(review),sha256=sha(review)),candidate_sha256=sha(p/'models/callback-active-feedback-floor/model.cpp'),clock_guard_evidence_review=dict(path=str(p/'ROOT-CLOCK-EVIDENCE-REVIEW.json'),sha256=sha(p/'ROOT-CLOCK-EVIDENCE-REVIEW.json')),root_source_review='Read fullprotocol/sourcepatch/executoradaptation; exactsharedstereocounters and existingkernels+nozeroaddfallback retained. No source concern. New C0 accuracy component criterion explicitly distinct from previous rejected C25 graph screens.'))
put(p/'ROOT-GO-build-baseline.json',dict(stage='build-baseline',authorized=True,source_freeze_sha256=sha(p/'SOURCE-FROZEN.json'),source_lock_sha256=sha(p/'SOURCE-LOCK.json'),protocol_sha256=sha(p/'PROTOCOL.json')))
print(json.dumps(dict(freeze_sha256=sha(p/'SOURCE-FROZEN.json'),clock_review_sha256=sha(p/'ROOT-CLOCK-EVIDENCE-REVIEW.json'))))
