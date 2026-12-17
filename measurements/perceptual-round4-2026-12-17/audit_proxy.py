from pathlib import Path
import sys,json,hashlib,numpy as np
from scipy.io import wavfile
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'shared'));import perceptual as P
mh=hashlib.sha256((R/'shared/perceptual.py').read_bytes()).hexdigest();out=[]
def path_for(d,label,i):
 for root in [d/'audio',d/'native',d/'predictions/audio']:
  for suffix in ['.npy.gz','.npy','.npz']:
   p=root/label/(f'{i:03d}'+suffix)
   if p.exists():return p
 raise FileNotFoundError((d,label,i))
for p in sorted(R.glob('*/**/PERCEPTUAL.json')):
 d=json.loads(p.read_text())
 if 'rows' not in d or not d['rows']:continue
 assert d['method_sha256']==mh,p
 rp=p.parent/'RECORDS.json'
 if not rp.exists():continue
 records=json.loads(rp.read_text());rows=d['rows'];assert len(records)==len(rows)
 active=[r for r in rows if r['models']['H0']['active']]
 for model,k in [('H0','baseline_mean_loss_dB'),('H1','candidate_mean_loss_dB')]:
  mean=float(np.mean([r['models'][model]['loss_dB_heuristic'] for r in active])) if active else 0.
  assert abs(mean-d[k])<1e-12,(p,k,mean,d[k])
 chosen=sorted(set([0,len(rows)-1,max(range(len(rows)),key=lambda i:rows[i]['models']['H0']['loss_dB_heuristic'])]));checked=[]
 for i in chosen:
  r=records[i];sr,ref=wavfile.read(r.get('actual_reference',r['reference']))
  for label in ['H0','H1']:
   y=P.load_array(path_for(p.parent,label,i));actual=P.features(y,ref,sr);expected=rows[i]['models'][label]
   for key in ['loss_dB_heuristic','raw_rms_FS','raw_peak_FS']:
    assert abs(actual[key]-expected[key])<1e-12,(p,i,label,key)
   for family in ['erb_abs_dB','envelope_abs_dB','ild_abs_dB']:
    for key in ['mean','p95','max']:assert abs(actual[family][key]-expected[family][key])<1e-12,(p,i,label,family,key)
  checked.append(i)
 out.append({'result':str(p.relative_to(R)),'records':len(rows),'pooled_means_recomputed':True,'feature_sample_indices_recomputed':checked,'metric_source_hash_verified':True})
(R/'AUDIT-PROXY.json').write_text(json.dumps(out,indent=2)+'\n');print({'panels':len(out),'all_pooled_means_match':True,'sampled_feature_records':sum(len(x['feature_sample_indices_recomputed']) for x in out)})
