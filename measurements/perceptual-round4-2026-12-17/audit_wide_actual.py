from pathlib import Path
import json,sys,numpy as np,hashlib
from scipy.io import wavfile
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'shared'));import perceptual as P
D=R/'20-wide-identity/fresh';records=json.loads((D/'RECORDS.json').read_text());report=json.loads((D/'WRAPPER-RESULTS.json').read_text())['rows'];rows=[]
for i,(r,s) in enumerate(zip(records,report)):
 sr,ref=wavfile.read(r['reference']);wp=D/f"wrapper-{r['rate']}"/r['name']/Path(r['input']).name;wr,y=wavfile.read(wp);assert wr==sr==r['rate'] and y.shape==ref.shape and np.isfinite(y).all()
 actual=P.features(y,ref,sr)
 for key in ['raw_rms_FS','raw_peak_FS','loss_dB_heuristic']:assert abs(actual[key]-s['wrapper'][key])<1e-12,(r['id'],key)
 for label in ['H0','H1']:
  native_features=P.features(P.load_array(D/'audio'/label/f'{i:03d}.npy.gz'),ref,sr)
  for key in ['raw_rms_FS','raw_peak_FS','loss_dB_heuristic']:assert abs(native_features[key]-s['models'][label][key])<1e-12,(r['id'],label,key)
 n=P.load_array(D/'audio/H1'/f'{i:03d}.npy.gz');delta=float(np.max(abs(y.astype(float)-n.astype(float))));assert delta==s['wrapper_vs_native_peak_FS']
 rows.append({'id':r['id'],'wrapper_peak_FS':actual['raw_peak_FS'],'wrapper_rms_FS':actual['raw_rms_FS'],'wrapper_vs_native_peak_FS':delta,'wrapper_raw_peak_pass_1e_6':actual['raw_peak_FS']<=1e-6})
freeze=json.loads((R/'01-musical-abx/attempt1-event-harness-failure/FROZEN-BEFORE.json').read_text());oldpath=str(R/'01-musical-abx/run.py');archived=R/'01-musical-abx/attempt1-event-harness-failure/run.py';assert hashlib.sha256(archived.read_bytes()).hexdigest()==freeze['files'][oldpath]
(R/'AUDIT-WIDE-ACTUAL.json').write_text(json.dumps({'actual_vst3_reference_records':len(rows),'all_metrics_recomputed_match':True,'raw_peak_passes':sum(x['wrapper_raw_peak_pass_1e_6'] for x in rows),'rows':rows},indent=2)+'\n')
(R/'AUDIT-RELOCATED-FAILED-FREEZE.json').write_text(json.dumps({'historical_path':oldpath,'archived_failed_attempt_copy':str(archived),'sha256_matches_original_freeze':True,'explanation':'Corrected retry uses original script path; failed script byte-exact copy is retained in attempt folder. Raw manifest mismatch remains visible, not waived.'},indent=2)+'\n')
print({'fresh_actual_audio_audited':len(rows),'raw_peak_passes':sum(x['wrapper_raw_peak_pass_1e_6'] for x in rows),'max_wrapper_native_FS':max(x['wrapper_vs_native_peak_FS'] for x in rows)})
