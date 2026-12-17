from pathlib import Path
import json
R=Path(__file__).resolve().parent
names={1:'Fresh musical baseline and blind ABX',2:'Double Color trajectory',3:'Continuous Color coefficients',4:'Fit Color frequency law',5:'Fit Color bandwidth/boost',6:'Nominal HP pair',7:'Float coefficient history',8:'All-Float Color audio',9:'Float Color target endpoints',10:'Residual Color',11:'Fit compressor curve',12:'Fit attack/release',13:'Knob-coordinate smoothing',14:'Fit Color timing',15:'Sidechain highpass',16:'Gain amplitude smoothing',17:'Analytic limiter',18:'ADAA limiter',19:'Worst-case listening localization',20:'Separate Wide Experimental identity'}
lines=['# Twenty perceptual experiments','', 'Scores below are heuristic screening features, not hearing thresholds. Older raw regressions are preserved in each report. Grid fits may legitimately retain the unchanged baseline.','', '| Agent / idea | Main records | Baseline → candidate proxy score | Outcome |','|---|---:|---:|---|'];out=[]
for d in sorted(R.glob('[0-9][0-9]-*')):
 if not d.is_dir():continue
 n=int(d.name[:2]);report=d/'REPORT.md';assert report.exists(),report
 candidates=[d/'trial/PERCEPTUAL.json',d/'PERCEPTUAL.json']
 p=next((p for p in candidates if p.exists()),None)
 if p:
  s=json.loads(p.read_text());a=s['baseline_mean_loss_dB'];b=s['candidate_mean_loss_dB'];count=s['records'];score=f'{a:.6g} → {b:.6g}';status=s['status']
 else:count=159;score='Diagnostic';status='No DSP change'
 if n in [4,5,11,12,14]:status='Fit retained baseline'
 if n==1:status='Listening kit; no human results'
 if n==19:status='Persistent errors localized; listening kit'
 if n==20:status='Capability gain; actual fresh8 proxy passes; audibility unverified'
 lines.append(f'| [{n:02d} {names[n]}]({d.name}/REPORT.md) | {count} | {score} | {status} |')
 out.append({'experiment':d.name,'idea':names[n],'report':str(report.relative_to(R)),'outcome':status,'proxy_file':str(p.relative_to(R)) if p else None})
assert len(out)==20
(R/'EXPERIMENT-TABLE.md').write_text('\n'.join(lines)+'\n');(R/'EXPERIMENT-SUMMARY.json').write_text(json.dumps(out,indent=2)+'\n');print('20 experiments indexed')
