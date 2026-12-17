from pathlib import Path
import sys,json,hashlib,gzip,io,time
import numpy as np
from scipy.io import wavfile
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'shared'))
import runner_store as runner

def dump(p,x): p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
protocol={
 'role':'diagnostic only; unchanged c655 H1, no DSP improvement claim',
 'source_sha256':sha(HERE.parent/'shared/baseline.cpp'),
 'records':'all shared159 known selection/regression, all current c655 golden checks',
 'primary':'complete raw stereo RMS/peak including startup, silence, automation, tails; no lag, alignment, windows, trim, gain fit or normalization',
 'fft':'float64 full-record unwindowed rFFT separately by channel; weight DC=1, Nyquist=1 if even N, other bins=2; normalize by N^2 * channels for mean-square FS',
 'decomposition':'per bin Emag2=(abs(Y)-abs(R))^2; Ephase2=2*(abs(Y)*abs(R)-real(Y*conj(R))); raw signed phase retained in aggregates, negative roundoff recorded and clipped to zero for descriptive percentages; closure reported against direct abs(Y-R)^2 and primary MSE',
 'bands_Hz':[0,40,100,300,1000,3000,10000,'Nyquist'],
 'band_edges':'left closed/right open, last band right closed; DC included; exact edge assigned upper band; all bins assigned once; sample-rate-specific Nyquist',
 'aggregation':'sum band mean-square energies; pooled cohort mean-square weighted by complete stereo sample count; phase share uses clipped phase/(magnitude+clipped phase), null if zero',
 'scope':'benchmark27 table by Fatness/Color/rate; all159 indexed; no optional fresh09/10 acquisition or analysis',
 'prior':'v5/color endpoint biquad effective fits and v8/dense-lf transfer identification plus v22/raw-six driven-bin/window spectra reviewed; this is no-fit full-record error-energy accounting, no private coefficient inference',
 'gates':'finite and exact H0 all159 goldens; unchanged H1 exactly H0; strict nonregression and no lost peak pass; prospective meaningful-improvement screen necessarily fails unchanged control (requires >=1% both RMS/peak on a nonsilent H0 RMS>1e-5 record)'
}
dump(HERE/'PROTOCOL.json',protocol)
dump(HERE/'OUTER-FROZEN-BEFORE.json',{'before_any_build_or_native_output':True,'files':{str(p):sha(p) for p in [Path(__file__),HERE/'PROTOCOL.json',HERE.parent/'shared/runner_store.py']}})
result=runner.trial(HERE/'trial',(HERE.parent/'shared/baseline.cpp').read_text(),protocol)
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
 freq=np.fft.rfftfreq(n,1/r['rate']); edges=[0,40,100,300,1000,3000,10000,r['rate']/2]
 bands=[]
 for b,(lo,hi) in enumerate(zip(edges[:-1],edges[1:])):
  mask=(freq>=lo)&((freq<=hi) if b==6 else (freq<hi))
  bands.append({'low_Hz':lo,'high_Hz':hi,'bins':int(mask.sum()),'residual_MSE':float(direct[mask].sum()),'magnitude_MSE':float(mag[mask].sum()),'phase_signed_MSE':float(phase[mask].sum()),'phase_clipped_MSE':float(clipped[mask].sum())})
 m=float(mag.sum());p=float(phase.sum());pc=float(clipped.sum());d=float(direct.sum());raw=result['rows'][i]['models']['H0']['full']; total=m+pc
 row={'index':i,'id':r['id'],'cohort':r['cohort'],'rate':r['rate'],'Fatness':r['case']['parameters']['Fatness'],'Color':r['case']['parameters']['Color'],'samples':int(y.size),'primary':raw,'fft_residual_MSE':d,'magnitude_MSE':m,'phase_signed_MSE':p,'phase_clipped_MSE':pc,'phase_share':pc/total if total else None,'negative_phase_bins_channels':int((phase<0).sum()),'negative_phase_MSE':float(phase[phase<0].sum()),'closure_signed_MSE':m+p-d,'closure_clipped_MSE':total-d,'parseval_minus_primary_MSE':d-raw['rms_FS']**2,'bands':bands}
 row['dominant_band']=int(np.argmax([b['residual_MSE'] for b in bands]));rows.append(row)
 assert sum(b['bins'] for b in bands)==len(freq)
 assert abs(row['parseval_minus_primary_MSE'])<=max(1e-28,d*1e-12)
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
for p,h in json.loads((HERE/'OUTER-FROZEN-BEFORE.json').read_text())['files'].items():assert sha(Path(p))==h
print(json.dumps({'cohorts':cohorts,'checks':analysis['checks']}),flush=True)
