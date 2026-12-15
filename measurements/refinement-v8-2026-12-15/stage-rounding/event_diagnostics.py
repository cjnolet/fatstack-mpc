#!/usr/bin/env python3
"""Read-only later-event/reentry windows supplementing frozen diagnostics."""
from pathlib import Path
import json,hashlib
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy.io import wavfile
import run as study

OUT=Path(__file__).resolve().parent
def main():
 study.check();study.dump(OUT/'EVENT-DIAGNOSTICS-LOCK.json',{'source_sha256':study.sha(__file__),'dataset_sha256':study.sha(OUT/'DATASETS.json'),
  'scope':'Existing audio only; declared later-event20ms diagnostics plus raw-input below-threshold reentry witnesses. Not an acceptance gate or hidden-stage observation.'})
 rr=[r for r in json.loads((OUT/'DATASETS.json').read_text())['records'] if r['reference'] is not None]
 def one(r):
  rate,x=wavfile.read(r['input']);_,a=wavfile.read(r['golden']);_,b=wavfile.read(r['reference']);e=a.astype(float)-b.astype(float)
  fr,ch=map(int,np.unravel_index(np.argmax(abs(e)),e.shape));events=[v['frame'] for v in r['case'].get('events',[])];later=np.zeros(len(x),bool)
  for n in events:
   if n>round(.1*rate):later[n:min(len(x),n+round(.020*rate))]=True
  hot=np.max(abs(x),axis=1)>float.fromhex('0x1.4f8bp-17');starts=np.flatnonzero(hot&~np.r_[False,hot[:-1]])
  reentries=[];previous=-1
  # Only candidate rising edges need a prefix last-hot lookup; a one-pass
  # accumulated last-hot index avoids mistaking zero crossings for idle.
  last_hot=np.maximum.accumulate(np.where(hot,np.arange(len(x)),-1))
  for n in starts:
   last=int(last_hot[n-1]) if n else -1
   if n-last-1>=rate:reentries.append(int(n))
  reentry=np.zeros(len(x),bool)
  for n in reentries:reentry[n:min(len(x),n+round(.100*rate))]=True
  def metric(mask):
   v=e[mask];return {'samples':int(v.size),'sum_squared_error':float(np.sum(v*v)),'max_abs_error':float(np.max(abs(v))) if len(v) else 0.,'rmse':float(np.sqrt(np.mean(v*v))) if len(v) else 0.}
  return {'id':r['id'],'cohort':r['cohort'],'rate':rate,'case':r['case']['name'],'probe':r['probe'],'maximum_frame':fr,'maximum_seconds':fr/rate,
   'maximum_within20ms_later_event':bool(later[fr]),'maximum_within100ms_raw_reentry':bool(reentry[fr]),'later_event20ms':metric(later),'raw_reentry100ms':metric(reentry),'raw_reentry_frames':reentries}
 with ThreadPoolExecutor(max_workers=4) as pool:rows=list(pool.map(one,rr))
 study.check();study.dump(OUT/'EVENT-DIAGNOSTICS.json',{'rows':rows,'scope':'Overlapping diagnostic windows; these do not partition all error and do not identify a particular internal gate or signal stage.'})
 print('Read-only event diagnostics',len(rows),flush=True)
if __name__=='__main__':main()
