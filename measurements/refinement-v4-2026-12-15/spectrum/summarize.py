#!/usr/bin/env python3
"""Summarize frozen actual-plugin warm full-spectrum comparisons; no fitting."""
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.io import wavfile

ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).resolve().parent
DATA=ROOT/'measurements/model-v2-2026-12-14/spectrum'
RATES=(44100,48000,96000)


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def raw(a,b):
    e=b-a;r=float(np.sqrt(np.mean(e*e)));level=float(np.sqrt(np.mean(a*a)))
    return {'max_abs_error':float(np.max(abs(e))),'rms_error':r,
            'relative_rms_error_db':float(20*np.log10(max(r,1e-30)/max(level,1e-30))),
            'samples_above_1e_minus6':int(np.count_nonzero(abs(e)>1e-6)),
            'passes_1e_minus6':bool(np.max(abs(e))<=1e-6)}


def summarize(group):
    result={'cases':len(group)}
    for label in ('v023','v024'):
        result[label]={'maximum_absolute_sample_error':max(x[label]['max_abs_error'] for x in group),
                       'mean_case_rms_error':float(np.mean([x[label]['rms_error'] for x in group])),
                       'median_relative_rms_error_db':float(np.median([x[label]['relative_rms_error_db'] for x in group])),
                       'passing_cases_1e_minus6':sum(x[label]['passes_1e_minus6'] for x in group)}
    for metric in ('max_abs_error','rms_error'):
        result[metric+'_change_counts']={name:sum(compare(x['v024'][metric],x['v023'][metric]) for x in group)
            for name,compare in [('improved',lambda a,b:a<b),('worsened',lambda a,b:a>b),('equal',lambda a,b:a==b)]}
    return result


