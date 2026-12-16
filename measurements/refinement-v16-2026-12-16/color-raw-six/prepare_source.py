#!/usr/bin/env python3
"""Source/metadata snapshot only. No numerical helper import or model output."""
import ast
import hashlib
import json
from pathlib import Path
import shutil
import sys
sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
BASE = OUT.parents[2]
PRIOR = BASE / 'measurements/refinement-v12-2026-12-16/color-state-law'
CANONICAL = Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
NATIVE = BASE / 'measurements/refinement-v9-2026-12-15/gain-parameter-candidate/native209-build'
PYTHON = Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python')
RAW_SHA = '094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b'


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path): return json.loads(Path(path).read_text())
def create(name, value):
    with (OUT / name).open('x') as stream:
        json.dump(value, stream, indent=2, allow_nan=False); stream.write('\n')


def prepare():
    assert not (OUT / 'EXECUTION-DECLARATION.json').exists()
    assert not (OUT / 'SCALAR-RESULTS.json').exists()
    assert sha(CANONICAL / 'plugins/Fatstack/src/Fatstack.cpp') == RAW_SHA
    old_pins = read(PRIOR / 'FROZEN-BEFORE-CONTROLS.json')['files']
    # Only immutable reused helper/operand/license files are copied. Live
    # worktree documentation has advanced since V12 and is pinned currently
    # by this new freeze rather than falsely asserted unchanged since V12.
    for name in ['finite_controls.py', 'DECLARATION.json', 'LICENSE', 'THIRD_PARTY_NOTICES.txt']:
        path = PRIOR / name; assert sha(path) == old_pins[str(path)], str(path)
    arithmetic = OUT / 'arithmetic'; arithmetic.mkdir()
    shutil.copy2(PRIOR / 'finite_controls.py', arithmetic / 'finite_controls.py')
    for name in ['LICENSE', 'THIRD_PARTY_NOTICES.txt']:
        shutil.copy2(PRIOR / name, OUT / name)
    old = read(PRIOR / 'DECLARATION.json')
    assert len(old['histories']) == 11
    anchors = {h['name']: 480000 for h in old['histories'] if 'observed_C1' in h}
    assert len(anchors) == 4
    for history in old['histories']:
        assert history['inspect_frames'] == sorted(set(history['inspect_frames']))
        if history['name'] in anchors: assert anchors[history['name']] in history['inspect_frames']
    create('EXECUTION-DECLARATION.json', dict(
        status='ONE_RAW_SIX_IMPLEMENTATION_SOURCE_ONLY_ROOT_GO_REQUIRED', new_graphs=1,
        mandatory_baseline='current209 Double start/end absolute interpolation with DoubleFMA; projectedFloat coefficient words are a source diagnostic, not actual audio/private registers.',
        shared_request_decode='PublicnormalizedRN32 -> desktop/native FloatFMAplainPercent -> SDK Floatnormalizedroundtrip -> canonical209value(2)FloatFMAplainPercent -> Double*.01/clamp -> targetFloatfrequency/gain.',
        baseline_source_order=['resetDouble5identity', 'Floatcontrolsupdatefirst',
            'globalphase0start=end,end=canonicaltarget', 'first_raw_activationoverridesBOTHstart/end',
            'emitDoubleFMA(phase/32,end-start,start)'],
        candidate_raw_order=['b0', 'b1', 'b2', 'a0', 'a1', 'a2'],
        candidate_target='CanonicalDoubleprefix plus explicitb0/b2numeratorFMA, no pre-current normalization.',
        candidate_state='Float6current,Double6target/previous/delta;D=(T-P)/32 atglobalphase0;firstrawsnap;emitbeforeFloat(DoubleC+D).',
        candidate_emission='Exactly RN32(Double(raw_i)/Double(raw_a0)),five coordinates. No reciprocal/order/precision variant.',
        target_prefix_positive_control='Normalize rawDoubletarget with CANONICALDouble reciprocal*products BEFOREFloat and require exact canonical savedDoubletarget words. This control intentionally differs from candidatepostcurrentDoubledivide.',
        original_control_declaration=old, histories=old['histories'], direct_anchor_frames=anchors,
        anchor_policy='Fourdirectb0+conditionalvector comparisons use the old5-second probe frame480000 only;240000andallotherdeclaredinspections retained, neverselectedbyerror.',
        partial_eligibility=['All4directC1b0orderedFloatworderrors<=same-portcurrent209baselineerrors.',
            'Atleast1C1strict improvement OR newC25structuralhistorycapability at the fixedoldheldpairs; structuralbranch is NOT measuredsonicimprovement.',
            'One/fourloopb0walk<=baselinewalk relativeobservedzero;candidatezero required ifbaselinezero.',
            'Allunskippedemittedandstoredstatesfinite,rawa0nonzero,exactrationalJurymarginsstrictpositive;fixedskipsproved.'],
        structural_C25_held_pairs={44100: {'cold_frame': 110250, 'silent8_frame': 463050},
            48000: {'cold_frame': 120000, 'silent8_frame': 504000},
            96000: {'cold_frame': 240000, 'silent8_frame': 1008000}},
        structural_capability_definition='Atleastone fixed2.5second-after-activation pair has identical baseline emittedDouble words but different candidate emittedFloat vectors. Everypairretained; no measuredC25vector or sonicaccuracyclaim.',
        eligibility_chronology='Amended before anyscalar/modeloutput and beforefreeze, onRootexplicit lowColor steering; earlierdraftbytes/hashes retained.',
        exact_flags_separate=['All4directb0exact', 'ConditionalcoldC1all5exact', 'ObservedzeroC1loopwalkexact'],
        failed_exact_flags_never_reclassified=True,
        safety='Exact Fraction N0/D0/Jury for emitted baselineDouble and candidateFloat values at every evaluatedframe;allfailuresretained. Minimaandcounts include provedfixedskipstates.',
        skipping='Separate independent baseline/candidate passes;eachgraph may skip only its own exactcontrolsandstatefixedpoint. Baseline32phaseFMAemitterbitcheck;candidateP=T,D0,Cfixed;stopbeforeeveryevent,activation,inspection.',
        no_audio_fit_build_grid_reference_or_production_change=True))
    for path in [OUT / 'scalar.py', OUT / 'prepare_source.py', arithmetic / 'finite_controls.py']:
        ast.parse(path.read_text(), filename=str(path))
    create('SOURCE-PREPARATION.json', dict(source_syntax_AST_valid=True,
        copied_helper_sha256=sha(arithmetic / 'finite_controls.py'),
        original_helper_sha256=sha(PRIOR / 'finite_controls.py'),
        helper_unchanged=sha(arithmetic / 'finite_controls.py') == sha(PRIOR / 'finite_controls.py'),
        no_numerical_module_import_or_execution=True))


