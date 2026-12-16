#!/usr/bin/env python3
"""Freeze unchanged legacy source/operands and observer only; no model import."""
import ast
import hashlib
import json
from pathlib import Path
import shutil
import sys
sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
BASE = OUT.parents[2]
OLD = BASE / 'measurements/refinement-v12-2026-12-16/color-state-law'
CANONICAL = Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
V16 = OUT.parent
PYTHON = Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python')


def read(path): return json.loads(Path(path).read_text())
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def create(name, value):
    with (OUT / name).open('x') as stream:
        json.dump(value, stream, indent=2, allow_nan=False); stream.write('\n')


def prepare():
    assert not (OUT / 'FROZEN-BEFORE-REPLAY.json').exists()
    assert not (OUT / 'RESULTS.json').exists() and not (OUT / 'ROOT-REVIEW.json').exists()
    assert not (OUT / 'FP-ENVIRONMENT.json').exists()
    old_pins = read(OLD / 'FROZEN-BEFORE-CONTROLS.json')['files']
    for name in ['finite_controls.py', 'DECLARATION.json', 'LICENSE', 'THIRD_PARTY_NOTICES.txt']:
        path = OLD / name; assert sha(path) == old_pins[str(path)]
    assert sha(OLD / 'CONTROL-RESULTS.json') == '5463005acf123880b62dade9ecb9ad31e2bc6ec021c3fb24153418a0ad97401b'
    arithmetic = OUT / 'arithmetic'; arithmetic.mkdir()
    shutil.copy2(OLD / 'finite_controls.py', arithmetic / 'finite_controls.py')
    for name in ['LICENSE', 'THIRD_PARTY_NOTICES.txt']: shutil.copy2(OLD / name, OUT / name)
    histories = read(OLD / 'DECLARATION.json')['histories']; assert len(histories) == 11
    create('REPLAY-DECLARATION.json', dict(status='UNCHANGED_OLD_GRAPH_SAFETY_EQUIVALENCE_OBSERVER_ONLY',
        old_declaration=str(OLD / 'DECLARATION.json'), old_results=str(OLD / 'CONTROL-RESULTS.json'),
        old_positive_controls=str(OLD / 'POSITIVE-CONTROLS.json'), old_graph='double_target_minus_float_current',
        histories=histories, no_new_graph_or_H0_replay=True,
        unchanged_program='Original copied CoefficientProgram.sample and simulate execute every update; subclass calls super exactly once then observes. No target/control/order/precision binding changes.',
        required_equivalence='ALL11complete inspection/result/skip objects equal original result, with every Float-valued Python number compared as binary64 words. Positive-control object identical too.',
        safety='Observe exact Fraction Jury margins and finiteness at every evaluated sample; retain every failed state. For original fixed-state skip, independently require exact target/P/D/current/last-emission word proof, record margins and count every skipped safe/unsafe frame.',
        skip_control_scope='Unchanged original simulate calls stationary only at fixed control states and stops before original public events,activation andinspection; no boundary/skip change.',
        public_RNE_guard='Darwin fegetround==FE_TONEAREST0 before importing/initializing helper or model math; no environment mutation.',
        no_safety_claim_without_full_legacy_word_equivalence=True,
        no_audio_fit_build_scalar_variants_or_runtime_change=True))
    for path in OUT.rglob('*.py'): ast.parse(path.read_text(), filename=str(path))
    files = {str(path): sha(path) for path in sorted(OUT.rglob('*')) if path.is_file()}
    dependencies = [OLD / name for name in ['finite_controls.py', 'DECLARATION.json', 'CONTROL-RESULTS.json',
        'POSITIVE-CONTROLS.json', 'FROZEN-BEFORE-CONTROLS.json']]
    dependencies += [CANONICAL / 'plugins/Fatstack/src/Fatstack.cpp',
        V16 / 'current-corrector-runtime/current-corrector/model.cpp',
        V16 / 'current-corrector-runtime/SOURCE-DIFF.patch',
        V16 / 'current-corrector-review/SOURCE-RECEIPT.json',
        V16 / 'color-raw-six/BASELINE-PREDICTIONS.json',
        V16 / 'color-raw-six/POSITIVE-CONTROLS.json',
        Path('/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/fenv.h'),
        PYTHON, PYTHON.resolve()]
    for path in dependencies: files[str(path)] = sha(path)
    create('FROZEN-BEFORE-REPLAY.json', dict(files=files, histories=11, new_graphs=0,
        copied_helper_unchanged=sha(arithmetic / 'finite_controls.py') == sha(OLD / 'finite_controls.py'),
        source_AST_checked_without_execution=True, no_scalar_control_coefficient_audio_or_build_execution=True,
        Root_GO_required='ROOT-REVIEW.json binds frozen_before_sha256 and unchanged_current_corrector_safety_replay_only_allowed=true.'))
    print(sha(OUT / 'FROZEN-BEFORE-REPLAY.json'))


if __name__ == '__main__':
    assert sys.argv[1:] == ['prepare']; prepare()