def main():
    freeze=json.loads((OUT/'run-freeze-before.json').read_text())
    for p,digest in freeze['files'].items():
        if sha(ROOT/p)!=digest:raise ValueError('Frozen dependency changed: '+p)
    for value in freeze['plugins'].values():
        if sha(Path(value['binary_path']))!=value['binary_sha256']:raise ValueError('Frozen plugin changed')
    for role,rate in [(v,r) for v in ('v023','v024') for r in RATES]:
        sums=json.loads((DATA/f'checksums-{role}-{rate}.json').read_text())
        for p in sums['files']:
            if sha(DATA/p['file'])!=p['sha256']:raise ValueError('Output hash changed')
    rows=[];band_rows=[];regions=[]
    for rate in RATES:
        old=json.loads((OUT/f'v023-{rate}/results.json').read_text())
        new=json.loads((OUT/f'v024-{rate}/results.json').read_text())
        for case in old['cases']:
            setting,probe=case['setting'],case['probe']
            sr,a=wavfile.read(DATA/f'reference-{rate}'/setting/probe)
            if sr!=rate or a.dtype!=np.float32 or a.shape!=(rate*4+17,2):raise ValueError('Reference layout drift')
            a=a.astype(float);row={'sample_rate':rate,'setting':setting,'probe':probe,'frames':len(a)}
            for role in ('v023','v024'):
                sr,b=wavfile.read(DATA/f'{role}-{rate}'/setting/probe)
                if sr!=rate or b.dtype!=np.float32 or b.shape!=a.shape or not np.isfinite(b).all():raise ValueError('Candidate layout drift')
                row[role]=raw(a,b.astype(float))
            rows.append(row)
        lookup={(x['setting'],x['probe'],x['band']):x for x in old['bands']}
        for x in new['bands']:
            y=lookup[x['setting'],x['probe'],x['band']]
            band_rows.append({'sample_rate':rate,'setting':x['setting'],'probe':x['probe'],'band':x['band'],
                'low_hz':x['low_hz'],'high_hz':x['high_hz'],'eligible':x['level_summary_eligible'],
                'level_abs_db_before':y['absolute_level_error_db'],'level_abs_db_after':x['absolute_level_error_db'],
                'relative_wave_mse_db_before':y['relative_wave_mse_db'],'relative_wave_mse_db_after':x['relative_wave_mse_db'],
                'error_power_before':y['error_power'],'error_power_after':x['error_power']})
        for label in ('audible','ultrasonic','near-nyquist'):
            selected=[x for x in band_rows if x['sample_rate']==rate and x['band']==label and x['eligible']]
            regions.append({'sample_rate':rate,'band':label,'v023':old['summary'][label],'v024':new['summary'][label],
                'residual_power_improved':sum(x['error_power_after']<x['error_power_before'] for x in selected),
                'residual_power_worsened':sum(x['error_power_after']>x['error_power_before'] for x in selected),
                'residual_power_equal':sum(x['error_power_after']==x['error_power_before'] for x in selected)})
    detail=[]
    for rate in RATES:
        for band in dict.fromkeys(x['band'] for x in band_rows if x['sample_rate']==rate):
            g=[x for x in band_rows if x['sample_rate']==rate and x['band']==band and x['eligible']]
            detail.append({'sample_rate':rate,'band':band,'eligible_cases':len(g),
                'mean_level_abs_db_before':float(np.mean([x['level_abs_db_before'] for x in g])),
                'mean_level_abs_db_after':float(np.mean([x['level_abs_db_after'] for x in g])),
                'median_relative_wave_mse_db_before':float(np.median([x['relative_wave_mse_db_before'] for x in g])),
                'median_relative_wave_mse_db_after':float(np.median([x['relative_wave_mse_db_after'] for x in g])),
                'residual_power_worsened':sum(x['error_power_after']>x['error_power_before'] for x in g)})
    report={'scope':'Actual frozen v023 and v024 plugins, same reference recordings, one full warmup cycle. '
        'All full-recording sample positions/levels retained, no alignment or gain normalization. '
        'Existing spectrum probes are regression data, not unseen model validation. Welch band '
        'power/MSE summaries supplement raw sample max/RMS and do not establish identity.',
        'absolute_sample_tolerance':1e-6,
        'aggregate':summarize(rows),'per_rate':{str(r):summarize([x for x in rows if x['sample_rate']==r]) for r in RATES},
        'regions':regions,'per_band':detail,'raw_cases':rows,
        'raw_regressions':[x for x in rows if x['v024']['max_abs_error']>x['v023']['max_abs_error'] or x['v024']['rms_error']>x['v023']['rms_error']],
        'source_sha256':sha(Path(__file__))}
    (OUT/'comparison.json').write_text(json.dumps(report,indent=2)+'\n')
    with (OUT/'bands-comparison.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(band_rows[0]));w.writeheader();w.writerows(band_rows)
    lines=['# Warm full-spectrum validation','',report['scope'],'',
        '| Rate | Raw max v023 → v024 | Mean case RMS v023 → v024 | RMS improved/worse/equal | Pass ≤1e-6 v023 → v024 |',
        '|---|---:|---:|---:|---:|']
    for rate in RATES:
        v=report['per_rate'][str(rate)];a,b=v['v023'],v['v024'];c=v['rms_error_change_counts']
        lines.append(f"| {rate} | {a['maximum_absolute_sample_error']:.7g} → {b['maximum_absolute_sample_error']:.7g} | {a['mean_case_rms_error']:.7g} → {b['mean_case_rms_error']:.7g} | {c['improved']}/{c['worsened']}/{c['equal']} | {a['passing_cases_1e_minus6']} → {b['passing_cases_1e_minus6']} |")
    lines+=['','| Rate/region | Mean absolute band level error dB v023 → v024 | Median relative residual MSE dB v023 → v024 | Residual power improved/worse/equal |',
        '|---|---:|---:|---:|']
    for v in regions:
        a,b=v['v023'],v['v024']
        lines.append(f"| {v['sample_rate']} / {v['band']} | {a['mean_absolute_band_level_error_db']:.7g} → {b['mean_absolute_band_level_error_db']:.7g} | {a['median_relative_wave_mse_db']:.4f} → {b['median_relative_wave_mse_db']:.4f} | {v['residual_power_improved']}/{v['residual_power_worsened']}/{v['residual_power_equal']} |")
    lines+=['','All 81 cases and every regression remain in comparison.json. Detailed octave-like bands are in bands-comparison.csv; each role/rate folder also retains its original bands.csv and 96 logarithmic-cell spectra.csv.',
        '', 'The white-noise input reaches Nyquist; chirps cover20Hz through.49Fs. PSD summaries use32768-sample overlapping Hann windows with zero extension only for boundary coverage. Low-reference bands below−120dBFS are flagged and excluded from level summaries; their raw measurements remain in the per-role reports. The raw complete-waveform sample metrics have no such exclusion.',
        '', 'Warmup suppresses cold-start behavior; this is a settled diagnostic and supplements the full cold-start release/unseen suites. Band power matching does not establish waveform equality. Equal means exact equality of the reported metric, not sample-identical output. No source/model fitting or production edits were performed.',
        '', 'Reproduce renders/analyses with tools/spectrum_validation.py using labels v023/v024 and the frozen dist/0.2.3 and dist/0.2.4 bundles; reproduce this summary with spectrum/summarize.py from the SDK Python environment.']
    (OUT/'README.md').write_text('\n'.join(lines)+'\n')
    after=json.loads(json.dumps(freeze))
    for p,digest in after['files'].items():
        if sha(ROOT/p)!=digest:raise ValueError('Dependency changed during analysis')
    after['analysis_outputs']={str(p.relative_to(ROOT)):sha(p) for p in OUT.rglob('*') if p.is_file() and p.name not in ('run-freeze-before.json','run-freeze-after.json')}
    after['render_checksums']={str(p.relative_to(ROOT)):sha(p) for role in ('v023','v024') for p in DATA.glob(f'checksums-{role}-*.json')}
    (OUT/'run-freeze-after.json').write_text(json.dumps(after,indent=2)+'\n')
    print(json.dumps({'aggregate':report['aggregate'],'per_rate':report['per_rate']},indent=2))


if __name__=='__main__':main()
