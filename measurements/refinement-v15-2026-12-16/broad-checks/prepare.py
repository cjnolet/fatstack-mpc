#!/usr/bin/env python3
"""Metadata only: collect inherited recordings and lock execution sources.

No compiler, numerical module, WAV decoder, renderer or plugin is imported.
The complete expected WAV hashes come from the original immutable receipts;
they are checked from disk by the Root-gated runner before any sample load.
"""
import argparse
from collections import Counter
import difflib
import hashlib
import json
from pathlib import Path
import shutil
import sys
sys.dont_write_bytecode = True

OUT = Path(__file__).resolve().parent
BASE = OUT.parents[2]
TRIAL = OUT.parent / 'current209-float-color'
CANONICAL = Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
V12 = BASE / 'measurements/refinement-v12-2026-12-16'
V13 = BASE / 'measurements/refinement-v13-2026-12-16/input-floor'
V14 = BASE / 'measurements/refinement-v14-2026-12-16/color-eq-lowlevel'
OLD = BASE / 'measurements/refinement-v9-2026-12-15/gain-parameter-candidate/native209-build'
COMPILER = Path('/Library/Developer/CommandLineTools/usr/bin/clang++')
SDK = Path('/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk')
RAW_SHA = '094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b'
NATIVE_SHA = '4af1d673e8f003e7adc243eaef0119b3a8123c9a8f79d1cddf5a3a109bab02fc'
BRIDGE_SHA = 'cb6e63770045f65b4cbe4b551c151840b9006af7799c85cfddd9302585e734f9'
EXPECTED = {
    'v13_records': '675f4a50bad1519a61e51ef3c8d097fd6ff64a1e4ddd814d21b6eb76d05c4a93',
    'v14_records': '9a3f3bc29254744b1b098d67d317b1ec1b7ef98acbef99f756b7256a46441d4d',
    'v14_freeze': '5817b7d5b408e4df7ebddaa793987237156c74df29d62edbecd491a3df44d186',
    'v13_baseline': '09636dc2d76ecf5ecade2e5701d66ef480dfcfba4c6660a03471c95660322c22',
    'v14_h2': '02271be67366dea086582a116fef7f8f1fa01da4f909cfbc0de57a764663f75c',
}
COUNTS = {'benchmark822': 822, 'color24': 24, 'color_eq84': 84}
TOTAL_WORDS = 1310264056
COHORT_FIELDS = ('suite', 'kind', 'family', 'rate', 'history', 'block', 'scalar')


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1 << 20), b''):
            digest.update(block)
    return digest.hexdigest()


def read(path): return json.loads(Path(path).read_text())


def dump(path, value):
    with Path(path).open('x') as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write('\n')


def verify(files):
    for path, digest in files.items(): assert sha(path) == digest, path


def merge(files, added):
    for path, digest in added.items():
        assert path not in files or files[path] == digest, path
        files[path] = digest


def target_keys(rows):
    result = [r['key'] for r in rows if r['suite'] == 'color_eq84' and
              r['kind'] == 'low' and r['rate'] == 96000 and
              r['history'] == 'immediate' and r['color'] in (.125, .25)]
    assert len(result) == 4
    return result


