#!/usr/bin/env python3
"""Source/metadata preparation only; no DSP, compiler or sample arithmetic."""
import difflib
import hashlib
import json
from pathlib import Path
import shutil
import sys

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
BASE = OUT.parents[2]
V12 = BASE / 'measurements/refinement-v12-2026-12-16'
PRIOR = V12 / 'callback-color-phase'
COLOR = V12 / 'color25-direct-ftz'
CANONICAL = Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
OLD = BASE / 'measurements/refinement-v9-2026-12-15/gain-parameter-candidate/native209-build'
RAW_SHA = '094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b'
NATIVE_SHA = '4af1d673e8f003e7adc243eaef0119b3a8123c9a8f79d1cddf5a3a109bab02fc'
SDK = Path('/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk')
COMPILER = '/Library/Developer/CommandLineTools/usr/bin/clang++'
V12_TRANSFER_SHA = 'ace2b67454f8c6c304e4ff89dea98f342ebc1ff691b69236f082a1e866da6a0b'


def sha(path):
    result = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1 << 20), b''):
            result.update(block)
    return result.hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def dump(path, value):
    with Path(path).open('x') as stream:
        stream.write(json.dumps(value, indent=2, allow_nan=False) + '\n')


def inventory(folder):
    return {str(p): sha(p) for p in sorted(Path(folder).rglob('*')) if p.is_file()}


def verify(files):
    for path, digest in files.items():
        assert sha(path) == digest, path


def closed_V12_hash(relative):
    manifest = CANONICAL / 'measurements/refinement-v12-2026-12-16/closeout/TRANSFER-MANIFEST.json'
    assert sha(manifest) == V12_TRANSFER_SHA
    records = read(manifest)['all_original_source_text_snapshot']
    key = 'measurements/refinement-v12-2026-12-16/' + relative
    return records[key]['sha256']


def prior_data_pins():
    # Read only small prefix metadata from large immutable receipts; never parse
    # their repeated sample/cell data and never decode an audio file here.
    data_go_path = V12 / 'color25-kernel/ROOT-DATA-GO.json'
    assert sha(data_go_path) == closed_V12_hash('color25-kernel/ROOT-DATA-GO.json')
    data_go = read(data_go_path)
    render_path = COLOR / 'RENDER-h2-arm64.json'
    assert sha(render_path) == closed_V12_hash('color25-direct-ftz/RENDER-h2-arm64.json')
    with render_path.open() as stream:
        prefix = stream.read(1 << 20)
    marker = '"files":'
    start = prefix.index(marker) + len(marker)
    pinned_h2, end = json.JSONDecoder().raw_decode(prefix[start:].lstrip())
    assert isinstance(pinned_h2, dict) and end < len(prefix) - start
    assert len([path for path in pinned_h2 if path.endswith('.wav')]) == 24
    physical = read(COLOR / 'FROZEN-BEFORE.json')['files']
    assert sha(COLOR / 'FROZEN-BEFORE.json') == closed_V12_hash('color25-direct-ftz/FROZEN-BEFORE.json')
    input_paths = [row['file'] for row in read(COLOR / 'INPUTS.json')['files']]
    pinned = dict(pinned_h2)
    pinned.update(data_go['reference_WAV_sha256'])
    pinned.update({path: physical[path] for path in input_paths})
    assert len(data_go['reference_WAV_sha256']) == 24
    verify(pinned)
    return pinned


def source_change(source):
    replacements = [
        ('        activated = false; frameCount = 0; startupPhase = 0;\n',
         '        activated = false; frameCount = 0; startupPhase = 0;\n'
         '        callbackFloorNegative = true;\n'),
        ('        if (context.numInputs < 1 || context.numOutputs < 1) return;\n',
         '        if (context.numInputs < 1 || context.numOutputs < 1) return;\n'
         '        const float callbackFloor = callbackFloorNegative ? -1.e-18f : 1.e-18f;\n'
         '        callbackFloorNegative = !callbackFloorNegative;\n'),
        ('                a[ch][n]=std::isfinite(x)?x:0;\n',
         '                a[ch][n]=std::isfinite(x)?static_cast<float>(static_cast<float>(x)+callbackFloor):0;\n'),
        ('    uint64_t frameCount = 0;\n',
         '    uint64_t frameCount = 0;\n'
         '    bool callbackFloorNegative = true;\n'),
    ]
    for before, after in replacements:
        assert source.count(before) == 1, before
        source = source.replace(before, after)
    return source


