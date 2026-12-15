#!/usr/bin/env python3
"""Prepare one exact identity-subspace candidate; stop before outputs."""
from pathlib import Path
import difflib
import hashlib
import json
import subprocess
import sys

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
SCALAR = OUT.parent / 'scalar-audio-graph'
KNOWN = OUT.parent / 'unseen-scalar-v028'
SOURCE = KNOWN / 'native208-build/model.cpp'
SOURCE_SHA = '6bd2c88957a42fce6d155fd3069ef574a9cfae05f980886b9f2de4dbe5c138cd'
sys.path.insert(0, str(ROOT / 'tools'))
import validate_idle_gate_regression_v5 as api


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def main():
    assert not (OUT / 'FROZEN-BEFORE.json').exists()
    assert sha(SOURCE) == SOURCE_SHA
    original = SOURCE.read_text()
    anchor = '''        return y;
    }
};
Coefficients highpass'''
    replacement = '''        return y;
    }
    // Preserve the exact identity subspace without generating a numerical tail.
    // Unequal audio state may contain a real tail and uses the original kernel.
    double processUnityAware(double x) {
        if(c.b0==1. && c.b1==c.a1 && c.b2==c.a2 && x1==y1 && x2==y2) {
            x2=y2=x1;x1=y1=x;
            return x;
        }
        return process(x);
    }
};
Coefficients highpass'''
    assert original.count(anchor) == 1
    candidate = original.replace(anchor, replacement)
    before = '''                    b[ch][n]=!awake?a[ch][n]:(stage<2 && identifiedHpPair)
                        ?filters[ch][stage].processMeasured(static_cast<float>(a[ch][n]))
                        :filters[ch][stage].process(a[ch][n]);'''
    after = '''                    b[ch][n]=!awake?a[ch][n]:(stage<2 && identifiedHpPair)
                        ?filters[ch][stage].processMeasured(static_cast<float>(a[ch][n]))
                        :(stage==2 && identifiedHpPair)
                            ?filters[ch][stage].processUnityAware(a[ch][n])
                            :filters[ch][stage].process(a[ch][n]);'''
    assert candidate.count(before) == 1
    candidate = candidate.replace(before, after)
    assert candidate.replace(after, before).replace(replacement, anchor) == original
    (OUT / 'H0.cpp').write_text(original)
    (OUT / 'H1.cpp').write_text(candidate)
    (OUT / 'H1.patch').write_text(''.join(difflib.unified_diff(original.splitlines(True), candidate.splitlines(True),
        fromfile='frozen raw208 scalar H4', tofile='private exact unity-subspace H1')))

    records = json.loads((SCALAR / 'DATASETS.json').read_text())['records']
    old_rows = {r['id']: r for r in json.loads((SCALAR / 'NATIVE-RESULTS.json').read_text())['rows']}
    color_root = ROOT / 'measurements/refinement-v7-2026-12-15/settled-controls'
    reference_plan = json.loads((color_root / 'plan-reference.json').read_text())
    reference_cases = {c['name']: c for c in reference_plan['cases']}
    for record in records:
        cache = SCALAR / 'native-audio' / (record['id'] + '.f32')
        assert sha(cache) == old_rows[record['id']]['H1_sha256']
        record['H4_baseline'] = str(cache)
        record['H4_baseline_sha256'] = old_rows[record['id']]['H1_sha256']
        if record['cohort'] == 'color32':
            case = record['case']
            target = reference_cases[case['name']]
            assert case['parameters'] == {'Output': .8, 'Fatness': 0., 'Color': target['parameters']['1'], 'Gain': .5}
            assert target['parameters']['0'] == 0. and target['parameters']['2'] == .5
            expected_events = [{'frame': e['frame'], 'parameters': {'1': e['parameters']['Color']}} for e in case['events']]
            assert target['events'] == expected_events
            record['reference'] = str(color_root / 'reference' / case['name'] / record['probe'])
            assert Path(record['reference']).is_file()
    assert len(records) == 1056 and sum(r['cohort'] == 'color32' and r['reference'] is not None for r in records) == 32
    dump(OUT / 'DATASETS-1056.json', {'records': records,
        'baseline': 'Existing scalar H1 cached native arrays, not original207 ARM audio. The closed scalar study already established canonical207 ARM parity.',
        'reference_history_update': 'Attach the existing32 matched Color reference histories at unchanged plans, timing and level; static72 own-history comparisons remain diagnostics.'})
    known = []
    for row in json.loads((KNOWN / 'RESULTS.json').read_text())['records']:
        plan = KNOWN / ('plan-' + row['suite'] + '-fatstack-' + str(row['rate']) + '.json')
        case = next(c for c in json.loads(plan.read_text())['cases'] if c['name'] == row['case'])
        input_path = KNOWN / (('input-' if row['suite'] == 'main' else 'input-bus-') + str(row['rate'])) / row['probe']
        known.append({k: row[k] for k in ['suite', 'rate', 'block', 'name', 'key', 'kind', 'static_C0', 'probe']} |
            {'id': 'known102/' + row['key'], 'case': case, 'plan': str(plan), 'input': str(input_path),
             'H4_actual': str(KNOWN / 'renders/new-arm64' / row['key']),
             'H4_native': str(KNOWN / 'renders/native208' / row['key']),
             'reference': str(KNOWN / 'renders/reference' / row['key'])})
    assert len(known) == 102
    dump(OUT / 'DATASETS-KNOWN102.json', {'records': known,
        'scope': 'All102 previously new v028 recordings are now SELECTION because they motivated this mechanism. They are not independent validation.'})

    declaration = {
        'scope': 'ONE private measured-rate Color identity-subspace hypothesis on exact raw208 scalar H4. Stop after prepare/build/freeze for parent source/plan review before any output.',
        'mathematical_basis': 'For b0=1,b1=a1,b2=a2 and x1=y1,x2=y2, the real recurrence is y=x. Update both audio histories to the same current/previous input. No genuine tail represented by unequal state is discarded.',
        'literal_guard': 'c.b0==1. && c.b1==c.a1 && c.b2==c.a2 && x1==y1 && x2==y2; no epsilon or Color request test. Numeric == treats signed zeros as equal; returned x retains its input sign. NaN equality is false. Existing finite-input/filter behavior is otherwise unchanged.',
        'source': 'Dedicated processUnityAware() calls original process(x) unchanged when guard is false. Only stage2 with identifiedHpPair!=0 dispatches to it; HP and every sleeping/fallback expression are retained.',
        'unchanged': ['Color coefficient calculation, absolute interpolation, targets, bandwidth, controls, clocks and state on the false-predicate path.',
            'Threshold, detector, envelope, reduction, scalar H4 graph, output trim, parameter mapping and idle gates.'],
        'prohibited': 'No first-wake flag modification, state reset, RAMP revival, target/BW fit, parameter/history lookup, sample/word correction, floor bias, new reference or product/Git/device mutation.',
        'baseline_gates': ['H0 reproduces all1056 cached scalar H1 arrays exactly.', 'H0 reproduces all102 saved actual ARM and native208 audio payloads exactly using their exact public bridge mapping.'],
        'candidate_gates': [
            'All H1 samples finite. All three known quiet F0/C0/G0 reference recordings bitwise exact.',
            'No previously full-raw1e-6-passing reference recording may fail, checked individually across all reference-bearing1056+known102 records.',
            'Every individual reference-case full raw maximum increase <=1e-6FS.',
            'At each reference cohort/rate, mean complete raw RMS <= H4 mean +1e-12FS. Equality allowed; report every strict regression, however small. Known102 main/odd and silence remain separate.',
            'Report original nine corpus/rate strict mean improvements versus canonical207 separately as continuity results; do not silently replace the mechanism-specific H4 gate.',
            'Tail/state-inequality path exactly matches original process; fallback144 cases byte-identical; normal and sanitized safety passes.'
        ],
        'history': 'Compare each measured Color history to its corresponding reference. The234 own-static windows remain descriptive diagnostics, not a gate. No universal history-independent response is imposed.',
        'safety_plan': 'Before safety outputs, separately freeze direct exact-subspace output/state checks, false-predicate bit-equality checks for nonunity coefficients or unequal x/y states (including one-ULP differences), existing144 fallback cases and established ASan/UBSan/float-cast-overflow stress. No unrelated protection added.',
        'scoring': 'Complete raw stereo float32 at original levels/positions, with startup/events/quiet intervals/tails. No alignment, normalization, trimming or fitted gain. Retain every case/rate regression.',
        'decision': 'Any applicable candidate/safety gate fails: no promotion. Passing all1158 known cases is SELECTION ONLY and requires genuinely new frozen actual-plugin validation before any promotion.',
        'source_hashes': {'H0.cpp': sha(OUT / 'H0.cpp'), 'H1.cpp': sha(OUT / 'H1.cpp')},
    }
    dump(OUT / 'DECLARATION.json', declaration)
    dump(OUT / 'PRIOR-REVIEW.json', {'scope': 'Bounded read-only prior-source text search plus manual reading of canonical/H4 and prior Color trials, before this source was prepared.',
        'patterns': ['x1==y1', 'y1==x1', 'processUnityAware', 'c.b0==1', 'b1==a1'],
        'literal_prior_implementation_found': False,
        'distinct_from': 'Earlier zero-target removal and float Color/RAMP/target/state variants changed coefficients/state arithmetic and never guarded exact unity plus equal histories. Earlier buffer casts did not simplify unity arithmetic.',
        'evidence': {str(p): sha(p) for p in [OUT.parent / 'quiet-unity-trace/MANIFEST.json', OUT.parent / 'quiet-unity-trace/RESULTS.json', OUT.parent / 'quiet-unity-trace/PROJECTION.json',
            OUT.parent / 'color-zero-gain-decoupling-proposal/MANIFEST.json', ROOT / 'tools/trial_color_zero_target_v6.py', ROOT / 'tools/trial_color_ramp_v6.py']}})
    (OUT / 'FastApproxMath.h').write_bytes((KNOWN / 'native208-build/FastApproxMath.h').read_bytes())
    (OUT / 'LICENSE').write_bytes((KNOWN / 'native208-build/LICENSE').read_bytes())
    for suite, previous in [('broad1056', SCALAR / 'sdk'), ('known102', KNOWN / 'native208-build/framework')]:
        sdk = OUT / 'sdk' / suite
        sdk.mkdir(parents=True)
        for name in ['mpc_plugin.h', 'mpc_vst2_abi.h', 'mpc_resources.h', 'LICENSE']:
            (sdk / name).write_bytes((previous / name).read_bytes())
    flags = ['clang++', '-std=c++17', '-O3', '-shared', '-dynamiclib', '-fvisibility=hidden', '-isystem',
        '/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1']
    builds = {}
    for suite in ['broad1056', 'known102']:
        for model in ['H0', 'H1']:
            d = OUT / 'native-build' / suite / model
            d.mkdir(parents=True)
            (d / 'model.cpp').write_bytes((OUT / (model + '.cpp')).read_bytes())
            (d / 'FastApproxMath.h').write_bytes((OUT / 'FastApproxMath.h').read_bytes())
            (d / 'bridge.cpp').write_text(api.BRIDGE if suite == 'broad1056' else (KNOWN / 'native-bridge.cpp').read_text())
            command = flags + ['-I' + str(OUT / 'sdk' / suite), str(d / 'bridge.cpp'), '-o', str(d / 'render.dylib')]
            result = subprocess.run(command, capture_output=True, text=True)
            (d / 'compile.log').write_text(result.stdout + result.stderr)
            assert result.returncode == 0, result.stderr
            builds[suite + '/' + model] = {'command': command, 'files': {str(p): sha(p) for p in d.iterdir() if p.is_file()}}
    dump(OUT / 'BUILD-FROZEN-BEFORE.json', {'before_any_native_output': True, 'builds': builds,
        'compiler_version': subprocess.check_output(['clang++', '--version'], text=True)})
    paths = [Path(__file__), SOURCE, Path(api.__file__), KNOWN / 'native-bridge.cpp', KNOWN / 'RESULTS.json', KNOWN / 'FROZEN-BEFORE.json',
        KNOWN / 'NATIVE-PREDICTIONS-FROZEN.json', SCALAR / 'NATIVE-RESULTS.json', SCALAR / 'MANIFEST.json', color_root / 'plan-reference.json']
    files = {str(p): sha(p) for p in paths}
    for record in records:
        for key in ['plan', 'input', 'golden', 'reference', 'H4_baseline']:
            if record[key] is not None and record[key] not in files:
                files[record[key]] = sha(record[key])
    for record in known:
        for key in ['plan', 'input', 'H4_actual', 'H4_native', 'reference']:
            if record[key] not in files:
                files[record[key]] = sha(record[key])
    for p in OUT.rglob('*'):
        if p.is_file() and '__pycache__' not in p.parts:
            files[str(p)] = sha(p)
    dump(OUT / 'FROZEN-BEFORE.json', {'before_any_native_output': True, 'files': files,
        'candidate_source_sha256': sha(OUT / 'H1.cpp'), 'flags': flags,
        'next': 'Stop for parent source/plan review. Evaluation/safety runners must themselves be frozen additively before outputs.'})
    print(json.dumps({'prepared_no_output': True, 'candidate_sha256': sha(OUT / 'H1.cpp'),
        'source_patch_sha256': sha(OUT / 'H1.patch'), 'freeze_sha256': sha(OUT / 'FROZEN-BEFORE.json'),
        'broad_cases': len(records), 'known_selection_cases': len(known)}, indent=2), flush=True)


if __name__ == '__main__':
    main()
