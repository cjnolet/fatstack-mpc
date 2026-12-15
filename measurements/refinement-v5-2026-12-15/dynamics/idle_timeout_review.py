"""Read-only stage-idle diagnostics on root-owned v5 audio; no new probes."""
from pathlib import Path
import json,hashlib
import numpy as np
from scipy.io import wavfile
ROOT=Path(__file__).resolve().parents[3]
IDLE=ROOT/'measurements/refinement-v5-2026-12-15/idle'
OUT=Path(__file__).resolve().parent
P=.9999858472729102
G1=1.1219635009765625
Q=1e-5

def end64(n):return ((int(n)+63)//64)*64

def suffix_first(good,starts):
 suffix=np.logical_and.accumulate(np.asarray(good,dtype=bool)[::-1])[::-1];which=np.flatnonzero(suffix)
 return int(starts[which[0]]) if len(which) else None

def block_summary(x,y,rate,onset):
 n=len(x);starts=np.arange(0,n,64);last=slice(n-int(.2*rate),n)
 slope=np.sum(x[last]*y[last],axis=0)/np.sum(x[last]*x[last],axis=0)
 residual=y-x*slope;late_error=float(np.max(abs(residual[last])));late_level=float(np.max(abs(y[last])));is_gain_only=late_error/max(late_level,1e-30)<2e-6
 tol=float(max(1e-11,8*np.finfo(np.float32).eps*late_level))
 errors=[float(np.max(abs(residual[s:s+64]))) for s in starts]
 gain_first=suffix_first(np.array(errors)<=tol,starts) if is_gain_only else None
 exact=[bool(np.array_equal(x[s:s+64],y[s:s+64])) for s in starts]
 identity=suffix_first(exact,starts)
 near=[bool(np.max(abs(y[s:s+64]-x[s:s+64]))<=2e-18) for s in starts]
 near_identity=suffix_first(near,starts)
 exact_samples=np.all(x==y,axis=1);sums=np.r_[0,np.cumsum(exact_samples.astype(int))];windows=np.flatnonzero(sums[32:]-sums[:-32]==32);windows=windows[windows>=onset+rate//2];first32=int(windows[0]) if len(windows) else None
 above=np.flatnonzero(np.max(abs(y),axis=1)>Q);lastabove=int(above[-1]) if len(above) else None
 timeout=end64(rate);global_deadline=end64(lastabove+1)+timeout if lastabove is not None else None
 return {'late_slope':slope.tolist(),'late_gain_only':bool(is_gain_only),'late_fit_max_abs_residual':late_error,
  'gain_only_tolerance':tol,'first_sustained_gain_only64':gain_first,'first_sustained_bitwise_identity64':identity,
  'first_sustained_near_identity64_tolerance2e_18':near_identity,'first_exact_identity_window32':first32,
  'last_external_output_above_threshold':lastabove,'timeout_rounded64':timeout,'global_output_gate_deadline':global_deadline,
  'identity_minus_global_deadline':near_identity-global_deadline if near_identity is not None and global_deadline is not None else None}

def transfers(x,y,rate,onset):
 # Identification only: complex carrier response in each64frame chunk.
 result=[];previous=None
 start=end64(onset+int(.7*rate));stop=min(len(x)-64,onset+int(1.4*rate))
 for s in range(start,stop,64):
  t=np.arange(s,s+64)/rate;hs=[]
  for ch in [0,1]:
   quad=(3e-6*np.sin(2*np.pi*997*t+.23)) if ch==0 else (3e-6*np.cos(2*np.pi*431*t+.41))
   design=np.column_stack((x[s:s+64,ch],quad,np.ones(64)*3e-6))
   fitted=np.linalg.lstsq(design,y[s:s+64,ch],rcond=None)[0];hs.append(complex(fitted[0],fitted[1]))
  if previous is not None:
   jump=max(abs(hs[ch]-previous[ch]) for ch in [0,1]);result.append({'frame':s,'jump':float(jump),
    'before_magnitude':[abs(h) for h in previous],'after_magnitude':[abs(h) for h in hs],
    'before_phase':[float(np.angle(h)) for h in previous],'after_phase':[float(np.angle(h)) for h in hs]})
  previous=hs
 return sorted(result,key=lambda r:r['jump'],reverse=True)[:8]

rows=[];hashes={}
for rate in [44100,96000]:
 for probe,onset in [('kick17',17),('kick8193',8193),('left_kick17',17)]:
  path=IDLE/f'input-{rate}/{probe}.wav';x=wavfile.read(path)[1].astype(float);hashes[str(path)]=hashlib.sha256(path.read_bytes()).hexdigest()
  f0=wavfile.read(IDLE/f'reference-{rate}/F0/{probe}.wav')[1].astype(float)
  inferred_filter=f0/(G1*P);above=np.flatnonzero(np.max(abs(inferred_filter),axis=1)>Q);filterlast=int(above[-1]) if len(above) else None
  for case in ['F0','Ftiny','F1','F25','F50','F100','F0_Gneg12','F0_Gpos12','F50_Gneg12','F50_Gpos12','F50_C50']:
   path=IDLE/f'reference-{rate}/{case}/{probe}.wav';y=wavfile.read(path)[1].astype(float);hashes[str(path)]=hashlib.sha256(path.read_bytes()).hexdigest()
   row={'rate':rate,'case':case,'probe':probe,'onset':onset,**block_summary(x,y,rate,onset),
    'inferred_pre_makeup_filter_last_above':filterlast,'inferred_upstream_deadline':end64(filterlast+1)+end64(rate) if filterlast is not None else None}
   if case in ['F0','F0_Gneg12','F0_Gpos12'] and probe in ['kick17','kick8193']:row['largest_transfer_jumps']=transfers(x,y,rate,onset)
   rows.append(row)
report={'scope':'Read-only existing root idle recordings. Slope/complex fits identify stage transitions only, never acceptance or level correction.',
 'threshold':Q,'chunk_frames':64,'deadline_hypothesis':'ceil((last_above+1)/64)*64 +ceil(rate/64)*64',
 'rows':rows,'source_audio_hashes':hashes}
(OUT/'idle-timeout-review.json').write_text(json.dumps(report,indent=2)+'\n')
for row in rows:
 if row['probe']=='kick17':print(row['rate'],row['case'],'gainOnly',row['first_sustained_gain_only64'],'identity',row['first_sustained_bitwise_identity64'],'globalPrediction',row['global_output_gate_deadline'],'identityresid',row['identity_minus_global_deadline'],'upstream',row['inferred_upstream_deadline'],'slope',row['late_slope'])
for row in rows:
 if row['case']=='F0_Gneg12' and row['probe']=='kick17':
  print('JUMPS',row['rate'],json.dumps(row['largest_transfer_jumps'][:5]))
