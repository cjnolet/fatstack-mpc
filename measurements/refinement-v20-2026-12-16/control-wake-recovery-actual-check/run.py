#!/usr/bin/env python3
"""Root-gated actual VST3/native word parity. No reference or native rendering."""
from pathlib import Path
import argparse
import hashlib
import io
import json
import math
import struct
import subprocess
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def dump(path, value):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with Path(path).open('x') as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write('\n')


def word(value):
    return struct.pack('f', value)


def same_parameters(a, b):
    assert list(a) == list(b)
    assert all(word(a[k]) == word(b[k]) for k in a)


def inventory(path):
    return {str(p.resolve()): sha(p) for p in sorted(Path(path).rglob('*')) if p.is_file()}


def verify_sources():
    freeze = read(ROOT / 'SOURCE-FROZEN.json')
    assert freeze['source_lock_sha256'] == sha(ROOT / 'SOURCE-LOCK.json')
    assert freeze['independent_source_review_passed'] is True
    for path, digest in read(ROOT / 'SOURCE-LOCK.json')['files'].items():
        assert sha(path) == digest, path
    refs = read(ROOT / 'REFERENCES.json')
    for path, digest in refs['files'].items():
        assert sha(path) == digest, path
    assert sha(refs['host']) == refs['host_sha256']
    for job in read(ROOT / 'JOBS.json')['jobs']:
        assert sha(job['plan']) == job['plan_sha256']
    snapshot = read(refs['artifact_snapshot'])
    assert snapshot['exact_H2_sha256'] == refs['exact_H2_source_sha256']
    for item in snapshot['files']:
        assert sha(item['destination']) == item['sha256']
    return refs


def candidate(refs):
    binding = read(ROOT / 'CANDIDATE-BINDING.json')
    assert binding['exact_H2_source_sha256'] == refs['exact_H2_source_sha256']
    assert binding['plugin_version'] == '0.2.9' and binding['build_succeeded'] is True
    assert binding['source_snapshot_sha256'] == sha(refs['artifact_snapshot'])
    receipt = binding['build_receipt']
    assert sha(receipt['path']) == receipt['sha256']
    assert read(receipt['path'])['returncode'] == 0
    assert inventory(binding['bundle']) == binding['bundle_files']
    assert str(Path(binding['bundle']).resolve() / 'Contents/MacOS/Fatstack') in binding['bundle_files']
    return binding


def authorize(stage):
    refs = verify_sources()
    go = read(ROOT / ('ROOT-GO-' + stage + '.json'))
    assert go['stage'] == stage and go['authorized'] is True
    assert go['source_freeze_sha256'] == sha(ROOT / 'SOURCE-FROZEN.json')
    assert go['candidate_binding_sha256'] == sha(ROOT / 'CANDIDATE-BINDING.json')
    assert go['actual_candidate_only_no_reference_or_native_render'] is True
    runtime = refs['python_runtime']
    assert sha(runtime['path']) == runtime['sha256']
    identity = read(runtime['path'])
    for path, digest in identity['files'].items():
        assert sha(path) == digest, path
    import importlib.metadata
    import platform
    observed = dict(executable=str(Path(sys.executable).resolve()), version=sys.version,
                    machine=platform.machine(), pointer_bits=struct.calcsize('P') * 8,
                    numpy_version=importlib.metadata.version('numpy'),
                    scipy_version=importlib.metadata.version('scipy'))
    assert observed == identity['identity'] and not sys.flags.optimize
    return refs, candidate(refs)


def load(path, row, expected_hash=None):
    import numpy as np
    from scipy.io import wavfile
    data = Path(path).read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if expected_hash is not None:
        assert digest == expected_hash, path
    rate, values = wavfile.read(io.BytesIO(data))
    assert rate == row['rate'] and values.dtype == np.float32
    assert values.shape == (row['frames'], 2) and np.isfinite(values).all()
    return values, digest


def descriptions(observed, expected, refs):
    assert [str(p['id']) for p in observed] == refs['actual_public_parameter_ids']
    assert [p['name'] for p in observed] == refs['actual_names']
    assert len(observed) == len(expected) == 6
    for a, b in zip(observed, expected):
        assert set(a) == set(b)
        for k in a:
            if k in ['normalized', 'default_normalized']:
                assert word(a[k]) == word(b[k]), (a['name'], k)
            else:
                assert a[k] == b[k], (a['name'], k)


