"""Unchanged pure V15 native API/metric/response helpers; new gates live in run.py."""
import ctypes,math
import numpy as np
from scipy.io import wavfile
import prepare as p

def api(path):
    library = ctypes.CDLL(str(path)); function = library.render_schedule
    floats = np.ctypeslib.ndpointer(dtype=np.float32, flags='C_CONTIGUOUS')
    integers = np.ctypeslib.ndpointer(dtype=np.int32, flags='C_CONTIGUOUS')
    function.argtypes = [ctypes.c_int, floats, floats, floats, ctypes.c_int,
                         integers, floats, ctypes.c_int, ctypes.c_double]
    function.restype = ctypes.c_int
    return library, function

def load(path, row):
    rate, samples = wavfile.read(path)
    assert rate == row['rate'] and samples.dtype == np.float32
    assert samples.shape == (row['frames'], 2) and np.isfinite(samples).all(), str(path)
    return np.ascontiguousarray(samples)

def render(function, row, samples, *, failure_dir, stage):
    """Same successful native call; retain exact failed buffer before raising."""
    result = np.full(samples.shape, np.nan, np.float32)
    initial = np.ascontiguousarray(row['initial'], np.float32)
    frames = np.ascontiguousarray([e['frame'] for e in row['events']], np.int32)
    values = np.ascontiguousarray([e['values'] for e in row['events']], np.float32).reshape(-1, 4)
    status = None
    def retain(error):
        assert stage in ('bookkeeping-parity', 'candidate930', 'prefix-predictions')
        folder = p.Path(failure_dir)
        assert folder.is_relative_to(p.OUT / 'renders')
        path = (folder / row['key']).with_suffix('.npy')
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('xb') as stream:
            np.save(stream, result, allow_pickle=False)
        p.dump(path.with_suffix('.failure.json'), dict(stage=stage, key=row['key'], error=repr(error),
            native_status=status, dtype=result.dtype.str, shape=list(result.shape),
            raw_buffer_sha256=p.sha256_buffer(result), buffer_file=str(path), buffer_file_sha256=p.sha(path),
            nonfinite_words=int(np.count_nonzero(~np.isfinite(result))),
            nan_words=int(np.count_nonzero(np.isnan(result))),
            positive_infinity_words=int(np.count_nonzero(np.isposinf(result))),
            negative_infinity_words=int(np.count_nonzero(np.isneginf(result))),
            original_Float32_buffer_retained_exactly_no_sanitization=True))
    try:
        status = function(len(samples), samples, result, initial, len(frames), frames,
                          values, row['block'], float(row['rate']))
    except BaseException as error:
        retain(error)
        raise
    if status != 0 or not np.isfinite(result).all():
        error = AssertionError((row['key'], status, stage))
        retain(error)
        raise error
    return result

def rawsha(samples): return p.hashlib.sha256(samples.tobytes()).hexdigest()

def metric(actual, reference):
    difference = actual.astype(np.float64) - reference.astype(np.float64)
    absolute = np.abs(difference)
    rms = float(np.sqrt(np.mean(difference * difference)))
    reference_rms = float(np.sqrt(np.mean(reference.astype(np.float64) ** 2)))
    au, ru = actual.view(np.uint32), reference.view(np.uint32)
    ar = np.where(au & 0x80000000, ~au, au ^ 0x80000000).astype(np.int64)
    rr = np.where(ru & 0x80000000, ~ru, ru ^ 0x80000000).astype(np.int64)
    peak = float(np.max(absolute))
    return dict(peak_FS=peak, rms_FS=rms, reference_rms_FS=reference_rms,
        relative_rms_db=20 * math.log10(rms / reference_rms) if rms and reference_rms else None,
        equal_words=int(np.count_nonzero(au == ru)), words=int(actual.size),
        bitwise_exact=actual.tobytes() == reference.tobytes(), peak_pass=peak <= 1e-6,
        count_above_1e_minus6=int(np.count_nonzero(absolute > 1e-6)),
        maximum_ordered_Float_distance=int(np.max(np.abs(ar - rr))),
        peak_at_frame_channel=list(map(int, np.unravel_index(np.argmax(absolute), absolute.shape))))

def windows(row):
    if row['suite'] == 'color24':
        return dict(prefix=(0, row['prefix']), prime=(row['prefix'], row['prime_end']),
            preprobe=(row['prime_end'], row['onset']), probe=(row['onset'], row['window_end']),
            extra_tail=(row['window_end'], row['frames']),
            probe_plus_extra_tail=(row['onset'], row['frames']))
    if row['suite'] == 'color_eq84':
        result = dict(prefix=(0, row['prefix']), active=(row['active_begin'], row['tail_begin']),
                      tail=(row['tail_begin'], row['frames']))
        result.update({name: (value['begin'], value['end']) for name, value in row['windows'].items()})
        return result
    onset = row['prefix']; split = min(row['frames'], onset + round(.1 * row['rate']))
    return dict(prefix=(0, onset), first100ms=(onset, split), post100ms=(split, row['frames']))

