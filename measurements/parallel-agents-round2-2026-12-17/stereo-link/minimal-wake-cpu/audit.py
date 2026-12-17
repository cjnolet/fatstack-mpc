from pathlib import Path
import hashlib,json,statistics
import numpy as np
P=Path(__file__).resolve().parent
d=json.loads((P/'CAPTURES.json').read_text());r=json.loads((P/'RESULTS.json').read_text())
words=np.fromfile(P/'timed-output.f32',np.uint32);assert np.isfinite(words.view(np.float32)).all()
assert len(d['calls'])==2240 and len(d['runs'])==140 and len(words)==d['timed_output_words']
for run in d['runs']:
 selected=[q for q in d['calls'] if all(q[k]==run[k] for k in ['model','rate','frames','repeat'])];assert len(selected)==16
 assert [q['call'] for q in selected]==list(range(16));assert all(q['nanoseconds']>=0 for q in selected)
 assert run['untimed_prefix_callbacks']*run['frames']>=1.25*run['rate']
 h=1469598103934665603
 for q in selected:
  off=q['output_word_offset'];w=words[off:off+2*q['frames']];assert len(w)==2*q['frames']
  for x in w:h=((h^int(x))*1099511628211)&0xffffffffffffffff
 assert str(h)==run['timed_hash']
for s in r['summary']:
 rows=[q for q in d['calls'] if q['rate']==s['rate'] and q['frames']==s['frames'] and q['phase']==s['phase']]
 for m in ['H0','H1']:
  times=[q['nanoseconds'] for q in rows if q['model']==m]
  assert max(times)==s['models'][m]['max_ns'] and statistics.median(times)==s['models'][m]['median_ns']
  assert len(times)==s['models'][m]['calls']
  assert sum(t>s['frames']/s['rate']*1e9 for t in times)==s['models'][m]['deadline_failures']
for p,h in json.loads((P/'FROZEN-BEFORE.json').read_text())['files'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,p
assert hashlib.sha256((P/'timed-output.f32').read_bytes()).hexdigest()==r['timed_output_sha256']
(P/'NUMERIC-RECHECK.json').write_text(json.dumps({'all2240_durations_and20summaries_recomputed':True,'all140_timed_output_run_hashes_exact':True,'all_frozen_hashes_unchanged':True,'all_timed_output_words_finite':True,'scope':'Read-only reloading of saved captures and alltimed output words; no timing rerun or outlier deletion.'},indent=2)+'\n')
print('CPU captured-data audit passes2240calls/140outputhashes/20summaries.')