def check_manifest(job, folder, binding, refs):
    import numpy as np
    results = []
    for case in job['cases']:
        case_dir = folder / case['name']
        mp = case_dir / 'manifest.json'
        m = read(mp)
        assert set(m) == {'plugin', 'plugin_name', 'plugin_version', 'host', 'sample_rate',
                          'buffer_size', 'warmup_cycles', 'normalized_parameters',
                          'automation_events', 'actual_parameters', 'latency_compensation', 'files'}
        assert Path(m['plugin']).resolve() == Path(binding['bundle']).resolve()
        assert m['plugin_name'] == 'Fatstack' and m['plugin_version'] == '0.2.9'
        assert m['host'] == 'JUCE 8.0.12' and m['sample_rate'] == job['rate']
        assert m['buffer_size'] == job['block'] and m['warmup_cycles'] == 0
        assert m['latency_compensation'] is False
        same_parameters(m['normalized_parameters'], case['parameters'])
        assert len(m['automation_events']) == len(case['events'])
        for actual, expected in zip(m['automation_events'], case['events']):
            assert actual['frame'] == expected['frame']
            same_parameters(actual['parameters'], expected['parameters'])
        rows = [r for r in job['rows'] if r['case'] == case['name']]
        assert len(m['files']) == len(rows)
        assert [x['file'] for x in m['files']] == sorted(r['file'] for r in rows)
        assert {p.name for p in case_dir.iterdir()} == {'manifest.json', *job['input_filenames']}
        descriptions(m['actual_parameters'], rows[0]['expected_actual_parameters'], refs)
        for row in rows:
            item = next(x for x in m['files'] if x['file'] == row['file'])
            assert set(item) == {'file', 'input', 'frames', 'latency_samples', 'peak', 'rms'}
            assert Path(item['input']).resolve() == Path(row['input']).resolve()
            assert item['frames'] == row['frames'] and item['latency_samples'] == 0
            values, digest = load(case_dir / row['file'], row)
            expected, _ = load(row['native'], row, row['native_sha256'])
            mismatch = values.view(np.uint32) != expected.view(np.uint32)
            different = int(np.count_nonzero(mismatch))
            first = np.argwhere(mismatch)[0].tolist() if different else None
            assert math.isfinite(item['peak']) and math.isfinite(item['rms']) and item['rms'] >= 0
            assert word(item['peak']) == word(float(np.max(np.abs(values))))
            # Host energy is a sequential Double sum; bound its rounding versus
            # NumPy's Double reduction. This is metadata consistency only.
            power = float(np.mean(np.square(values.astype(np.float64))))
            eps = 2.0 ** -52
            gamma = (2 * values.size + 64) * eps / (1 - (2 * values.size + 64) * eps)
            rms = item['rms']
            if rms == 0:
                assert power == 0
                json_bound = 0.0
            else:
                # JUCE JSON defaults to 15 decimal places. serialiseDouble()
                # uses scientific notation outside (1e-5, 1e6), fixed within.
                scientific_bound = 0.5 * 10.0 ** (math.floor(math.log10(rms)) - 15)
                json_bound = 0.5e-15 if 1e-5 < rms < 1e6 else scientific_bound
                if abs(rms - 1e-5) <= 0.5e-15 or abs(rms - 1e6) <= scientific_bound:
                    json_bound = max(json_bound, 0.5e-15, scientific_bound)
                json_bound += 4 * math.ulp(rms)
            assert abs(rms ** 2 - power) <= power * gamma + 2 * rms * json_bound + json_bound ** 2
            results.append(dict(key=row['key'], actual=str(case_dir / row['file']),
                                actual_sha256=digest, native=row['native'],
                                native_sha256=row['native_sha256'], frames=row['frames'],
                                raw_stereo_words=int(values.size), differing_words=different,
                                first_difference_frame_channel=first, full_words_equal=different == 0,
                                manifest=str(mp), manifest_sha256=sha(mp), reported_latency_samples=0,
                                exact_initial_readback=True,
                                events_checked_as_requested_metadata_not_private_per_event_readback=True))
    assert {p.name for p in folder.iterdir()} == {c['name'] for c in job['cases']}
    return results


