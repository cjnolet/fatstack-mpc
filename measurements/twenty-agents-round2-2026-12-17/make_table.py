from pathlib import Path
import json
R=Path(__file__).resolve().parent
lines=['Counts include tiny numerical changes; they do not measure audibility or the size of improvement. See each frozen protocol for its acceptance gates. All failures remain retained.','', '| Experiment | RMS better | RMS worse | Peak worse | Existing passes H0 → H1 |','|---|---:|---:|---:|---:|']
for d in sorted(p for p in R.iterdir() if p.is_dir() and p.name[:2].isdigit()):
    ss=list(d.glob('trial/SUMMARY.json'))
    if d.name.startswith('01-'):
        lines.append(f'| [{d.name}]({d.name}/REPORT.md) | See report | 7 tiny overlap increases | 0 overlap | Overlap53→53; expanded16:2→12 |');continue
    if d.name.startswith('02-'):
        lines.append(f'| [{d.name}]({d.name}/REPORT.md) | 39 legacy audio cases exact | Host integration blocked | — | Offline migration primitive only |');continue
    if d.name.startswith('09-'):
        lines.append(f'| [{d.name}]({d.name}/REPORT.md) | Callback diagnostic | No source candidate | — | 36 reference waveforms callback/repeat exact |');continue
    if not ss: continue
    s=json.loads(ss[0].read_text())
    lines.append(f"| [{d.name}]({d.name}/REPORT.md) | {s['rms_improved']} | {s['rms_regressed']} | {s['peak_regressed']} | {s['baseline_passes']} → {s['candidate_passes']} |")
(R/'EXPERIMENT-TABLE.md').write_text('\n'.join(lines)+'\n')
print('\n'.join(lines))
