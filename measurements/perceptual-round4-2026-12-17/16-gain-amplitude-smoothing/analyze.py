from pathlib import Path
import sys,json,csv,hashlib,gzip
import numpy as np
H=Path(__file__).resolve().parent;T=H/'trial'
raw=json.loads((T/'RESULTS.json').read_text());proxy=json.loads((T/'PERCEPTUAL.json').read_text());records=json.loads((T/'RECORDS.json').read_text());summary=json.loads((T/'SUMMARY.json').read_text())
rows=[]
for r,p,rec in zip(raw['rows'],proxy['rows'],records):
 b,c=[r['models'][m]['full'] for m in ('H0','H1')];u,v=[p['models'][m] for m in ('H0','H1')]
 rows.append({'index':r['index'],'id':r['id'],'rms_H0':b['rms_FS'],'rms_H1':c['rms_FS'],'peak_H0':b['peak_FS'],'peak_H1':c['peak_FS'],'rms_delta':c['rms_FS']-b['rms_FS'],'peak_delta':c['peak_FS']-b['peak_FS'],'loss_H0':u['loss_dB_heuristic'],'loss_H1':v['loss_dB_heuristic'],'loss_delta':v['loss_dB_heuristic']-u['loss_dB_heuristic'],'spectral_p95_delta':v['erb_abs_dB']['p95']-u['erb_abs_dB']['p95'],'envelope_p95_delta':v['envelope_abs_dB']['p95']-u['envelope_abs_dB']['p95'],'ild_p95_delta':v['ild_abs_dB']['p95']-u['ild_abs_dB']['p95'],'strict_fail':not r['nonregression'],'proxy_fail':r['id'] in proxy['proxy_guard_failures'],'gain_events':sum('Gain' in x['parameters'] for x in rec['case'].get('events',[]))})
for name,subset in [('ALL-RECORDS.csv',rows),('FAILURES.csv',[r for r in rows if r['strict_fail'] or r['proxy_fail']]),('AUTOMATION.csv',[r for r in rows if r['gain_events']])]:
 with (H/name).open('w') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(subset)
for r in raw['rows']:
 for m in ('H0','H1'):
  with gzip.open(T/'audio'/m/f"{r['index']:03d}.npy.gz",'rb') as f:y=np.load(f)
  assert np.isfinite(y).all() and hashlib.sha256(y.tobytes()).hexdigest()==r['models'][m]['raw_sha256']
worst=max(rows,key=lambda r:r['rms_delta']);lost=[r['id'] for r in raw['rows'] if r['models']['H0']['full']['pass_1e_6'] and not r['models']['H1']['full']['pass_1e_6']]
auto=[r for r in rows if r['gain_events']]
print(json.dumps({'worst':worst,'lost_passes':lost,'automation':auto,'proxy_failures':len(proxy['proxy_guard_failures'])},indent=2))
report=f'''# InputGain amplitude-coordinate smoothing: rejected

One fixed candidate was compiled and tested against all159 known records. All159 H0 goldens reproduced exactly; all318 complete native arrays are finite and their decompressed raw hashes were independently checked. Raw RMS improves0/regresses63/ties96; peak regresses44. Existing ≤1e-6FS peak passes fall53→50. Shared prospective proxy rejects: mean loss {proxy['baseline_mean_loss_dB']:.12g}→{proxy['candidate_mean_loss_dB']:.12g}dB;15 records violate the >.25dB p95 guard. No strong spectral improvement occurs.

The added Float InputGain amplitude state resets to1 and targets public fastdecibels(Float targetInputGain). It uses the unchanged Float FMA/decay/stagnation step and inherited per-sample clock, including asleep processing. On the Gain stage's own wake, expired sleep snaps to target; shortwake scalar replay starts at1 for gainQuiet samples. It does not use compQuiet as this coordinate's clock. The original dB gain state, partial bundle replay and all compressor threshold/makeup helpers stay intact so they retain their original control trajectories. The only intended audio change is p.inGain consuming the new amplitude state. Downstream signal-dependent gate/envelope outcomes can consequently change.

Prior coverage reviewed: all three earlier experiment tables, Gain mapping/wide-range/state experiments, Color power-amplitude and makeup amplitude studies, and research_sample_gain.py modes0..7. The earlier Gain studies concern range, parameter/state compatibility, dB Float/Double smoothing and combined topology; Color/makeup coordinates concern different stages. No exact InputGain linear-amplitude duplicate was found in this bounded review; this does not establish exhaustive historical novelty. No parameter fitting or sweeps occurred. One candidate was selected before outputs.

Worst fullraw RMS regression is {worst['id']}: {worst['rms_H0']:.12g}→{worst['rms_H1']:.12g}FS, peak {worst['peak_H0']:.12g}→{worst['peak_H1']:.12g}FS. Lost strict passes: {', '.join(lost)}. Full raw and proxy negatives remain in ALL-RECORDS.csv, FAILURES.csv, trial/RESULTS.json and trial/PERCEPTUAL.json. AUTOMATION.csv identifies records containing Gain events; these data compare numerical automation behavior, without a human listening result. There is no evidence supporting a perceptual improvement or adoption, and no inaudibility claim.

Reproducibility: run.py, candidate.cpp, PROTOCOL.json and OUTER-FREEZE-BEFORE.json freeze outer script/source/protocol/shared proxy before build/output. trial/FROZEN-BEFORE.json freezes all159 input/reference/golden mappings and strict compiler inputs; trial/H1.patch is the exact source delta; trial/BUILD.json records both native commands and library hashes. The outer hashes were verified after scoring. trial/RECORDS.json maps all inputs, reference audio, goldens, controls and schedules. trial/audio/H0/000.npy.gz through158.npy.gz and corresponding H1 paths retain all318 full stereo outputs as lossless compressed hardlinks. The immutable shared proxy hash is {proxy['method_sha256']}.

No alignment, trimming, normalization, fitted gain or new reference acquisition was used. These are known selection/regression data. Human blinded listening, genuinely fresh fixed-source validation, wrapper/MPC and realtime CPU checks were not performed for this rejected candidate. Product sources, parameters, SDK, Git and device state were untouched.
'''
(H/'REPORT.md').write_text(report)
art={str(p.relative_to(H)):hashlib.sha256(p.read_bytes()).hexdigest() for p in H.rglob('*') if p.is_file() and p.name!='ARTIFACTS.json'}
(H/'ARTIFACTS.json').write_text(json.dumps(art,indent=2)+'\n')
