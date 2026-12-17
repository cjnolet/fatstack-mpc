from pathlib import Path
import json,hashlib
import numpy as np
from scipy.io import wavfile
O=Path(__file__).resolve().parent
records=json.loads((O/'RECORDS.json').read_text());rows=[]
for r in records:
 events=[e['frame'] for e in r['events']];offset=0;counts=[];event=0
 while offset<r['frames']:
  while event<len(events) and events[event]==offset:event+=1
  end=min(offset+r['block'],r['frames'])
  if event<len(events):end=min(end,events[event])
  assert end>offset;counts.append(end-offset);offset=end
 for rep in range(2):
  f=O/f"reference-r{rep}-b{r['block']}"/r['case'];m=json.loads((f/'manifest.json').read_text());sr,y=wavfile.read(f/'fresh.wav')
  assert m['sample_rate']==sr==96000 and m['buffer_size']==r['block'] and m['warmup_cycles']==0 and m['latency_compensation'] is False
  assert len(y)==r['frames'] and np.isfinite(y).all() and m['files'][0]['latency_samples']==0
  rows.append({'id':r['id'],'repeat':rep,'callback_count_from_public_host_schedule':len(counts),'callback_length_counts':{str(k):counts.count(k) for k in sorted(set(counts))},'raw_sha256':hashlib.sha256(y.tobytes()).hexdigest()})
for file in ['FROZEN-BEFORE.json','PREDICTIONS-BEFORE-REFERENCE.json']:
 for p,h in json.loads((O/file).read_text())['files'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,p
(O/'AUDIT.json').write_text(json.dumps({'all36_reference_manifests_match':True,'all36_zero_reported_latency':True,'all_prospective_hashes_still_match':True,'rows':rows},indent=2)+'\n')
print('36 reference manifest, frame, rate, block, latency, finite and prospective hashes passed')
