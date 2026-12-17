from pathlib import Path
import json
R=Path(__file__).resolve().parent
labels={1:'Color sleep clock',2:'Knob-before-Hz smoothing',3:'Headroom knee coordinate',4:'Fused canonical DF2 Color',5:'Shared-direction channel envelopes',6:'Attenuation-domain smoothing',7:'6dB compressor knee',8:'Hermite limiter knee',9:'Log-rate HP interpolation',10:'Fastapprox off-rate control decay',11:'Coupled rotation Color',12:'Pole/zero coefficient ramp',13:'Two-tap detector averaging',14:'Two-stage release',15:'Threshold dB smoothing',16:'Makeup amplitude smoothing',17:'Float feedback coefficients',18:'Float feedforward coefficients',19:'Prewarped band-edge Color',20:'Spectral error diagnostic'}
lines=['# Third twenty-agent results','', 'Counts include tiny numerical differences and do not measure audibility. Selection screening is separate from fresh validation. All original failures remain retained.','', '| Agent / tested mechanism | Records | RMS better / worse | Peak worse | Peak passes H0 → H1 | Disposition |','|---|---:|---:|---:|---:|---|'];rows=[]
for d in sorted(R.glob('[0-9][0-9]-*')):
 if not d.is_dir():continue
 n=int(d.name[:2]);ss=list(d.glob('trial/SUMMARY.json'))+list(d.glob('trial-retry/SUMMARY.json'))
 if ss:s=json.loads(ss[-1].read_text())
 elif n==3:s=json.loads((d/'RESULTS.json').read_text())['summary']
 else:continue
 disposition='Reject both screens'
 if n==9:disposition='Selection passed; fresh35 failed'
 if n==10:disposition='Engineering selection passed; fresh20 failed'
 if n==20:disposition='Diagnostic; unchanged native source'
 lines.append(f"| [{n:02d} {labels[n]}]({d.name}/REPORT.md) | {s['records']} | {s['rms_improved']} / {s['rms_regressed']} | {s['peak_regressed']} | {s['baseline_passes']} → {s['candidate_passes']} | {disposition} |")
 rows.append({'experiment':d.name,'tested_mechanism':labels[n],'disposition':disposition,'summary':s})
(R/'EXPERIMENT-TABLE.md').write_text('\n'.join(lines)+'\n');(R/'EXPERIMENT-SUMMARY.json').write_text(json.dumps(rows,indent=2)+'\n');print({'experiments':len(rows)})
