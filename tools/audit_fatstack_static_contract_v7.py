#!/usr/bin/env python3
"""Independent hash and literal float32-bit audit of the frozen v7 history suite."""
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.io import wavfile


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'measurements/refinement-v7-2026-12-15/fatstack-static-contract'


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    destination = OUT / 'INDEPENDENT-AUDIT.json'
    if destination.exists():
        raise FileExistsError(destination)
    frozen = json.loads((OUT / 'FROZEN-BEFORE.json').read_text())
    provenance = json.loads((OUT / 'RENDER-PROVENANCE.json').read_text())
    results = json.loads((OUT / 'RESULTS.json').read_text())
    checked_files = {}
    for path, expected in frozen['files'].items():
        actual = digest(path)
        assert actual == expected, path
        checked_files[path] = actual
    assert provenance['frozen_before_sha256'] == digest(OUT / 'FROZEN-BEFORE.json')
    render_hashes = {p: h for run in provenance['runs'] for p, h in run['outputs'].items()}
    assert len(render_hashes) == 72
    recordings = {}
    for record in results['all_actual_recordings']:
        relative = record['file']
        path = OUT / relative
        assert digest(path) == render_hashes[relative] == record['file_sha256'], relative
        rate, audio = wavfile.read(path)
        assert rate == record['rate'] and audio.dtype == np.float32
        assert audio.shape == (record['frames'], 2) and np.isfinite(audio).all()
        assert hashlib.sha256(audio.tobytes()).hexdigest() == record['audio_sha256']
        recordings[(rate, record['set_index'], record['history'])] = audio
    assert len(recordings) == 72

    input_bit_checks = []
    for record in frozen['input_records']:
        rate, audio = wavfile.read(OUT / record['file'])
        windows = [audio[(4 + after) * rate:(4 + after) * rate + rate // 4]
                   for after in (2, 10, 20)]
        equal = all(np.array_equal(windows[0].view(np.uint32), w.view(np.uint32))
                    for w in windows[1:])
        assert equal
        input_bit_checks.append({'rate': rate, 'all_scored_windows_bitwise_identical': equal})

    rows = []
    for record in results['cross_history_windows']:
        rate, index, history = record['rate'], record['set_index'], record['history']
        first, count = record['absolute_start_frame'], record['frames']
        actual = recordings[(rate, index, history)][first:first + count]
        static = recordings[(rate, index, 'static')][first:first + count]
        same_bits = actual.view(np.uint32) == static.view(np.uint32)
        difference = actual.astype(np.float64) - static.astype(np.float64)
        raw_max = float(np.max(np.abs(difference)))
        raw_rms = float(np.sqrt(np.mean(np.square(difference))))
        assert raw_max == record['raw_max_error_fs']
        assert raw_rms == record['raw_rmse_fs']
        assert int(np.count_nonzero(actual == static)) == record['exact_stereo_samples']
        rows.append({
            'rate': rate, 'set_index': index, 'history': history,
            'seconds_after_final': record['seconds_after_final'],
            'bitwise_equal_channel_samples': int(np.count_nonzero(same_bits)),
            'channel_samples': actual.size,
            'bitwise_equal_complete_window': bool(np.all(same_bits)),
            'numeric_equal_but_bits_differ_channel_samples': int(np.count_nonzero((actual == static) & ~same_bits)),
            'raw_max_error_fs_independently_recomputed': raw_max,
            'raw_rmse_fs_independently_recomputed': raw_rms,
        })

    evolution_rows = []
    for record in results['within_history_evolution']:
        rate, index, history = record['rate'], record['set_index'], record['history']
        first_after, last_after = record['comparison_after_seconds']
        audio = recordings[(rate, index, history)]
        a = audio[(4 + first_after) * rate:(4 + first_after) * rate + rate // 4]
        b = audio[(4 + last_after) * rate:(4 + last_after) * rate + rate // 4]
        difference = b.astype(np.float64) - a.astype(np.float64)
        maximum = float(np.max(np.abs(difference)))
        assert maximum == record['raw_max_error_fs']
        evolution_rows.append({
            'rate': rate, 'set_index': index, 'history': history,
            'comparison_after_seconds': [first_after, last_after],
            'raw_max_error_fs_independently_recomputed': maximum,
            'bitwise_equal_channel_samples': int(np.count_nonzero(a.view(np.uint32) == b.view(np.uint32))),
            'channel_samples': a.size,
        })

    meaningful = [r for r in rows if r['history'] != 'static']
    summaries = []
    for rate in (None, 44100, 48000, 96000):
        for after in (None, 2, 10, 20):
            selected = [r for r in meaningful if (rate is None or r['rate'] == rate)
                        and (after is None or r['seconds_after_final'] == after)]
            summaries.append({
                'rate': rate, 'seconds_after_final': after, 'comparisons': len(selected),
                'bitwise_equal_complete_windows': sum(r['bitwise_equal_complete_window'] for r in selected),
                'bitwise_equal_channel_samples': sum(r['bitwise_equal_channel_samples'] for r in selected),
                'channel_samples': sum(r['channel_samples'] for r in selected),
                'numeric_equal_but_bits_differ_channel_samples': sum(r['numeric_equal_but_bits_differ_channel_samples'] for r in selected),
            })
    assert len(meaningful) == 162
    # Recheck every pre-render immutable file after all WAV reads.
    for path, expected in checked_files.items():
        assert digest(path) == expected, path
    value = {
        'scope': 'Independent post-render integrity, raw-difference and literal uint32 bit audit; no DSP or audio outputs changed.',
        'auditor_sha256': digest(__file__),
        'frozen_before_sha256': digest(OUT / 'FROZEN-BEFORE.json'),
        'render_provenance_sha256': digest(OUT / 'RENDER-PROVENANCE.json'),
        'results_sha256': digest(OUT / 'RESULTS.json'),
        'all_frozen_files_unchanged': True,
        'frozen_files_checked': checked_files,
        'actual_wavs_checked': len(recordings),
        'all_actual_wav_file_and_audio_hashes_match': True,
        'all_216_cross_history_raw_metrics_independently_reproduced': True,
        'all_144_within_history_max_metrics_independently_reproduced': True,
        'input_window_literal_bit_checks': input_bit_checks,
        'summaries_excluding_static_self': summaries,
        'cross_history_windows': rows,
        'within_history_evolution': evolution_rows,
        'limitations': [
            'This is a finite FATSTACK behavior regression, not reference-plugin equivalence.',
            'History independence at equal absolute times does not prove time invariance or eliminate internal temporal drift.',
        ],
    }
    destination.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')
    print(json.dumps(value['summaries_excluding_static_self'][0], indent=2))


if __name__ == '__main__':
    main()
