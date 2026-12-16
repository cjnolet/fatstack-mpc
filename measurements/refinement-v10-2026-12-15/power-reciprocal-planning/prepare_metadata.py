#!/usr/bin/env python3
"""Inventory existing Gain-center Color/history operands; never builds/renders."""
from collections import Counter
import difflib
import hashlib
import json
from pathlib import Path
import re
import struct
import subprocess

OUT = Path(__file__).resolve().parent
BASE = OUT.parents[2]
V8 = BASE / 'measurements/refinement-v8-2026-12-15'
ACTIVE = Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
NAMES = ['Output', 'Fatness', 'Color', 'Gain']
REF_NAMES = {'0': 'Fatness', '1': 'Color', '2': 'Gain'}
CACHE = {}


def sha(path):
    path = str(Path(path))
    if path not in CACHE:
        h = hashlib.sha256()
        with open(path, 'rb') as stream:
            for data in iter(lambda: stream.read(1 << 20), b''):
                h.update(data)
        CACHE[path] = h.hexdigest()
    return CACHE[path]


def read(path):
    return json.loads(Path(path).read_text())


def dump(name, data):
    with (OUT / name).open('x') as stream:
        stream.write(json.dumps(data, indent=2, allow_nan=False) + '\n')


def word(value):
    return '0x%08x' % struct.unpack('<I', struct.pack('<f', value))[0]