def protocol(rows):
    return {
        'status': 'SOURCE_AND_METADATA_ONLY_ONE_ROOT_CHOSEN_CANDIDATE_NOT_BUILT',
        'selection': {'benchmark822': 822, 'Color25_and_C0': 24,
                      'calibrated_Color_EQ': 84, 'all': 930, 'raw_stereo_words': TOTAL_WORDS,
                      'new_reference': 0, 'reserved_offgrid': 0, 'reserved_C_067': 0},
        'source': 'Canonical raw209 from the Git worktree, never staging root raw207.',
        'primary': 'Every original full raw stereo frame at its ORIGINAL position from zero through EOF, including prefix, state priming, automation, transient, signed zero and tail. No alignment, latency compensation, fitted shift, padding, trim, scale fit, normalization, bias subtraction, endpoint/history LUT or recorded-waveform correction.',
        'baseline_gate': 'Adopt the exact prior V13 proof for846 and V14 proof for84 records, tied to unchanged accepted native209/current209 source and all original row identities, normalized parameters/events/rates/blocks/input/golden/reference/manifest hashes. Verify every original expected file hash and recompute all complete baseline/reference metrics and raw hashes with this runner before candidate output. This is explicitly reused known proof, never a blind test or new native build/replay. Any mismatch blocks candidate.',
        'candidate': 'Exactly one Root-selected program: preserve the exact current209 processUnityAware identity condition and shortcut, changing only its fallback return process(x) to return processMeasured(static_cast<float>(x)). Thus existing Float DFI/FMA casts apply to non-unity Color processing, with all coefficient/target/control/scheduling/gain/floor/version/UI code unchanged. A canonical control and this one candidate use the unchanged licensed bridge/framework and pinned toolchain. No variants or winner selection among failures.',
        'candidate_gates': {
            'per_record_peak_and_RMS_increase_at_most_FS': 1e-6,
            'no_old_1e_minus6_peak_pass_loss': True,
            'overall_and_each_suite_mean_complete_RMS_nonincrease': True,
            'every_full_cohort_and_every_individual_field_mean_complete_RMS_nonincrease': list(COHORT_FIELDS),
            'target_keys': target_keys(rows),
            'each_of_four_target_complete_RMS_strictly_improves': True,
            'target_mean_complete_RMS_strictly_improves': True,
            'target_Color_over_C0_max_abs_magnitude_error_db_strictly_improves': True,
            'target_Color_over_C0_max_abs_circular_phase_error_degrees_strictly_improves': True,
        },
        'target_response': 'Secondary declared diagnostic only: all original96 coherent bins, both original settled2s periods and both channels for96k/immediate/LOW C.125/.25 full+half. For each baseline/candidate/reference compute direct FFT Color/C0, then compare baseline/reference and candidate/reference. No fitted gain, alignment, frequency interpolation or phase unwrapping. All1536 bin rows retained. Complete-record accuracy remains primary.',
        'cohorts': 'Preserve the inherited full tuple suite/kind/family/rate/history/block/scalar, plus every individual field group and each entire suite. V14 family is calibrated-low/high; its original color and level remain in every row.',
        'old_failures': 'The V12 fixed-coefficient Float DFI family rejection, V13 input-floor rejection, and V14 predecessor native-headroom and original stationarity failures remain failures. Earlier V6/V8 audio-float trial regressions remain rejected; those trials lacked the later exact unity shortcut, so this continuous current209 fallback-only experiment is distinct. These known-data tests cannot establish private state/rounding mechanism, exact identity or fresh validation.',
        'failure_policy': 'Retain every failed guard, raw candidate output, full score, per-channel/window score, strict regression and receipt. No retry by changing source, thresholds, selection, topology, gain or histories after candidate output.',
        'latency': 'Each of the1860 inherited actual H2/reference file records is pinned to its original manifest with latency_compensation=false and reported latency_samples=0. This metadata is NOT a measured causal-onset result. The one-line candidate adds no buffer/padding. A separate Root-owned measured causal-onset/latency study is required and must be reported before promotion; no lag is explained as intentional before investigation. Graph peak location is not accepted as measured latency.',
        'promotion': 'No promotion, runtime/UI/device mutation, installation, restart, release or publication. A successful known-data gate requires independent fresh validation, the separate measured causal-onset/latency study and Root review before any production change.',
        'execution': 'All runner stages require ROOT-GO.json binding this metadata freeze. Baseline reuses strictly pinned old exact proofs and freshly recomputes all raw baseline/reference metrics. Build compiles only the one candidate, retaining the unchanged canonical source snapshot as control, then stops before library load. Candidate requires Root-pinned compiled, complete baseline and CANDIDATE-LOCK receipts.',
    }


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


