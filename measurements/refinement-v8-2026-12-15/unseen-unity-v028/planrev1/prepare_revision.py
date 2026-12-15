#!/usr/bin/env python3
"""Add a pre-binding long-zero plan revision; never change inputs or old plans."""
from copy import deepcopy
from datetime import datetime, timezone
import difflib
import hashlib
import json
import math
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
ORIGINAL_SHA = '3ac8d387f2bec2a18f81b8034f7b76e5b3386991f41ca5b6d641b491cba0119a'
RATES = [44100, 48000, 96000]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def dump_new(path, value):
    with path.open('x') as stream:
        stream.write(json.dumps(value, indent=2, allow_nan=False) + '\n')


def check_original():
    assert sha(BASE / 'INPUTS-PLANS-FROZEN.json') == ORIGINAL_SHA
    frozen = read(BASE / 'INPUTS-PLANS-FROZEN.json')
    for path, digest in frozen['files'].items():
        assert sha(path) == digest, path
    for path, target in frozen['bus_input_symlinks'].items():
        assert os.readlink(path) == target
    assert not any((BASE / name).exists() for name in
                   ['renders', 'native208-build', 'ARTIFACT-LOCK.json', 'DRIVER-FROZEN-BEFORE.json'])
    return frozen


def main():
    original_freeze = check_original()
    assert not (HERE / 'FROZEN-PLANREV1.json').exists()
    original_declaration = read(BASE / 'DECLARATION.json')
    revised_declaration = deepcopy(original_declaration)
    changes, selected, patches, intervals = [], {}, [], {}
    for rate in RATES:
        old_frames = original_declaration['event_frames'][str(rate)]
        new_frames = old_frames.copy()
        new_frames[7] = round(2.347 * rate) + 29
        new_frames[8] = round(2.619 * rate) + 31
        assert new_frames[:7] == old_frames[:7]
        assert old_frames[7] == round(2.041 * rate) + 29
        assert old_frames[8] == round(2.519 * rate) + 31
        assert all(a < b for a,b in zip(new_frames,new_frames[1:]))
        assert new_frames[-1] < original_declaration['frames_by_rate'][str(rate)]
        revised_declaration['event_frames'][str(rate)] = new_frames
        frames = new_frames[7] - new_frames[6]
        duration = frames / rate
        # A nominal ideal 10ms one-pole, starting at the maximum8dB Color gain.
        # This is an algebraic opportunity, not DSP or guard execution evidence.
        nominal_gain_bound = 8 * math.exp(-duration / .010)
        nominal_amplitude_delta = math.expm1(math.log(10) * nominal_gain_bound / 40)
        assert nominal_amplitude_delta < 2**-53
        intervals[rate] = {
            'Color0_frame': new_frames[6], 'positive_Color_frame': new_frames[7],
            'frames': frames, 'seconds': duration,
            'last_event_frame': new_frames[8],
            'nominal_tau_seconds': .010, 'conservative_initial_gain_bound_db': 8,
            'nominal_ideal_gain_bound_after_zero_db': nominal_gain_bound,
            'nominal_RBJ_amplitude_distance_from1_bound': nominal_amplitude_delta,
            'double_half_ulp_above1': 2**-53,
            'interpretation': 'Ideal decay bound falls well inside the nearest-double interval around1. Actual control/filter state, coefficient identity and guard execution remain to be measured.'}
        for suite in ['main','odd']:
            for role in ['reference','fatstack']:
                name = f'plan-{suite}-{role}-{rate}.json'
                previous_path, path = BASE / name, HERE / name
                original = read(previous_path)
                revised = deepcopy(original)
                combined = [case for case in revised['cases'] if case['name'] == 'combined_events']
                assert len(combined) == 1
                events = combined[0]['events']
                assert len(events) == 9 and [event['frame'] for event in events] == old_frames
                events[7]['frame'], events[8]['frame'] = new_frames[7], new_frames[8]
                restored = deepcopy(revised)
                restored_events = [case for case in restored['cases'] if case['name'] == 'combined_events'][0]['events']
                restored_events[7]['frame'], restored_events[8]['frame'] = old_frames[7], old_frames[8]
                assert restored == original
                dump_new(path,revised)
                patches.append(''.join(difflib.unified_diff(
                    previous_path.read_text().splitlines(keepends=True), path.read_text().splitlines(keepends=True),
                    fromfile=str(previous_path.relative_to(BASE)), tofile=str(path.relative_to(BASE)))))
                key = f'{suite}/{role}/{rate}'
                selected[key] = {'path':str(path.relative_to(BASE)), 'sha256':sha(path),
                                 'superseded_original_path':name, 'original_sha256':sha(previous_path)}
                changes.append({'plan':str(path.relative_to(BASE)), 'rate':rate,
                                'changed_event_frames_only':[{'one_based_event':8,'old':old_frames[7],'new':new_frames[7]},
                                                             {'one_based_event':9,'old':old_frames[8],'new':new_frames[8]}]})
    revised_declaration.update({
        'status':'PLANREV1_INPUTS_UNCHANGED_STOP_FOR_REVIEW_BEFORE_CANDIDATE_BIND_OR_DSP',
        'plan_revision':1, 'original_input_plan_freeze_sha256':ORIGINAL_SHA,
        'required_plan_selector':'PLAN-SELECTOR-REV1.json',
        'original_declaration_preserved':True,
        'revised_event8_seconds_formula':'round(2.347*rate)+29',
        'revised_event9_seconds_formula':'round(2.619*rate)+31',
        'zero_Color_intervals':intervals,
        'state_tail_goal':'Allow about554ms of active zero-Color controls before a later positive-Color return. Algebra motivates the window; no claim native unity guard fires. Reference persistent state is measured without resets or forced endpoints.',
        'superseded_timing_descriptions':['Original DECLARATION.json event_frames','Original prepare.py event_frames()',
                                         'Original INPUT-DETAILS.json bus.Color0_then_positive positive-event time only'],
        'all_inputs_event_values_initial_parameters_gates_counts_unchanged':True})
    assert revised_declaration['gates'] == original_declaration['gates']
    assert revised_declaration['event_values'] == original_declaration['event_values']
    assert revised_declaration['cases'] == original_declaration['cases']
    dump_new(HERE/'DECLARATION-REV1.json',revised_declaration)
    jobs = []
    for rate in RATES:
        for suite,block in [('main',128),('odd',63),('odd',65)]:
            jobs.append({'rate':rate,'suite':suite,'block':block,
                         'input':f'input-{rate}' if suite=='main' else f'input-bus-{rate}',
                         'reference_plan':selected[f'{suite}/reference/{rate}']['path'],
                         'fatstack_and_native_plan':selected[f'{suite}/fatstack/{rate}']['path']})
    dump_new(BASE/'PLAN-SELECTOR-REV1.json',{
        'status':'ACTIVE_SELECTION_FOR_LATER_BINDING_AND_ALL_ROLES_ONLY_AFTER_REVIEW',
        'selected_revision':1,'revision_lock':'planrev1/FROZEN-PLANREV1.json',
        'original_input_plan_freeze_sha256':ORIGINAL_SHA,
        'original_root_plans':'Preserved unrendered provenance only; do not select them for native or actual outputs.',
        'selected_declaration':'planrev1/DECLARATION-REV1.json',
        'selected_plans':selected,'jobs':jobs,
        'required_driver_rule':'Read these selected paths for every rate, suite and role. Never reconstruct event times from original prepare.py/DECLARATION.json or glob root plan files. Native and all own roles use fatstack_and_native_plan; reference uses reference_plan.',
        'inputs':'All12 original input files and3 odd bus symlinks unchanged, pinned by original freeze.',
        'conditions_per_role':102,'main':96,'reused_odd':6,
        'no_candidate_native_driver_or_output_binding_yet':True})
    dump_new(HERE/'CHRONOLOGY.json',{
        'prepared_utc':datetime.now(timezone.utc).isoformat(),
        'ordered_events':['Original12inputfiles and12plans frozen3ac8d387… before any candidate/source/output binding.',
                          'Independent input-only review verified original32hashes,12inputs,102conditions and17Gain mappings.',
                          'Review noted about248ms Color0 interval might not reach literal double unity coefficients.',
                          'Parent authorized additive planrev1 before binding: event8time2.041→2.347s and event9time2.519→2.619s, same frame offsets29/31.',
                          'This revision preserves every original file and uses separate planrev1 paths with explicit selector.',
                          'New plans, declaration, selector, algebraic goal and chronology frozen before candidate/native binding or any render.'],
        'original_plans_remain_unrendered':True,
        'no_input_event_value_initial_parameter_scoring_or_gate_change':True,
        'persistent_reference_state':'Measured through the same sequence; no resets or forced settled behavior at events.',
        'changes':changes})
    with (HERE/'plan-frame-changes.patch').open('x') as stream:
        stream.write(''.join(patches))
    paths=[Path(__file__),HERE/'DECLARATION-REV1.json',HERE/'CHRONOLOGY.json',
           HERE/'plan-frame-changes.patch',BASE/'PLAN-SELECTOR-REV1.json']
    paths+=sorted(HERE.glob('plan-*.json'))
    files={str(path):sha(path) for path in paths}
    files.update(original_freeze['files'])
    files[str(BASE/'INPUTS-PLANS-FROZEN.json')]=ORIGINAL_SHA
    check_original()
    dump_new(HERE/'FROZEN-PLANREV1.json',{
        'status':'ADDITIVE_LONG_ZERO_PLANS_FROZEN_BEFORE_ANY_CANDIDATE_NATIVE_BINDING_OR_AUDIO',
        'plan_revision':1,'original_freeze_sha256':ORIGINAL_SHA,
        'selector':'PLAN-SELECTOR-REV1.json','selector_sha256':sha(BASE/'PLAN-SELECTOR-REV1.json'),
        'selected_plan_count':12,'conditions_per_role':102,
        'all_original_inputs_plans_source_and_gates_unchanged':True,
        'original_plans_unrendered':True,'no_candidate_guard_or_reference_state_claim':True,
        'files':files,'bus_input_symlinks':original_freeze['bus_input_symlinks']})
    print(json.dumps({'planrev1_freeze_sha256':sha(HERE/'FROZEN-PLANREV1.json'),
                      'selector_sha256':sha(BASE/'PLAN-SELECTOR-REV1.json'),
                      'selected_plans':len(selected),'conditions_per_role':102,'zero_Color_intervals':intervals},indent=2))


if __name__=='__main__':
    main()
