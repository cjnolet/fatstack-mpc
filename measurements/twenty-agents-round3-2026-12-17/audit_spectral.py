from pathlib import Path
import json,gzip,numpy as np
from scipy.io import wavfile
R=Path(__file__).resolve().parent;records=json.loads((R/'shared/DATASETS.json').read_text());mse=mag=phase=low=0.;samples=0
for i,r in enumerate(records):
 if r['cohort']!='benchmark27':continue
 with gzip.open(R/'20-error-localization/trial/audio/H0'/f'{i:03d}.npy.gz','rb') as f:y=np.load(f).astype(float)
 _,ref=wavfile.read(r['reference']);ref=ref.astype(float);n=len(y);s=y.size
 Y=np.fft.fft(y,axis=0);Z=np.fft.fft(ref,axis=0);E=np.fft.fft(y-ref,axis=0);freq=abs(np.fft.fftfreq(n,1/r['rate']));norm=float(n*n*y.shape[1])
 mse+=float(np.sum(abs(E)**2)/norm)*s;mag+=float(np.sum((abs(Y)-abs(Z))**2)/norm)*s
 phase+=float(np.sum(np.maximum(2*(abs(Y)*abs(Z)-np.real(Y*np.conj(Z))),0))/norm)*s
 low+=float(np.sum(abs(E[(freq>=40)&(freq<300)])**2)/norm)*s;samples+=s
actual={'records':27,'samples':samples,'residual_MSE':mse/samples,'phase_share':phase/mse,'40_300Hz_share':low/mse,'method':'Independent full complex FFT, both frequency signs, residual FFT for band energy; no window/alignment/fit.'}
expected=json.loads((R/'20-error-localization/ANALYSIS.json').read_text())['cohorts']['benchmark27']
assert abs(actual['residual_MSE']-expected['residual_MSE'])<1e-17
assert abs(actual['phase_share']-expected['phase_share'])<1e-8
assert abs(actual['40_300Hz_share']-sum(expected['bands_percent'][1:3])/100)<1e-10
(R/'AUDIT-SPECTRAL.json').write_text(json.dumps(actual,indent=2)+'\n');print(actual)
