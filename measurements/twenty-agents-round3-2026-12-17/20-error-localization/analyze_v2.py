from pathlib import Path
import sys,json,hashlib,gzip,io,time
import numpy as np
from scipy.io import wavfile
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'shared'))
import runner_store as runner

def dump(p,x): p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
protocol=json.loads((HERE/'PROTOCOL.json').read_text())
result=json.loads((HERE/'trial/RESULTS.json').read_text())
addendum={'reason':'Original run.py diagnostic halted at record3 because FFT(y)-FFT(ref) cancellation fails a 1e-12 relative-to-tiny-error check; native159 complete and unchanged. Preserve failed check on every row, measure absolute error and separately verify FFT(y-ref) Parseval. Continuation halted at index147 on rfftfreq endpoint roundoff exceeding mathematical Nyquist; V2 clamps floating frequencies to mathematical Nyquist to implement the frozen closed last edge. Prior failures and logs retained. No data, metrics, decomposition or DSP altered.','files':{str(p):sha(p) for p in [Path(__file__),HERE/'analyze.py',HERE/'PROTOCOL.json',HERE/'run.py',HERE/'trial/RESULTS.json',HERE/'OUTER-FROZEN-BEFORE.json']}}
dump(HERE/'ANALYSIS-V2-FROZEN-BEFORE.json',addendum)
records=json.loads((HERE/'trial/RECORDS.json').read_text()); rows=[]
for i,r in enumerate(records):
 with gzip.open(HERE/f'trial/audio/H0/{i:03d}.npy.gz','rb') as f: y=np.load(f).astype(np.float64)
 _,ref=wavfile.read(r['reference']); ref=ref.astype(np.float64)
 n,c=y.shape;Y=np.fft.rfft(y,axis=0);R=np.fft.rfft(ref,axis=0)
 weight=np.full(len(Y),2.);weight[0]=1.
 if n%2==0:weight[-1]=1.
 scale=weight[:,None]/(n*n*c)
 mag=(np.abs(Y)-np.abs(R))**2*scale
 phase=2*(np.abs(Y)*np.abs(R)-np.real(Y*np.conj(R)))*scale
 direct=np.abs(Y-R)**2*scale
 clipped=np.maximum(phase,0)
 freq=np.minimum(np.fft.rfftfreq(n,1/r['rate']),r['rate']/2); edges=[0,40,100,300,1000,3000,10000,r['rate']/2]
 bands=[]
 for b,(lo,hi) in enumerate(zip(edges[:-1],edges[1:])):
  mask=(freq>=lo)&((freq<=hi) if b==6 else (freq<hi))
  bands.append({'low_Hz':lo,'high_Hz':hi,'bins':int(mask.sum()),'residual_MSE':float(direct[mask].sum()),'magnitude_MSE':float(mag[mask].sum()),'phase_signed_MSE':float(phase[mask].sum()),'phase_clipped_MSE':float(clipped[mask].sum())})
 m=float(mag.sum());p=float(phase.sum());pc=float(clipped.sum());d=float(direct.sum());raw=result['rows'][i]['models']['H0']['full']; total=m+pc
 row={'index':i,'id':r['id'],'cohort':r['cohort'],'rate':r['rate'],'Fatness':r['case']['parameters']['Fatness'],'Color':r['case']['parameters']['Color'],'samples':int(y.size),'primary':raw,'fft_residual_MSE':d,'magnitude_MSE':m,'phase_signed_MSE':p,'phase_clipped_MSE':pc,'phase_share':pc/total if total else None,'negative_phase_bins_channels':int((phase<0).sum()),'negative_phase_MSE':float(phase[phase<0].sum()),'closure_signed_MSE':m+p-d,'closure_clipped_MSE':total-d,'parseval_minus_primary_MSE':d-raw['rms_FS']**2,'bands':bands}
 row['dominant_band']=int(np.argmax([b['residual_MSE'] for b in bands]));rows.append(row)
 assert sum(b['bins'] for b in bands)==len(freq)
 row['strict_relative_parseval_check'] = bool(abs(row['parseval_minus_primary_MSE'])<=max(1e-28,d*1e-12))
 residual_fft=np.fft.rfft(y-ref,axis=0)
 row['residual_fft_MSE']=float((np.abs(residual_fft)**2*scale).sum())
 row['residual_fft_minus_primary_MSE']=row['residual_fft_MSE']-raw['rms_FS']**2
 print('FFT',i,r['id'],flush=True)
cohorts={}
for cohort in ['all159','main114','benchmark27','shortwake18']:
 group=rows if cohort=='all159' else [r for r in rows if r['cohort']==cohort];count=sum(r['samples'] for r in group)
 def pool(key):return sum(r['samples']*r[key] for r in group)/count
 bands=[sum(r['samples']*r['bands'][b]['residual_MSE'] for r in group)/count for b in range(7)]
 m,p=pool('magnitude_MSE'),pool('phase_clipped_MSE')
 cohorts[cohort]={'records':len(group),'samples':count,'residual_MSE':pool('fft_residual_MSE'),'magnitude_MSE':m,'phase_clipped_MSE':p,'phase_share':p/(m+p) if m+p else None,'bands_MSE':bands,'bands_percent':[100*b/sum(bands) if sum(bands) else 0 for b in bands]}
analysis={'protocol':protocol,'rows':rows,'cohorts':cohorts,'checks':{'H0_goldens_exact':result['baseline_goldens_exact'],'H0_H1_all159_exact':all(r['models']['H0']['raw_sha256']==r['models']['H1']['raw_sha256'] for r in result['rows']),'all_finite':result['all_finite'],'max_abs_signed_closure_MSE':max(abs(r['closure_signed_MSE']) for r in rows),'max_abs_clipped_closure_MSE':max(abs(r['closure_clipped_MSE']) for r in rows),'max_abs_parseval_MSE':max(abs(r['parseval_minus_primary_MSE']) for r in rows),'total_negative_phase_bins_channels':sum(r['negative_phase_bins_channels'] for r in rows)}}
dump(HERE/'ANALYSIS.json',analysis)

for p,h in addendum['files'].items(): assert sha(Path(p))==h
print(json.dumps({'cohorts':cohorts,'checks':analysis['checks']}),flush=True)
