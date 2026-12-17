"""Frozen exploratory screening features. Not an audibility test or validated hearing model."""
from pathlib import Path
import gzip,json,hashlib
import numpy as np
from scipy import signal
from scipy.io import wavfile

def load_array(p):
 p=Path(p)
 if not p.exists() and Path(str(p)+'.gz').exists():p=Path(str(p)+'.gz')
 if p.suffix=='.gz':
  with gzip.open(p,'rb') as f:return np.load(f,allow_pickle=False)
 if p.suffix=='.npz':
  with np.load(p,allow_pickle=False) as z:return z['audio'] if 'audio' in z else z[z.files[0]]
 return np.load(p,allow_pickle=False)
def _stats(x):
 x=np.asarray(x)
 return {'mean':float(np.mean(x)),'p95':float(np.percentile(x,95)),'max':float(np.max(x)),'count':int(x.size)} if x.size else {'mean':0.,'p95':0.,'max':0.,'count':0}
def _db(x):return 10*np.log10(np.maximum(x,1e-30))
def features(y,ref,rate):
 y=np.asarray(y,dtype=np.float64);ref=np.asarray(ref,dtype=np.float64)
 assert y.shape==ref.shape and y.ndim==2 and np.isfinite(y).all() and np.isfinite(ref).all()
 err=y-ref;nfft=int(2**round(np.log2(rate*.0426666666667)));hop=nfft//4
 def spec(a):return signal.stft(a,fs=rate,window='hann',nperseg=nfft,noverlap=nfft-hop,nfft=nfft,boundary='zeros',padded=True,axis=0)[2]
 Y=spec(y);Z=spec(ref);f=np.fft.rfftfreq(nfft,1/rate)
 erb=lambda hz:21.4*np.log10(1+.00437*hz)
 edges=np.linspace(erb(20),erb(min(18000,.45*rate)),26);ef=erb(f);weights=[]
 for a,b,c in zip(edges[:-2],edges[1:-1],edges[2:]):weights.append(np.maximum(0,np.minimum((ef-a)/(b-a),(c-ef)/(c-b))))
 W=np.asarray(weights);factor=np.full(len(f),2.);factor[0]=factor[-1]=1.
 def bands(s):return np.einsum('bf,fct,f->bct',W,abs(s)**2,factor,optimize=True)
 py,pr,pe=bands(Y),bands(Z),bands(Y-Z);active=(pr>=np.max(pr)*1e-6)&(pr>=1e-9)
 delta=np.abs(_db(py)-_db(pr));spectral=_stats(delta[active]);etr=_stats((_db(pe)-_db(pr))[active])
 stereo=active[:,0,:]&active[:,1,:]
 ild=_stats(np.abs((_db(py[:,0,:])-_db(py[:,1,:]))-(_db(pr[:,0,:])-_db(pr[:,1,:])))[stereo])
 size=max(1,int(round(.010*rate)));step=max(1,size//2)
 def env(a):
  pad=np.pad(a,((0,size),(0,0)));sq=np.concatenate((np.zeros((1,a.shape[1])),np.cumsum(pad*pad,axis=0)),axis=0);start=np.arange(0,len(a),step)
  return (sq[start+size]-sq[start])/size
 ey,er=env(y),env(ref);ea=(er>=np.max(er)*1e-6)&(er>=1e-6)
 envelope=_stats(np.abs(_db(ey)-_db(er))[ea]);inactive=~active
 loss=spectral['mean']+.5*envelope['mean']+.25*ild['mean']
 return {'raw_rms_FS':float(np.sqrt(np.mean(err*err))),'raw_peak_FS':float(np.max(abs(err))),'reference_rms_dBFS':float(_db(np.mean(ref*ref))),'active':bool(active.any()),'erb_abs_dB':spectral,'envelope_abs_dB':envelope,'ild_abs_dB':ild,'error_to_reference_band_dB':etr,'inactive_candidate_band_max_dBFS':float(np.max(_db(py[inactive]))) if inactive.any() else -300.,'loss_dB_heuristic':float(loss)}
def trial_scores(folder,out=None):
 folder=Path(folder);records=json.loads((folder/'RECORDS.json').read_text());rows=[]
 for i,r in enumerate(records):
  refpath=r.get('actual_reference',r['reference']);sr,ref=wavfile.read(refpath);assert sr==r['rate']
  row={'index':i,'id':r['id'],'rate':sr,'models':{}}
  for label in ['H0','H1']:
   stem=folder/'audio'/label/f'{i:03d}.npy';candidates=[stem,Path(str(stem)+'.gz'),stem.with_suffix('.npz')];p=next(p for p in candidates if p.exists())
   row['models'][label]=features(load_array(p),ref,sr)
  rows.append(row)
 active=[r for r in rows if r['models']['H0']['active']];b=np.mean([r['models']['H0']['loss_dB_heuristic'] for r in active]) if active else 0.;c=np.mean([r['models']['H1']['loss_dB_heuristic'] for r in active]) if active else 0.
 regress=[];strong=[]
 for r in rows:
  x,z=[r['models'][m] for m in ['H0','H1']]
  if z['erb_abs_dB']['p95']-x['erb_abs_dB']['p95']>.25 or z['envelope_abs_dB']['p95']-x['envelope_abs_dB']['p95']>.25 or z['ild_abs_dB']['p95']-x['ild_abs_dB']['p95']>.25:regress.append(r['id'])
  if x['erb_abs_dB']['p95']>.5 and x['erb_abs_dB']['p95']-z['erb_abs_dB']['p95']>=.25:strong.append(r['id'])
 material=(b-c>=.02 and c<=.95*b) or bool(strong)
 result={'method_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'status':'PROMISING_PROXY_ONLY' if material and not regress else 'NO_PROXY_PROMOTION','not_an_audibility_certificate':True,'records':len(rows),'active_records':len(active),'baseline_mean_loss_dB':float(b),'candidate_mean_loss_dB':float(c),'material_improvement':bool(material),'proxy_guard_failures':regress,'strong_spectral_improvements':strong,'rows':rows}
 p=Path(out) if out else folder/'PERCEPTUAL.json';p.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n');return result