def prepare_source():
    assert not TRIAL.exists()
    source = (CANONICAL / 'plugins/Fatstack/src/Fatstack.cpp').read_text()
    old = '''    double processUnityAware(double x) {
        if(c.b0==1. && c.b1==c.a1 && c.b2==c.a2 && x1==y1 && x2==y2) {
            x2=y2=x1;x1=y1=x;
            return x;
        }
        return process(x);
    }
'''
    new = old.replace('        return process(x);\n',
                      '        return processMeasured(static_cast<float>(x));\n')
    assert source.count(old) == 1
    candidate = source.replace(old, new)
    shared = TRIAL / 'source209'; shared.mkdir(parents=True)
    for name in ['FastApproxMath.h', 'FloatGainMapping.h', 'LICENSE']:
        shutil.copy2(OLD / name, shared / name)
    shutil.copytree(OLD / 'framework', shared / 'framework')
    commands = {}
    for name, text in [('canonical209', source), ('float-color', candidate)]:
        folder = TRIAL / name; folder.mkdir()
        (folder / 'model.cpp').write_text(text)
        shutil.copy2(OLD / 'bridge.cpp', folder / 'bridge.cpp')
        if name == 'float-color':
            commands[name] = [str(COMPILER), '-std=c++17', '-O3', '-fno-fast-math',
                '-ffp-contract=off', '-fno-associative-math', '-dynamiclib', '-nostdinc++',
                '-isysroot', str(SDK), '-isystem', str(SDK / 'usr/include/c++/v1'),
                '-I', str(shared), '-I', str(shared / 'framework'), str(folder / 'bridge.cpp'),
                '-o', str(folder / 'render.dylib')]
    assert sha(TRIAL / 'canonical209/model.cpp') == RAW_SHA
    assert sha(TRIAL / 'canonical209/bridge.cpp') == sha(TRIAL / 'float-color/bridge.cpp') == BRIDGE_SHA
    (TRIAL / 'SOURCE-DIFF.patch').write_text(''.join(difflib.unified_diff(
        source.splitlines(True), candidate.splitlines(True), fromfile='canonical209', tofile='float-color')))
    dump(TRIAL / 'BUILD-COMMANDS.json', {'commands': commands, 'no_build_executed': True,
        'one_concrete_hypothesis_no_variants': True,
        'source': 'Canonical current209; only processUnityAware non-unity fallback uses existing processMeasured Float kernel.',
        'old_V6_V8_failures_retained': True})
    files = {str(path): sha(path) for path in sorted(TRIAL.rglob('*')) if path.is_file()}
    for path in [COMPILER, SDK / 'usr/include/c++/v1/cmath', SDK / 'usr/include/math.h',
                 OLD / 'bridge.cpp', OLD / 'LICENSE', OLD / 'framework/LICENSE',
                 OLD / 'FastApproxMath.h', OLD / 'FloatGainMapping.h',
                 CANONICAL / 'plugins/Fatstack/src/Fatstack.cpp', CANONICAL / 'LICENSE']:
        files[str(path)] = sha(path)
    dump(TRIAL / 'SOURCE-FROZEN.json', {'files': files,
        'canonical_base_sha256': RAW_SHA, 'candidate_count': 1,
        'no_build_or_candidate_output_yet': True,
        'exact_change': 'The single non-unity fallback line inside processUnityAware only.',
        'identity_shortcut_and_unequal_tail_test_unchanged': True,
        'no_coefficient_control_target_schedule_gain_floor_version_UI_change': True,
        'known_prior_failures_not_overwritten': True})