def freeze():
    assert not (OUT / 'FROZEN-BEFORE-CONTROLS.json').exists()
    assert not (OUT / 'ROOT-REVIEW.json').exists() and not (OUT / 'SCALAR-RESULTS.json').exists()
    assert not (OUT / 'POSITIVE-CONTROLS.json').exists() and not (OUT / 'BASELINE-PREDICTIONS.json').exists()
    assert not (OUT / 'FP-ENVIRONMENT.json').exists()
    for path in OUT.rglob('*.py'):
        ast.parse(path.read_text(), filename=str(path))
    files = {str(p): sha(p) for p in sorted(OUT.rglob('*')) if p.is_file()}
    for path in [CANONICAL / 'plugins/Fatstack/src/Fatstack.cpp',
        CANONICAL / 'plugins/Fatstack/src/FastApproxMath.h', CANONICAL / 'desktop/PluginProcessor.cpp',
        CANONICAL / 'docs/REFERENCE-MATCHING-POLICY.md', CANONICAL / 'LICENSE',
        NATIVE / 'bridge.cpp', NATIVE / 'framework/mpc_plugin.h',
        Path('/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/fenv.h'),
        PRIOR / 'finite_controls.py', PRIOR / 'DECLARATION.json', PRIOR / 'POSITIVE-CONTROLS.json',
        PRIOR / 'CONTROL-RESULTS.json', PRIOR / 'FROZEN-BEFORE-CONTROLS.json',
        PYTHON, PYTHON.resolve()]:
        files[str(path)] = sha(path)
    create('FROZEN-BEFORE-CONTROLS.json', dict(files=files, graphs=1, histories=11,
        canonical_raw209_sha256=RAW_SHA, arithmetic_helper_unchanged=True,
        no_scalar_control_coefficient_audio_build_or_render_output_yet=True,
        public_RNE_check_before_model_math='Darwin public fegetround must equal FE_TONEAREST=0; recorded without altering environment.',
        final_source_AST_checked_without_module_execution=True,
        root_review_required='ROOT-REVIEW.json must bind frozen_before_sha256 and one_raw_six_and_current209_baseline_scalar_only_allowed=true.',
        all_original_proposal_files_preserved=True))
    print(sha(OUT / 'FROZEN-BEFORE-CONTROLS.json'))


if __name__ == '__main__':
    assert len(sys.argv) == 2 and sys.argv[1] in ['prepare', 'freeze']
    globals()[sys.argv[1]]()
