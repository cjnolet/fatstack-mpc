"""Unchanged V15 metadata resolvers."""
from pathlib import Path
from prepare import sha,read

def target_keys(rows):
    result = [r['key'] for r in rows if r['suite'] == 'color_eq84' and
              r['kind'] == 'low' and r['rate'] == 96000 and
              r['history'] == 'immediate' and r['color'] in (.125, .25)]
    assert len(result) == 4
    return result

def latency_metadata(row, files):
    result = {}
    for role, path in row['manifests'].items():
        assert sha(path) == files[path], path
        manifest = read(path)
        assert manifest['latency_compensation'] is False
        assert manifest['sample_rate'] == row['rate'] and manifest['buffer_size'] == row['block']
        selected = [item for item in manifest['files'] if item['file'] == Path(row['input']).name]
        assert len(selected) == 1
        item = selected[0]
        assert item['latency_samples'] == 0 and item['frames'] == row['frames']
        assert Path(item['input']).resolve() == Path(row['input']).resolve()
        result[role] = dict(manifest=path, manifest_sha256=files[path],
            latency_compensation=False, reported_latency_samples=0,
            file=item['file'], frames=item['frames'], rate=row['rate'], block=row['block'],
            measured_causal_onset_not_established_by_metadata=True)
    assert set(result) == {'fatstack', 'reference'}
    return result