def prepare():
    assert not (OUT / 'RECORDS.json').exists() and not (OUT / 'renders').exists()
    assert sha(V13 / 'RECORDS.json') == EXPECTED['v13_records']
    assert sha(V14 / 'RECORDS.json') == EXPECTED['v14_records']
    assert sha(V14 / 'FROZEN-BEFORE.json') == EXPECTED['v14_freeze']
    assert sha(CANONICAL / 'plugins/Fatstack/src/Fatstack.cpp') == RAW_SHA
    inherited = read(V13 / 'FROZEN-BEFORE-BUILD.json')
    assert inherited['records'] == 846 and inherited['holdout_records'] == 0
    rows = read(V13 / 'RECORDS.json')['records']
    assert len(rows) == 846 and sum(2 * r['frames'] for r in rows) == 1113128984
    files = dict(inherited['files'])
    v14_freeze = read(V14 / 'FROZEN-BEFORE.json')
    merge(files, v14_freeze['files'])
    receipts = {role: read(V14 / ('RENDER-' + role + '.json'))
                for role in ['h2-arm64', 'reference']}
    assert sha(V13 / 'BASELINE-PARITY.json') == EXPECTED['v13_baseline']
    assert sha(V14 / 'RENDER-h2-arm64.json') == EXPECTED['v14_h2']
    native_receipt = read(V14 / 'NATIVE-PREDICTIONS-FROZEN.json')
    assert receipts['h2-arm64']['native_lock_sha256'] == sha(V14 / 'NATIVE-PREDICTIONS-FROZEN.json')
    merge(files, native_receipt['files'])
    for receipt in receipts.values():
        assert receipt['source_freeze_sha256'] == EXPECTED['v14_freeze']
        assert receipt['outputs'] == 84
        merge(files, receipt['files'])
    assert receipts['h2-arm64']['native_parity']['all84_byte_exact']
    for old in read(V14 / 'RECORDS.json')['records']:
        row = dict(old)
        row['key'] = 'color-eq/' + old['key']
        row.update(suite='color_eq84', family='calibrated-' + row['kind'], scalar='',
                   golden=old['outputs']['h2-arm64'], reference=old['outputs']['reference'])
        row['golden_sha256'] = files[row['golden']]
        row['reference_sha256'] = files[row['reference']]
        row['manifests'] = {role: str(Path(old['outputs'][name]).parent / 'manifest.json')
                            for role, name in [('fatstack', 'h2-arm64'), ('reference', 'reference')]}
        rows.append(row)
    assert len(rows) == len({r['key'] for r in rows}) == 930
    assert Counter(r['suite'] for r in rows) == COUNTS
    assert sum(2 * r['frames'] for r in rows) == TOTAL_WORDS
    for row in rows:
        assert len(row['initial']) == 4 and row['frames'] > 0
        for name in ['input', 'golden', 'reference']:
            assert row[name] in files, (row['key'], name)
        assert files[row['golden']] == row['golden_sha256']
        assert files[row['reference']] == row['reference_sha256']
        assert all(path in files for path in row['manifests'].values())
        row['latency'] = latency_metadata(row, files)
    dependencies = [
        V13 / name for name in ['RECORDS.json', 'FROZEN-BEFORE-BUILD.json',
                               'BASELINE-PARITY.json', 'COMPILED-BEFORE-OUTPUT.json',
                               'ASSESSMENT.json', 'FINAL-RECEIPT.json']]
    dependencies += [V14 / name for name in ['RECORDS.json', 'JOBS.json', 'PROTOCOL.json',
        'FROZEN-BEFORE.json', 'ARTIFACT-LOCK.json', 'FREQUENCIES.json',
        'NATIVE-PREDICTIONS-FROZEN.json', 'RENDER-h2-arm64.json',
        'RENDER-reference.json', 'RAW-RESULTS.json', 'FINAL-RECEIPT.json']]
    dependencies += [V12 / 'color25-kernel/FINAL-RECEIPT.json',
        V12 / 'color25-kernel-review/FINAL-RECEIPT.json',
        CANONICAL / 'LICENSE', CANONICAL / 'desktop/PluginProcessor.cpp',
        CANONICAL / 'desktop/OfflineRender.cpp',
        CANONICAL / 'docs/REFERENCE-MATCHING-POLICY.md',
        CANONICAL / 'plugins/Fatstack/src/Fatstack.cpp',
        OLD / 'render.dylib', OLD / 'model.cpp', OLD / 'bridge.cpp',
        OLD / 'FastApproxMath.h', OLD / 'FloatGainMapping.h', OLD / 'LICENSE',
        COMPILER, SDK / 'usr/include/c++/v1/cmath', SDK / 'usr/include/math.h']
    dependencies += [p for p in sorted((OLD / 'framework').rglob('*')) if p.is_file()]
    for path in dependencies:
        # Only metadata/source/tool artifacts are freshly hashed here; inherited
        # WAVs are never decoded or read and their original expected hashes stay.
        digest = sha(path)
        assert str(path) not in files or files[str(path)] == digest, str(path)
        files[str(path)] = digest
    assert files[str(OLD / 'render.dylib')] == NATIVE_SHA
    assert files[str(OLD / 'bridge.cpp')] == BRIDGE_SHA
    prepare_source()
    for path in sorted(TRIAL.rglob('*')):
        if path.is_file(): files[str(path)] = sha(path)
    dump(OUT / 'RECORDS.json', {'count': 930, 'holdout_selected': 0,
         'raw_stereo_words': TOTAL_WORDS, 'records': rows})
    dump(OUT / 'PROTOCOL.json', protocol(rows))
    inventory = {suite: {'records': sum(r['suite'] == suite for r in rows),
                         'raw_stereo_words': sum(2 * r['frames'] for r in rows if r['suite'] == suite)}
                 for suite in COUNTS}
    cohorts = Counter(tuple(r[k] for k in COHORT_FIELDS) for r in rows)
    dump(OUT / 'COHORTS.json', {'suites': inventory, 'all_records': 930,
        'all_raw_stereo_words': TOTAL_WORDS, 'cohort_fields': list(COHORT_FIELDS),
        'full_cohorts': [{'key': dict(zip(COHORT_FIELDS, key)), 'records': count}
                         for key, count in sorted(cohorts.items())],
        'target_keys': target_keys(rows), 'sample_data_not_loaded': True})
    dump(OUT / 'EXPECTED-INPUTS.json', {'files': files,
        'inherited_WAV_hashes_not_remeasured': True,
        'full_disk_hash_verification_required_before_sample_load': True})
    print('Prepared930 metadata rows / 1,310,264,056 stereo words and one source-only Float Color program; no sample decode/build/math/render.')


