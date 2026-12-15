#!/usr/bin/env python3
"""Summarize the frozen Color-history discriminator without fitting."""
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]


def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p, x): p.write_text(json.dumps(x, indent=2, allow_nan=False)+'\n')
def metrics(a, b):
    e = a.astype(float)-b.astype(float)
    return {'max_abs_difference': float(np.max(abs(e))), 'rms_difference': float(np.sqrt(np.mean(e*e))),
            'audio_bits_equal': bool(np.array_equal(a.view(np.uint32), b.view(np.uint32)))}


data = json.loads((OUT/'results.json').read_text())
before = json.loads((OUT/'frozen-before.json').read_text())
for name, digest in before['files'].items(): assert sha(Path(name)) == digest, name
for name, digest in before['input_files'].items(): assert sha(OUT/name) == digest, name
render = json.loads((OUT/'render-provenance.json').read_text())
for name, digest in render['outputs'].items(): assert sha(OUT/name) == digest, name
same, phase_locations = [], []
for timeline, onset in [('short', 168000), ('long', 264000)]:
    for family in ('never_active', 'active_gap', 'continuous'):
        for phase in (0, 7, 31):
            for history in ('static', 'up', 'down'):
                for pulse in ('pulse', 'no-pulse'):
                    name = f'{family}-{pulse}.wav'
                    _, a = wavfile.read(OUT/f'reference-{timeline}'/f'{history}_same_p{phase}'/name)
                    _, b = wavfile.read(OUT/f'reference-{timeline}'/f'{history}_noop_p{phase}'/name)
                    same.append({'timeline': timeline, 'family': family, 'phase': phase,
                                 'history': history, 'probe': pulse, **metrics(a, b)})
        for phase in (7, 31):
            for history in ('static', 'up', 'down', 'C0'):
                _, a = wavfile.read(OUT/f'reference-{timeline}'/f'{history}_noop_p{phase}'/f'{family}-pulse.wav')
                _, b = wavfile.read(OUT/f'reference-{timeline}'/f'{history}_noop_p0'/f'{family}-pulse.wav')
                error = a[onset:].astype(float)-b[onset:].astype(float)
                frame, channel = np.unravel_index(np.argmax(abs(error)), error.shape)
                phase_locations.append({'timeline': timeline, 'family': family, 'phase': phase, 'history': history,
                    **metrics(a[onset:], b[onset:]), 'worst_frame': int(onset+frame),
                    'worst_offset_after_pulse': int(frame), 'worst_channel': int(channel),
                    'sample_phase_value': float(a[onset+frame, channel]), 'sample_phase0_value': float(b[onset+frame, channel])})
selected = [r for r in data['history_rows'] if r['phase'] == 0 and r['resend'] == 'noop'
            and r['history'] in ('up', 'down') and r['window'] == 'entire_endpoint']
summary = {'scope': 'Frozen reference-history differences; no candidate, fit, endpoint law or exact-coefficient claim.',
    'reference_wavs': sum(name.endswith('.wav') for name in render['outputs']),
    'reference_peak': data['reference_peak'], 'same_value_vs_noop_audio_comparisons': len(same),
    'same_value_vs_noop_all_audio_bits_equal': all(r['audio_bits_equal'] for r in same),
    'same_value_complete_recording_checks': same,
    'phase0_noop_endpoint_history_differences': selected,
    'phase_location_checks': phase_locations,
    'interpretation': [
        'Never-active silence makes static/up/down endpoints equal at both wait durations; prior-active down history survives both clean gaps.',
        'Long-gap feedthrough differences remain after pre-pulse outputs fall to1e-18. Ordinary idle reactivation does not universally reset this active-history difference.',
        'Same-value Color resends have no observed effect beyond phase-matched no-op events; duplicate-event filtering remains a limit on interpreting absence of effect.',
        'No-op phase effects are present atC0 after never-active/long-gap silence but absent on continuous noise, so they are not a uniquely Color-setter phenomenon.',
        'Control-state versus coefficient-state retention remains unresolved. No production change or fresh law validation is supported.']}
write(OUT/'summary.json', summary)
flat = []
for row in data['history_rows']:
    for kind in ('raw_pulse_vs_constant', 'differential_vs_constant'):
        flat.append({**{k: v for k, v in row.items() if k not in ('raw_pulse_vs_constant', 'differential_vs_constant')},
                     'comparison': kind, **row[kind]})
with (OUT/'history-differences.csv').open('w', newline='') as stream:
    writer = csv.DictWriter(stream, fieldnames=list(flat[0])); writer.writeheader(); writer.writerows(flat)
print('Checked', len(same), 'same/noop audio-bit comparisons; all equal:', summary['same_value_vs_noop_all_audio_bits_equal'])
print('Worst phase locations:', sorted(phase_locations, key=lambda r: r['max_abs_difference'], reverse=True)[:3])