def wav_info(path):
    with Path(path).open('rb') as stream:
        header = stream.read(12)
        assert header[:4] == b'RIFF' and header[8:] == b'WAVE', str(path)
        fmt = None
        length = None
        while True:
            chunk = stream.read(8)
            if not chunk:
                break
            kind, count = struct.unpack('<4sI', chunk)
            if kind == b'fmt ':
                body = stream.read(count)
                tag, channels, rate, _, align, bits = struct.unpack('<HHIIHH', body[:16])
                if tag == 65534:
                    tag = struct.unpack('<H', body[24:26])[0]
                assert tag == 3 and channels == 2 and align == 8 and bits == 32, str(path)
                fmt = rate, align
            elif kind == b'data':
                length = count
                stream.seek(count, 1)
            else:
                stream.seek(count, 1)
            if count & 1:
                stream.seek(1, 1)
            if fmt is not None and length is not None:
                break
        assert fmt and length is not None and length % fmt[1] == 0, str(path)
        return {'rate': fmt[0], 'frames': length // fmt[1], 'channels': 2, 'dtype': 'float32'}


def center(case):
    assert case['parameters'].get('Gain') is not None
    return word(case['parameters']['Gain']) == '0x3f000000' and all(
        'Gain' not in event['parameters'] or word(event['parameters']['Gain']) == '0x3f000000'
        for event in case.get('events', []))


def owned(reference_case):
    result = {'name': reference_case['name'],
              'parameters': {'Output': .8} | {REF_NAMES[k]: v for k, v in reference_case['parameters'].items()},
              'events': [{'frame': event['frame'], 'parameters': {REF_NAMES[k]: v for k, v in event['parameters'].items()}}
                         for event in reference_case.get('events', [])]}
    assert set(result['parameters']) == set(NAMES)
    return result


def prior_audit():
    roots = ['tools', 'plugins', 'desktop'] + [
        f'measurements/refinement-v{v}-2026-12-15' for v in range(4, 10)]
    command = ['rg', '--files', '--hidden', '--no-ignore'] + roots
    paths = subprocess.check_output(command, cwd=BASE, text=True).splitlines()
    rejected_parts = {'project', 'native-build', 'cache', 'sdk', 'framework', 'build', 'build-mac',
                      '__pycache__', 'node_modules', '.sdk-tools', 'generated-renders'}
    sources = [BASE / p for p in paths if Path(p).suffix in {'.py', '.cpp', '.h', '.hpp'}
               and not any(part in rejected_parts for part in Path(p).parts)]
    patterns = {
        'positive_point9_pow': r'(?:pow|fastpow)\s*\([^;\n]{0,200},\s*\+?(?:0?\.9f?)\s*\)',
        'threshold_over_envelope': r'\b(?:threshold|thresh|T)\s*/\s*(?:envelope|env|E)\b',
        'reciprocal_ratio': r'\b1(?:\.0?|\.0?f|f)?\s*/\s*(?:ratio|envelope|env)\b',
    }
    hits = []
    negative = []
    for path in sources:
        text = path.read_text(errors='replace')
        for name, pattern in patterns.items():
            for match in re.finditer(pattern, text):
                hits.append({'path': str(path), 'line': text.count('\n', 0, match.start()) + 1,
                             'pattern': name, 'text': match.group(0)})
        if re.search(r'(?:pow|fastpow)\s*\([^;\n]{0,200},\s*-(?:0?\.9f?)\s*\)', text):
            negative.append(str(path))
    return {'scope': 'Bounded owned-source audit: tools/plugins/desktop and v4-v9 research; duplicate build/cache/project trees excluded.',
            'source_files': len(sources), 'files': {str(p): sha(p) for p in sources},
            'reciprocal_pattern_hits': hits, 'negative_point9_pow_sources': negative,
            'exact_reciprocal_compressor_candidate_found': False,
            'limitation': 'Literal/semantic source audit is bounded, not proof against every equivalent expression. Color reciprocal-normalization options are distinct.'}


def main():
    audit = prior_audit()
    dump('PRIOR-AUDIT.json', audit)
    operands_path = V8 / 'coefficient-history-feasibility/REFERENCE-OPERANDS.json'
    operands = read(operands_path)
    rows, excluded = [], []

    def append(row, previous=None):
        assert center(row['case'])
        assert set(row['case']['parameters']) == set(NAMES)
        info = wav_info(row['reference'])
        assert info == wav_info(row['input'])
        assert info['rate'] == int(row['rate'])
        row.update(info)
        for key in ['input', 'reference', 'reference_plan', 'reference_manifest']:
            if row.get(key):
                value = sha(row[key])
                if key + '_sha256' in row:
                    assert row[key + '_sha256'] == value, row[key]
                row[key + '_sha256'] = value
        row['warmup_cycles'] = 0
        row['latency_compensation'] = False
        row['normalized_parameter_order'] = NAMES
        row['initial_normalized_f32_words'] = [word(row['case']['parameters'][name]) for name in NAMES]
        current = row['case']['parameters'].copy()
        row['event_full_normalized_f32_words'] = []
        for event in row['case'].get('events', []):
            current.update(event['parameters'])
            row['event_full_normalized_f32_words'].append({'frame': event['frame'], 'words': [word(current[name]) for name in NAMES]})
        row['Gain_center_eligible'] = True
        row['current_H2_golden_verified'] = False
        row['current_H2_golden'] = None
        row['baseline_requirement'] = 'Render current H2/H0 under this exact normalized plan; byte-check any conditional raw208 golden before treating it as current golden.'
        if previous:
            for item in previous:
                assert wav_info(item['path']) == info
                item['sha256'] = sha(item['path'])
                item['eligible_as_current_H2_golden_without_new_byte_check'] = False
            row['conditional_prior_outputs'] = previous
        rows.append(row)

    for index, source in enumerate(operands['history_rows']):
        refcase = {'name': source['case'], 'parameters': source['reference_parameters'], 'events': source['reference_events']}
        case = owned(refcase)
        if not center(case):
            excluded.append({'id': f"history/{source['group']}/{index:04d}", 'cohort': source['group'], 'case': refcase,
                             'reason': 'Public reference Gain is not float32 .5 for the complete timeline; includes quarter/eighth isolation.'})
            continue
        append({'id': f"history/{source['group']}/{index:04d}", 'cohort': source['group'],
                'rate': int(source['rate']), 'block': source['block'], 'case': case, 'reference_case': refcase,
                'input': source['input'], 'input_sha256': source['input_sha256'],
                'reference': source['reference'], 'reference_sha256': source['reference_sha256'],
                'reference_plan': source['plan'], 'reference_plan_sha256': source['plan_sha256'],
                'reference_manifest': source['manifest'], 'reference_manifest_sha256': source['manifest_sha256'],
                'old207_golden_eligible': False})

    for source in operands['broad_rows']:
        if source['group'] == 'legacy616':
            continue
        case = source['existing_owned_parameter_plan']
        if not center(case):
            excluded.append({'id': source['id'], 'cohort': source['group'], 'case': case,
                             'reason': 'Gain is not float32 .5 throughout; old public mapping is ineligible for current zero-Gain pool.'})
            continue
        append({'id': 'broad/' + source['id'], 'cohort': source['group'], 'rate': source['rate'], 'block': source['block'],
                'case': case, 'input': source['input'], 'input_sha256': source['input_sha256'],
                'reference': source['reference'], 'reference_sha256': source['reference_sha256'],
                'reference_manifest': str(Path(source['reference']).parent / 'manifest.json'),
                'reference_plan': None, 'legacy_owned_plan': source['existing_plan'],
                'legacy_owned_plan_sha256': source['existing_plan_sha256'], 'old207_golden_eligible': False})

    high = V8 / 'high-color-silent-first'
    for job in read(high / 'JOBS.json')['jobs']:
        own_plan = Path(job['fatstack_plan'])
        ref_plan = Path(job['reference_plan'])
        for case in read(own_plan)['cases']:
            assert center(case)
            refcase = next(c for c in read(ref_plan)['cases'] if c['name'] == case['name'])
            for probe in ['full.wav', 'half.wav']:
                key = f"{job['name']}/{case['name']}/{probe}"
                previous = [{'path': str(high / 'renders/native208' / key), 'source_kind': 'raw208-unity',
                             'role': 'native raw208; actual parity only for silent suite',
                             'source_path': str(V8 / 'unseen-unity-v028/native208-build/model.cpp')}]
                if job['suite'] == 'silent':
                    previous.append({'path': str(high / 'renders/fatstack' / key), 'source_kind': 'raw208-unity',
                                     'role': 'actual ARM raw208, byte-equal its frozen native output',
                                     'source_path': str(V8 / 'unseen-unity-v028/native208-build/model.cpp')})
                append({'id': 'high-color/' + key, 'cohort': 'v8_high_color_' + job['suite'], 'rate': job['rate'],
                        'block': job['block'], 'case': case, 'reference_case': refcase,
                        'input': str(Path(job['input']) / probe), 'reference': str(high / 'renders/reference' / key),
                        'reference_plan': str(ref_plan), 'owned_original_plan': str(own_plan),
                        'reference_manifest': str(high / 'renders/reference' / job['name'] / case['name'] / 'manifest.json')}, previous)

    for study in ['unseen-scalar-v028', 'unseen-unity-v028']:
        folder = V8 / study
        results = read(folder / 'RESULTS.json')
        for source in results['records']:
            if source['suite'] != 'main':
                excluded.append({'id': study + '/' + source['key'], 'cohort': study,
                                 'reason': 'Odd combined-event timeline has noncenter Gain; reused waveform, not an independent zeroGain condition.'})
                continue
            own_plan = (folder / 'planrev1' if study == 'unseen-unity-v028' else folder) / f"plan-main-fatstack-{source['rate']}.json"
            ref_plan = own_plan.with_name(own_plan.name.replace('fatstack', 'reference'))
            case = next(c for c in read(own_plan)['cases'] if c['name'] == source['case'])
            if not center(case):
                excluded.append({'id': study + '/' + source['key'], 'cohort': study, 'case': case,
                                 'reason': 'Published actual unseen plan has noncenter Gain; no Gain remapping or new reference is authorized.'})
                continue
            refcase = next(c for c in read(ref_plan)['cases'] if c['name'] == source['case'])
            previous = [{'path': str(folder / 'renders' / role / source['key']),
                         'source_kind': 'raw208-unity' if study == 'unseen-unity-v028' else 'raw208-pre-unity',
                         'role': role + '; existing architecture parity verified by original study',
                         'source_path': str(folder / 'native208-build/model.cpp')}
                        for role in ['native208', 'new-arm64', 'new-x86_64']]
            append({'id': study + '/' + source['key'], 'cohort': 'v8_' + study, 'rate': source['rate'],
                    'block': source['block'], 'case': case, 'reference_case': refcase,
                    'input': str(folder / f"input-{source['rate']}" / source['probe']),
                    'reference': str(folder / 'renders/reference' / source['key']), 'reference_plan': str(ref_plan),
                    'owned_original_plan': str(own_plan),
                    'reference_manifest': str(folder / 'renders/reference' / source['name'] / source['case'] / 'manifest.json')}, previous)

    assert len(rows) == len({row['id'] for row in rows}) == 522
    assert len({row['reference'] for row in rows}) == len(rows)
    counts = dict(Counter(row['cohort'] for row in rows))
    dump('ROWS.json', {'status': 'METADATA_ONLY_EXISTING_AUDIO_NO_OUTPUT_GENERATION',
        'objective': 'Predict complete matching reference histories; own-static equality is diagnostic only.',
        'parameter_semantics': 'Current H2 desktop normalized order Output/Fatness/Color/Gain; bridge mirrors JUCE plain FMA then FloatGainMapping inverse. All Gain requests are exactly float32 .5.',
        'source_bridge': str(BASE / 'measurements/refinement-v9-2026-12-15/gain-parameter-candidate/native209-build/bridge.cpp'),
        'counts': counts, 'total': len(rows), 'records': rows})
    dump('EXCLUDED.json', {'legacy616': 'Outside requested v6/v7/v8 scope; not silently included.',
                          'excluded_rows': len(excluded), 'records': excluded})
    active_source = ACTIVE / 'plugins/Fatstack/src/Fatstack.cpp'
    unity_source = V8 / 'unseen-unity-v028/native208-build/model.cpp'
    normalized_active = active_source.read_text().replace('info.version = 209;', 'info.version = 208;').replace(
        '"Gain", -36.f, 36.f,', '"Gain", -24.f, 24.f,')
    assert normalized_active == unity_source.read_text()
    sources = [active_source, ACTIVE / 'plugins/Fatstack/src/FastApproxMath.h', ACTIVE / 'plugins/Fatstack/src/FloatGainMapping.h',
               BASE / 'measurements/refinement-v9-2026-12-15/gain-parameter-candidate/native209-build/bridge.cpp',
               unity_source, V8 / 'unseen-unity-v028/native208-build/bridge.cpp',
               V8 / 'unseen-scalar-v028/native208-build/model.cpp', operands_path, Path(__file__), OUT / 'README.md']
    source_proof = {'status': 'READ_ONLY_SOURCE_FREEZE_NO_CANDIDATE_CREATED', 'files': {str(p): sha(p) for p in sources},
        'raw209_vs_unity208': 'Exact textual equality after reverting only version209→208 and Gain declared range±36→±24.',
        'Gain_center_argument': 'Both ranges decode normalized .5 to plain+0 exactly. Current H2 gainNormalised(+0) returns .5; the old SDK linear inverse also returns .5. No noncenter Gain is eligible.',
        'golden_limit': 'This is source/parameter containment, not a new current-H2 audio byte comparison. Conditional old outputs remain unverified as current goldens until current H0 render matches.',
        'pre_unity_limit': 'Older scalar208 differs in unity-aware Color handling; its outputs are diagnostic provenance only, not current-H0 goldens.',
        'source_diff': ''.join(difflib.unified_diff(unity_source.read_text().splitlines(True), active_source.read_text().splitlines(True), fromfile='unity208', tofile='raw209'))}
    dump('SOURCE-FREEZE.json', source_proof)
    dump('SUMMARY.json', {'rows': len(rows), 'by_cohort': counts,
        'by_rate': dict(Counter(str(row['rate']) for row in rows)),
        'by_block': dict(Counter(str(row['block']) for row in rows)),
        'excluded_rows': len(excluded), 'distinct_reference_paths': len({row['reference'] for row in rows}),
        'distinct_reference_file_hashes': len({row['reference_sha256'] for row in rows}),
        'total_stereo_frames': sum(row['frames'] for row in rows),
        'conditional_prior_output_rows': sum(bool(row.get('conditional_prior_outputs')) for row in rows),
        'current_H2_goldens_preverified': 0, 'no_audio_build_or_reference_outputs_generated': True})
    frozen_files = {str(p): sha(p) for p in [OUT / name for name in [
        'prepare_metadata.py', 'README.md', 'PRIOR-AUDIT.json', 'ROWS.json', 'EXCLUDED.json', 'SOURCE-FREEZE.json', 'SUMMARY.json']]}
    dump('FROZEN-METADATA.json', {'status': 'FROZEN_EXISTING_OPERANDS_BEFORE_ANY_FUTURE_CANDIDATE',
         'files': frozen_files, 'rows': len(rows), 'new_audio_outputs': 0, 'new_build_outputs': 0})
    print(json.dumps(read(OUT / 'SUMMARY.json'), indent=2))
    print('freeze_sha256', sha(OUT / 'FROZEN-METADATA.json'))


if __name__ == '__main__':
    main()