def amend_latency():
    """One pre-freeze metadata amendment; preserve the complete earlier draft."""
    assert not (OUT / 'FROZEN-BEFORE.json').exists() and not (OUT / 'renders').exists()
    assert not list(TRIAL.rglob('*.dylib'))
    draft = OUT / 'draft-before-latency-steering'; draft.mkdir()
    for name in ['RECORDS.json', 'PROTOCOL.json', 'COHORTS.json', 'EXPECTED-INPUTS.json',
                 'prepare.py', 'run.py', 'README.md']:
        shutil.copy2(OUT / name, draft / name)
    records = read(OUT / 'RECORDS.json'); files = read(OUT / 'EXPECTED-INPUTS.json')['files']
    for row in records['records']:
        assert 'latency' not in row
        row['latency'] = latency_metadata(row, files)
    for name, value in [('RECORDS.json', records), ('PROTOCOL.json', protocol(records['records']))]:
        (OUT / name).write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')
    print('Pinned1860 original reported-zero/compensation-off file records before freeze; no causal-onset measurement claimed.')


def freeze():
    assert not (OUT / 'FROZEN-BEFORE.json').exists() and not (OUT / 'renders').exists()
    assert not (OUT / 'CANDIDATE-LOCK.json').exists()
    assert not list(TRIAL.rglob('*.dylib'))
    rows = read(OUT / 'RECORDS.json')['records']
    assert read(OUT / 'PROTOCOL.json') == protocol(rows)
    expected = read(OUT / 'EXPECTED-INPUTS.json')['files']
    assert all(row['latency'] == latency_metadata(row, expected) for row in rows)
    files = {str(p): sha(p) for p in sorted(OUT.rglob('*')) if p.is_file()}
    dump(OUT / 'FROZEN-BEFORE.json', {'files': files, 'records': 930,
        'raw_stereo_words': TOTAL_WORDS, 'holdout_records': 0,
        'canonical_source_sha256': RAW_SHA, 'native_library_sha256': NATIVE_SHA,
        'bridge_sha256': BRIDGE_SHA, 'protocol_sha256': sha(OUT / 'PROTOCOL.json'),
        'expected_inputs_sha256': sha(OUT / 'EXPECTED-INPUTS.json'),
        'candidate_source_freeze_sha256': sha(TRIAL / 'SOURCE-FROZEN.json'),
        'no_build_library_load_sample_decode_or_DSP': True,
        'root_GO_required': 'ROOT-GO.json: frozen_before_sha256 + explicit stages. Candidate additionally binds compiled_lock_sha256, baseline_parity_sha256 and candidate_lock_sha256.',
        'known_data_only_no_promotion': True})
    print(sha(OUT / 'FROZEN-BEFORE.json'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=['prepare', 'amend_latency', 'freeze'])
    globals()[parser.parse_args().stage]()