def records():
    assert sha(PRIOR / 'RECORDS.json') == closed_V12_hash('callback-color-phase/RECORDS.json')
    main = read(PRIOR / 'RECORDS.json')
    assert main['count'] == 822 and main['holdout_selected'] == 0
    rows = [dict(row, suite='benchmark822', scalar='') for row in main['records']]
    known = prior_data_pins()
    for job in read(COLOR / 'JOBS.json')['jobs']:
        for call in job['native_calls']:
            scalar = call['case']
            for probe in job['probes']:
                own = COLOR / 'renders/h2-arm64' / job['name'] / scalar
                ref = COLOR / 'renders/reference' / job['name'] / scalar
                rows.append(dict(
                    key='color25/' + job['name'] + '/' + scalar + '/' + probe,
                    job=job['name'], case=scalar, probe=probe,
                    kind=job['kind'], family='color25' if job['kind'] == 'main' else 'color0-negative',
                    suite='color24', scalar=scalar, rate=job['rate'], history=job['history'],
                    block=job['block'], prefix=job['prefix'], frames=job['frames'],
                    onset=job['onset'], prime_end=job['prime_end'], window_end=job['window_end'],
                    input=str(Path(job['input']) / probe), initial=call['initial'],
                    events=[dict(frame=n, values=values)
                            for n, values in zip(call['event_frames'], call['event_values'])],
                    golden=str(own / probe), reference=str(ref / probe),
                    golden_sha256=known[str(own / probe)], reference_sha256=known[str(ref / probe)],
                    manifests={'fatstack': str(own / 'manifest.json'), 'reference': str(ref / 'manifest.json')}))
    assert len(rows) == 846 and len({r['key'] for r in rows}) == 846
    return rows


def protocol(rows):
    zero = [r['key'] for r in rows if r['suite'] == 'color24' and r['probe'] == 'zero.wav']
    assert len(zero) == 8
    return {
        'status': 'SOURCE_ONLY_PREPARATION_ROOT_GO_REQUIRED_BEFORE_BUILD_OR_DSP',
        'hypothesis': 'One Float input-floor composition before the unchanged full raw209 graph.',
        'program': {
            'amplitude_literal': '1.e-18f', 'positive_word_from_prior': '0x219392ef',
            'first_valid_process_call_sign': -1,
            'clock': 'Each raw process invocation passing the existing I/O guard flips one shared stereo sign, including valid zero-frame calls; no 64-chunk/sample/activation reset.',
            'input': 'For finite original Float input x, RN32(x + signed Float literal), promoted to the original Double work buffer. Nonfinite input remains original positive zero.',
            'reset': 'Member initializer and every existing reset restore first-valid-call negative; prepare already calls reset.',
            'zero_frame_limit': 'The accepted bridge and all846 conditions have only positive-sized calls. Counting valid zero-frame invocations is an explicit candidate policy, not established reference behavior.',
            'no_IO_limit': 'The original numInputs/numOutputs guard returns before phase advancement.',
            'precision': 'One Float add with inherited SDK FP mode; no Double floor addition, FMA, per-stage or output addition.'},
        'source_diff': 'Only callback phase initialization/reset/toggle and finite input add. All coefficient, target, parameter, state, idle and output code unchanged.',
        'primary': 'Every complete raw stereo recording, original positions/levels from frame0 to EOF, including all prefixes/prime/events/zero signs/tails. No alignment, scale fit, trim, bias subtraction or waveform correction.',
        'selection': {'benchmark822': 822, 'Color25_and_C0': 24, 'all': 846, 'new_reference': 0, 'offgrid_holdouts': 0},
        'baseline_gate': 'Fresh byte-identical canonical source build AND accepted pinned native209 reproduce every actual H2 golden word on all846 conditions before candidate output.',
        'candidate_gates': {
            'all846_per_record_max_increase_at_most_FS': 1e-6,
            'all846_per_record_RMS_increase_at_most_FS': 1e-6,
            'no_old_1e_minus6_peak_pass_loss': True,
            'overall846_and_each822_24_suite_mean_RMS_nonincrease': True,
            'every_suite_kind_family_rate_history_block_scalar_cohort_mean_RMS_nonincrease': True,
            'all4_C0_negative_entire16384plus37_stereo_probe_reference_word_exact': True,
            'each_of_all8_complete_zero_control_exact_word_counts_non_decreasing': True,
            'strict_aggregate_complete_word_improvement_on_all8_zero_controls': zero,
            'all10_inherited_Color25_instrument_gates_using_fixed_reference_floor_predicate': True},
        'old_timing_target': 'Record delayed44.1k jump peak/RMS deltas and whether strict improvement occurs. Timing-trial target-improvement gates are not applicable to this different hypothesis; never claim that they passed or the timing/Color gap was solved.',
        'all_failures': 'Keep complete scores, per-channel and fixed-window metrics, exact-word/ordered-Float distances, every strict max/RMS regression, all output WAV hashes and the full eight-control set.',
        'known_prior': 'V8 identifies call0negative/all-call sign clock and rounded word in silence, not private insertion point/precision. Fixed Float input-add changed no input words in three old quiet nonzero recordings; its non-explanation remains. V12 unforced stationary Float family remains empty; no rejected denominator/numerator is reused.',
        'limitations': 'This can assess silence/near-zero forcing and precision. Tiny floor-word improvement does not establish audible Color improvement, coefficient identity, private Float state, or whole-plugin equivalence.',
        'fresh_validation': 'Only after source/output locks and root review: separately frozen block127/128, coprime onset shifts and independent continuous/binary/chirp probes with C0 controls. No promotion from these known-data scores alone.',
        'stop': 'Any baseline failure stops candidate. Candidate failures preserved with no amplitude/clock/precision/location/source variants, gate relaxation, fit or selection among failures.',
        'excluded': ['V12 modifications', '32 offgrid benchmark settings', 'reserved C.067', 'new reference/plugin builds', 'runtime/Git/UI/device/deployment changes']}