def score(actual, reference, row):
    result = dict(all=metric(actual, reference),
                  per_channel=[metric(actual[:, ch], reference[:, ch]) for ch in range(2)], windows={})
    for name, (begin, end) in windows(row).items():
        result['windows'][name] = metric(actual[begin:end], reference[begin:end]) if end > begin else dict(words=0)
    return result

def save(path, row, samples):
    path.parent.mkdir(parents=True, exist_ok=True)
    assert not path.exists()
    wavfile.write(path, row['rate'], samples)
    assert load(path, row).tobytes() == samples.tobytes()

def response(rows, outputs):
    """Fixed original-bin diagnostic, with all1536 errors retained."""
    frequencies = p.read(p.V14 / 'FREQUENCIES.json')
    bins = np.asarray(frequencies['bins'], dtype=np.int64)
    assert len(bins) == 96
    targets = set(p.target_keys(rows)); results = []; cache = {}
    def samples(row, role):
        path = outputs[row['key']] if role == 'candidate' else row['golden'] if role == 'baseline' else row['reference']
        if path not in cache: cache[path] = load(path, row)
        return cache[path]
    for row in rows:
        if row['key'] not in targets: continue
        matches = [r for r in rows if r['suite'] == 'color_eq84' and r['kind'] == 'low' and
                   r['rate'] == row['rate'] and r['history'] == row['history'] and
                   r['level'] == row['level'] and r['color'] == 0.]
        assert len(matches) == 1; zero = matches[0]
        for period, start in enumerate(row['windows']['settled']['period_starts']):
            count = row['period_frames']; stop = start + count
            transfers = {}
            for role in ['baseline', 'candidate', 'reference']:
                y = np.fft.rfft(samples(row, role)[start:stop].astype(np.float64), axis=0)[bins]
                z = np.fft.rfft(samples(zero, role)[start:stop].astype(np.float64), axis=0)[bins]
                assert np.isfinite(y).all() and np.isfinite(z).all() and np.all(np.abs(z) > 0)
                transfers[role] = y / z
            errors = {}
            for role in ['baseline', 'candidate']:
                relative = transfers[role] / transfers['reference']
                assert np.isfinite(relative).all() and np.all(np.abs(relative) > 0)
                errors[role] = (20 * np.log10(np.abs(relative)), np.degrees(np.angle(relative)))
            for index, k in enumerate(bins):
                for channel in range(2):
                    results.append(dict(key=row['key'], color=row['color'], level=row['level'],
                        period=period, channel=channel, frequency_hz=float(k / 2),
                        before_gain_error_db=float(errors['baseline'][0][index, channel]),
                        after_gain_error_db=float(errors['candidate'][0][index, channel]),
                        before_phase_error_degrees=float(errors['baseline'][1][index, channel]),
                        after_phase_error_degrees=float(errors['candidate'][1][index, channel])))
    assert len(results) == 1536
    summary = {}
    for name, field in [('magnitude', 'gain_error_db'), ('phase', 'phase_error_degrees')]:
        before = max(abs(r['before_' + field]) for r in results)
        after = max(abs(r['after_' + field]) for r in results)
        summary[name] = dict(before_max_abs=before, after_max_abs=after, strictly_improves=after < before)
    return dict(rows=results, summary=summary, bins=96, no_fit_alignment_or_frequency_interpolation=True,
                secondary_diagnostic_not_primary_record_pass=True)

def aggregates(rows):
    def summary(selected):
        old = float(np.mean([r['before']['all']['rms_FS'] for r in selected]))
        new = float(np.mean([r['after']['all']['rms_FS'] for r in selected]))
        return dict(records=len(selected), before_mean_RMS_FS=old, after_mean_RMS_FS=new, nonincrease=new <= old)
    suites = {'all930': summary(rows)}
    suites.update({suite: summary([r for r in rows if r['suite'] == suite]) for suite in p.COUNTS})
    cohorts = []
    for key in sorted({tuple(r[k] for k in p.COHORT_FIELDS) for r in rows}):
        selected = [r for r in rows if tuple(r[k] for k in p.COHORT_FIELDS) == key]
        cohorts.append(dict(key=dict(zip(p.COHORT_FIELDS, key)), **summary(selected)))
    individual = []
    for field in p.COHORT_FIELDS:
        for value in sorted({r[field] for r in rows}, key=str):
            individual.append(dict(field=field, value=value, **summary([r for r in rows if r[field] == value])))
    return suites, cohorts, individual
