#!/usr/bin/env python3
"""Verify source/input/freeze bytes only; never import the producer or open outputs."""
import ast
import hashlib
import json
from pathlib import Path
import sys
sys.dont_write_bytecode = True

OUT = Path(__file__).resolve().parent
EXPERIMENT = OUT.parent / 'color-transient-feedthrough'
SOURCE_HASHES = {
    'prepare.py': '213706f4925934c4777b7eff6436ca2d494ddf31d1065c33f0c336c7291c87f7',
    'scalar_math.py': '44388a493fbd3b8f8454d7522268b788f8a0f9e66701085412e9921b9e1665cb',
    'predicates.py': '40e0e7f3afa59e6ff48a9b8f18f279a2908696d4a506ada46b021f3d0d051ed3',
    'run.py': '403f27796bee34dd49001f1f3e27de9d7139f7ff259770fd6764525437509b0e',
    'plots.py': '25da87686e21da4d8f4d426034f0e520b4f82c8d6923398e6a8c4c3ca7b2ead6',
    'README.md': '7b7fe3096b3b3e74ec56b8d870d854dc446007db3aa76d127184e0d80b4cd150',
}
DRAFT_PROTOCOL_SHA = '0c11d4ba02d87f9f50d8c2fc633521f5797a2844c392e8c870c632f9d4c1f701'
INPUT_RECEIPT_SHA = '2fe67fccd295b3e99fc37425bfc26f5a6ca28eca96e71b061d303a3b7293057b'