def prepare():
    assert not (OUT / 'RECORDS.json').exists() and not (OUT / 'renders').exists()
    canonical = CANONICAL / 'plugins/Fatstack/src/Fatstack.cpp'
    assert sha(canonical) == sha(OLD / 'model.cpp') == RAW_SHA
    assert sha(OLD / 'render.dylib') == NATIVE_SHA
    source = canonical.read_text()
    candidate = source_change(source)
    snap = OUT / 'source209'
    snap.mkdir()
    for name in ['model.cpp', 'bridge.cpp', 'FastApproxMath.h', 'FloatGainMapping.h', 'LICENSE']:
        shutil.copy2(OLD / name, snap / name)
    shutil.copytree(OLD / 'framework', snap / 'framework')
    commands = {}
    for name, text in [('canonical', source), ('input-floor', candidate)]:
        folder = OUT / 'models' / name
        folder.mkdir(parents=True)
        (folder / 'model.cpp').write_text(text)
        shutil.copy2(OLD / 'bridge.cpp', folder / 'bridge.cpp')
        commands[name] = [COMPILER, '-std=c++17', '-O3', '-fno-fast-math',
            '-ffp-contract=off', '-fno-associative-math', '-dynamiclib', '-nostdinc++',
            '-isysroot', str(SDK), '-isystem', str(SDK / 'usr/include/c++/v1'),
            '-I', str(snap), '-I', str(snap / 'framework'), str(folder / 'bridge.cpp'),
            '-o', str(folder / 'render.dylib')]
    assert sha(OUT / 'models/canonical/model.cpp') == RAW_SHA
    (OUT / 'SOURCE-DIFF.patch').write_text(''.join(difflib.unified_diff(
        source.splitlines(True), candidate.splitlines(True), fromfile='canonical209', tofile='input-floor')))
    rows = records()
    dump(OUT / 'RECORDS.json', {'count': 846, 'holdout_selected': 0, 'records': rows})
    dump(OUT / 'PROTOCOL.json', protocol(rows))
    dump(OUT / 'BUILD-COMMANDS.json', {'commands': commands, 'no_build_executed': True,
        'baseline_library': str(OLD / 'render.dylib'), 'baseline_library_sha256': NATIVE_SHA,
        'environment_fix_before_first_build': 'Explicit sysroot and one C++ wrapper tree (-nostdinc++); no fastmath/contraction/reassociation.'})
    print('Prepared one input-floor source program and all846 metadata conditions; no build/audio/math.')