def run(stage):
    refs, binding = authorize(stage)
    jobs = [j for j in read(ROOT / 'JOBS.json')['jobs'] if j['kind'] == stage]
    assert len(jobs) == (28 if stage == 'known930' else 16)
    output = ROOT / 'renders' / stage
    assert not output.exists() and not (ROOT / ('RECEIPT-' + stage + '.json')).exists()
    attempts, rows = [], []
    try:
        for number, job in enumerate(jobs):
            assert {p.name for p in Path(job['input_dir']).glob('*.wav')} == set(job['input_filenames'])
            input_pins = {r['input']: r['input_sha256'] for r in job['rows']}
            assert all(sha(p) == h for p, h in input_pins.items())
            candidate(refs)
            folder = output / job['id']
            log = ROOT / 'attempts' / (job['id'] + '.log')
            log.parent.mkdir(parents=True, exist_ok=True)
            command = ['/usr/bin/arch', '-arm64', refs['host'], '--plugin', binding['bundle'],
                       '--input', job['input_dir'], '--output', str(folder), '--plan', job['plan'],
                       '--sample-rate', str(job['rate']), '--block-size', str(job['block'])]
            with log.open('x') as stream:
                process = subprocess.Popen(command, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT)
                timed_out = False
                try:
                    code = process.wait(timeout=1200)
                except subprocess.TimeoutExpired:
                    timed_out = True
                    process.kill()
                    code = process.wait()
            attempt = dict(job=job['id'], pid=process.pid, command=command, returncode=code,
                           timed_out=timed_out, log=str(log), log_sha256=sha(log),
                           one_fresh_host_process=True, input_hashes=input_pins)
            dump(log.with_suffix('.json'), attempt)
            attempts.append(attempt)
            assert code == 0 and not timed_out
            assert all(sha(p) == h for p, h in input_pins.items())
            rows.extend(check_manifest(job, folder, binding, refs))
            candidate(refs)
            print(stage, number + 1, '/', len(jobs), 'records', len(rows), flush=True)
        expected_count = 930 if stage == 'known930' else 32
        assert len(rows) == expected_count and len({r['key'] for r in rows}) == expected_count
        assert len({a['pid'] for a in attempts}) == len(jobs)
        repeats = []
        if stage == 'prefix32':
            for prefix in [0, 256, 8192, 32768, 44032, 44288, 65536, 353024]:
                for arm in ['original', 'fatness_color_held']:
                    ja = next(j for j in jobs if j['prefix'] == prefix and j['repeat'] == 'A')
                    row = next(r for r in ja['rows'] if r['case'] == arm)
                    aa, _ = load(output / ('p' + str(prefix) + '-A') / arm / 'probe.wav', row)
                    bb, _ = load(output / ('p' + str(prefix) + '-B') / arm / 'probe.wav', row)
                    repeats.append(dict(prefix=prefix, arm=arm,
                                        full_words_equal=aa.tobytes() == bb.tobytes()))
        verify_sources()
        candidate(refs)
        passed = all(r['full_words_equal'] for r in rows) and all(x['full_words_equal'] for x in repeats)
        dump(ROOT / ('RECEIPT-' + stage + '.json'), dict(stage=stage, all_pass=passed,
             source_freeze_sha256=sha(ROOT / 'SOURCE-FROZEN.json'),
             Root_GO_sha256=sha(ROOT / ('ROOT-GO-' + stage + '.json')),
             candidate_binding_sha256=sha(ROOT / 'CANDIDATE-BINDING.json'), records=len(rows),
             raw_stereo_words=sum(r['raw_stereo_words'] for r in rows),
             attempts=attempts, rows=rows, repeat_pairs=repeats,
             all_manifest_metadata_controls_pass=True, all_reported_latencies_zero=True,
             all_input_hashes_verified_before_and_after=True,
             full_record_no_alignment_gain_trimming_or_tolerance=True,
             no_native_render_or_reference_acquisition=True))
        assert passed, 'Actual/native word mismatch retained; no retune or retry authorized.'
    except BaseException as error:
        path = ROOT / ('FAILURE-' + stage + '.json')
        if not path.exists():
            dump(path, dict(stage=stage, error=repr(error), attempts=attempts, completed_rows=rows,
                 partial_outputs_retained=True, no_automatic_retry=True,
                 partial_files=[dict(path=str(p), bytes=p.stat().st_size)
                                for p in sorted(output.rglob('*')) if p.is_file()]))
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=['known930', 'prefix32'])
    run(parser.parse_args().stage)