def sha(path):
    hasher = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for part in iter(lambda: stream.read(1 << 20), b''):
            hasher.update(part)
    return hasher.hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def main():
    destination = OUT / 'SOURCE-REVIEW.json'
    assert not destination.exists()
    assert not (EXPERIMENT / 'renders').exists()
    assert not (EXPERIMENT / 'SYNTHETIC-RESULTS.json').exists()
    for name, expected in SOURCE_HASHES.items():
        assert sha(EXPERIMENT / name) == expected, name
        if name.endswith('.py'):
            ast.parse((EXPERIMENT / name).read_text())

    protocol_path = EXPERIMENT / 'PROTOCOL.json'
    protocol = read(protocol_path)
    assert protocol['independent_method_source_review_complete'] is True
    draft = dict(protocol)
    draft['independent_method_source_review_complete'] = False
    draft['status'] = 'CONCRETE_SOURCE_INPUT_EXECUTOR_PREPARATION_NO_OUTPUTS'
    draft_bytes = (json.dumps(draft, indent=2, allow_nan=False) + '\n').encode()
    assert hashlib.sha256(draft_bytes).hexdigest() == DRAFT_PROTOCOL_SHA
    for path, expected in protocol['independent_review_files'].items():
        assert sha(path) == expected, path

    freeze_path = EXPERIMENT / 'FROZEN-BEFORE.json'
    freeze = read(freeze_path)
    assert freeze['records_per_role'] == 1776 and freeze['shared_inputs'] == 148
    assert freeze['canonical_raw_source_sha256'] == (
        '094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b')
    assert sha(freeze['bindings']['native_h2']) == (
        '4af1d673e8f003e7adc243eaef0119b3a8123c9a8f79d1cddf5a3a109bab02fc')
    for path, expected in freeze['files'].items():
        assert sha(path) == expected, path
    for name, expected in SOURCE_HASHES.items():
        assert freeze['files'][str(EXPERIMENT / name)] == expected
    assert freeze['files'][str(protocol_path)] == sha(protocol_path)

    input_receipt = OUT / 'INPUT-SOURCE-CHECKS.json'
    assert sha(input_receipt) == INPUT_RECEIPT_SHA
    checked = read(input_receipt)
    assert checked['review_script_sha256'] == sha(OUT / 'check_inputs.py')
    for path, expected in checked['input_files_verified'].items():
        assert freeze['files'][path] == expected
    for name, expected in checked['source_and_plan_hashes'].items():
        if name != 'prepare.py':
            assert sha(EXPERIMENT / name) == expected, name
    added = (
        "    questions=OUT.parent/'QUESTIONS-BEFORE-OUTPUT.md'\n"
        "    assert sha(questions)=='7fe397260c2c53aadef10f6377be1399f1464293c874760abf5674ea87e61c2a'\n"
        "    pins[str(questions)]=sha(questions)\n")
    prepared = (EXPERIMENT / 'prepare.py').read_text()
    assert prepared.count(added) == 1
    assert hashlib.sha256(prepared.replace(added, '').encode()).hexdigest() == (
        checked['source_and_plan_hashes']['prepare.py'])

    clocks = {}
    timeline = read(EXPERIMENT / 'CALL-TIMELINE.json')['blocks']
    ages = protocol['fixed_ages']
    for block in (64, 127, 128):
        calls = timeline[str(block)]
        assert calls[0]['begin'] == 0 and calls[-1]['end'] == 276900
        assert all(0 < row['end'] - row['begin'] <= block for row in calls)
        assert all(a['end'] == b['begin'] for a, b in zip(calls, calls[1:]))
        assert {168000, 240000} <= {row['begin'] for row in calls}
        values = []
        for age in ages:
            frame = 240000 + age
            containing = [row for row in calls if row['begin'] <= frame < row['end']]
            assert len(containing) == 1
            call = containing[0]
            chunk_begin = call['begin'] + 64 * ((frame - call['begin']) // 64)
            chunk_end = min(chunk_begin + 64, call['end'])
            values.append({
                'age': age, 'pulse_frame': frame, 'callback_index': call['index'],
                'callback_begin': call['begin'], 'callback_end': call['end'],
                'callback_offset': frame - call['begin'],
                'inner_chunk_begin': chunk_begin, 'inner_chunk_end': chunk_end,
                'inner_chunk_offset': frame - chunk_begin,
                'global_frame_mod32': frame % 32,
                'callback_offset_mod32': (frame - call['begin']) % 32,
                'coordinates_only_not_a_private_clock_claim': True})
        assert len(values) == 147
        clocks[str(block)] = values

    report = {
        'status': 'PASS_INDEPENDENT_V17_SOURCE_INPUT_AND_METHOD_REVIEW_BEFORE_EXECUTION',
        'all_required_source_controls_pass': True,
        'source_freeze_sha256': sha(freeze_path),
        'frozen_paths_verified': len(freeze['files']),
        'review_script_sha256': sha(Path(__file__)),
        'reviewed_source_hashes': {str(EXPERIMENT / name): expected for name, expected in SOURCE_HASHES.items()},
        'reviewed_source_hashes_protocol_final': sha(protocol_path),
        'reviewed_protocol_draft_sha256': DRAFT_PROTOCOL_SHA,
        'protocol_change_after_review_only_status_and_review_complete_flag': True,
        'method_review_pins': protocol['independent_review_files'],
        'input_receipt_sha256': INPUT_RECEIPT_SHA,
        'input_preparation_source_change_only_context_freeze_pin_exact_reconstruction': True,
        'source_AST_parse_files': 5,
        'all148_input_designs_and1776_record_mappings_verified': True,
        'controls_reviewed': [
            'Full original-level original-position stereo metrics, every sample from zero to common EOF; startup/events/tails/floors/signed zeros retained',
            'Six fresh-process jobs per role; per-input fresh instance and lexical order; every full repeat/prefix/RIGHT invariant checked',
            'Native H0 and actual H0 full1776-record parity/controls before reference',
            'Exact normal signed power2 Float/cell certificate; unchanged pinned V12 underflow fallback; globally consistent alternatives; synthetic controls separately gated',
            'Minimal stereo FIRST-sample/poststep-zero-RIGHT scalar scope, distinct zeroLEFT floor diagnostics and uncorrected public proxies',
            'Actual event-cut <=64 chunks; pre-step uncertainty never certifies hot; strictly-prior-hot retention checked through pulse chunk end and EOF',
            'Headroom/observed quiet/full prefix/RIGHT/repeat and combined+LEFT onset0 gates; failed rows remain explicitly ineligible',
            'Age minus1 anchor, predecessor-inclusive32/64/128 increments and exact fixed cross-host-block tables; RNE tie caveat and no private graph inference',
            'Raw RESULTS immutable before optional charts; all partial/failed artifacts preserved',
            'Freeze-bound independent PASS and per-stage Root receipts; optional archived failed H1 disabled unless separate explicit Root binding; no compile or new variant'],
        'pulse_clock_metadata_from_frozen_input_timeline': clocks,
        'no_remaining_source_blocker_found': True,
        'no_synthetic_math_DSP_model_build_plugin_native_or_output_decode_performed': True,
        'only_source_input_hash_and_integer_timeline_metadata_checks': True,
        'no_production_Git_UI_device_or_storage_helper_action': True,
        'limitations': 'Source/method pass only. Public first-output proxy is not a private coefficient/state/node; scalar/topology/retention support remains conditional. No full sonic identity or promoted candidate. Optional H1 unexecuted and not rescued from broad rejection.',
        'authorization': 'None. Root must issue a freeze/review-bound synthetic GO, then authorize later stages separately after required receipts.'}
    with destination.open('x') as stream:
        stream.write(json.dumps(report, indent=2, allow_nan=False) + '\n')
    print(json.dumps({'receipt': str(destination), 'sha256': sha(destination),
                      'freeze_sha256': sha(freeze_path), 'verified_frozen_paths': len(freeze['files'])}))


if __name__ == '__main__':
    main()