def freeze():
    assert not (OUT / 'FROZEN-BEFORE-BUILD.json').exists()
    assert not (OUT / 'renders').exists() and not list((OUT / 'models').glob('*/render.dylib'))
    rows = read(OUT / 'RECORDS.json')['records']
    assert read(OUT / 'PROTOCOL.json') == protocol(rows)
    files = inventory(OUT)
    dependencies = [CANONICAL / 'plugins/Fatstack/src/Fatstack.cpp',
        CANONICAL / 'measurements/refinement-v12-2026-12-16/closeout/TRANSFER-MANIFEST.json',
        CANONICAL / 'desktop/PluginProcessor.cpp', CANONICAL / 'docs/REFERENCE-MATCHING-POLICY.md',
        OLD / 'render.dylib', PRIOR / 'BASELINE-REFACTOR-PARITY.json',
        V12 / 'color25-ftz-audit/FINAL-RECEIPT.json', V12 / 'color25-kernel/FINAL-RECEIPT.json',
        V12 / 'color25-kernel-review/FINAL-RECEIPT.json',
        CANONICAL / 'measurements/refinement-v8-2026-12-15/reference-floor-identification/REPORT.md',
        OUT.parent / 'forcing-proposal/PROPOSAL.md',
        OUT.parent / 'input-floor-review-callback/REPORT.md',
        Path(COMPILER),
        SDK / 'usr/include/c++/v1/cmath', SDK / 'usr/include/math.h']
    for name in ['JOBS.json', 'PROTOCOL.json', 'FROZEN-BEFORE.json', 'ARTIFACT-LOCK.json',
                 'NATIVE-PREDICTIONS-FROZEN.json', 'GAIN-MAPPING.json', 'CALL-PHASE.json',
                 'INPUTS.json', 'RENDER-h2-arm64.json', 'RENDER-reference.json']:
        dependencies.append(COLOR / name)
    dependencies += [PRIOR / 'FROZEN-BEFORE-BUILD.json', PRIOR / 'RECORDS.json',
                     V12 / 'color25-kernel/ROOT-DATA-GO.json']
    for name in ['prepare.py', 'predicates.py']:
        dependencies.append(COLOR / name)
    # The unchanged instrument worker imports its own frozen preparation chain.
    for folder in [V12 / 'color25-direct', V12 / 'color25-ftz-math', V12 / 'color25-instrument']:
        dependencies += list(folder.glob('*.py'))
    for row in rows:
        for key in ['input', 'golden', 'reference']:
            files[row[key]] = sha(row[key])
        for path in row['manifests'].values():
            files[path] = sha(path)
        assert files[row['golden']] == row['golden_sha256']
        assert files[row['reference']] == row['reference_sha256']
    known = prior_data_pins()
    for row in rows:
        if row['suite'] == 'color24':
            assert files[row['input']] == known[row['input']]
            assert files[row['golden']] == known[row['golden']]
            assert files[row['reference']] == known[row['reference']]
    benchmark_freeze = read(PRIOR / 'FROZEN-BEFORE-BUILD.json')['files']
    assert sha(PRIOR / 'FROZEN-BEFORE-BUILD.json') == closed_V12_hash('callback-color-phase/FROZEN-BEFORE-BUILD.json')
    for row in rows:
        if row['suite'] == 'benchmark822':
            for key in ['input', 'golden', 'reference']:
                assert files[row[key]] == benchmark_freeze[row[key]], row[key]
    for path in dependencies:
        files[str(path)] = sha(path)
    for path, digest in read(COLOR / 'ARTIFACT-LOCK.json')['pins'].items():
        assert sha(path) == digest
        files[path] = digest
    dump(OUT / 'FROZEN-BEFORE-BUILD.json', {'records': 846, 'benchmark_records': 822,
        'Color25_and_C0_records': 24, 'holdout_records': 0, 'files': files,
        'canonical_source_sha256': RAW_SHA, 'protocol_sha256': sha(OUT / 'PROTOCOL.json'),
        'root_GO_required': 'ROOT-GO.json must bind frozen_before_build_sha256 and explicit build/parity/variant/assessment stages.',
        'no_build_library_load_model_math_audio_or_new_reference': True,
        'failure_policy': 'Preserve every failure; no rephasing/amplitude/location/precision/source/gate variant after outputs.'})
    print(sha(OUT / 'FROZEN-BEFORE-BUILD.json'))


if __name__ == '__main__':
    assert len(sys.argv) == 2 and sys.argv[1] in ['prepare', 'freeze']
    globals()[sys.argv[1]]()
