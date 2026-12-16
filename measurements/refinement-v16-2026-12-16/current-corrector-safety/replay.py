#!/usr/bin/env python3
"""Observe unchanged V12 current-corrector; no new coefficient/control graph."""
import argparse
import ctypes
from fractions import Fraction
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import struct
import sys
sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
GRAPH = 'double_target_minus_float_current'


def read(path): return json.loads(Path(path).read_text())
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def words64(values): return [struct.pack('<d', value).hex() for value in values]
def rational(value): return dict(numerator=value.numerator, denominator=value.denominator)
def create(name, value):
    with (OUT / name).open('x') as stream:
        json.dump(value, stream, indent=2, allow_nan=False); stream.write('\n')
def verify(files):
    for path, digest in files.items(): assert sha(path) == digest, path
def rounding():
    process = ctypes.CDLL(None); function = process.fegetround
    function.argtypes = []; function.restype = ctypes.c_int
    return int(function())


def encode(p, value):
    if isinstance(value, Fraction): return rational(value)
    if isinstance(value, float):
        result = dict(value_repr=repr(value), double_word=struct.pack('<d', value).hex())
        try: result['Float_word_after_rounding'] = p.bits(value)
        except Exception as error: result['Float_conversion_error'] = repr(error)
        return result
    if isinstance(value, dict): return {k: encode(p, v) for k, v in value.items()}
    if isinstance(value, (list, tuple)): return [encode(p, v) for v in value]
    return value


def differences(a, b, path='root'):
    if isinstance(a, dict) and isinstance(b, dict):
        if set(a) != set(b): return [dict(path=path, mismatch='keys', new=list(a), old=list(b))]
        return [row for key in a for row in differences(a[key], b[key], path+'.'+key)]
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        if len(a) != len(b): return [dict(path=path, mismatch='length', new=len(a), old=len(b))]
        return [row for j, (x, y) in enumerate(zip(a, b)) for row in differences(x, y, path+f'[{j}]')]
    if isinstance(a, float) and isinstance(b, float):
        return [] if words64([a]) == words64([b]) else [dict(path=path, mismatch='Double_words', new=words64([a]), old=words64([b]))]
    return [] if type(a) is type(b) and a == b else [dict(path=path, mismatch='value_or_type', new=repr(a), old=repr(b))]


def run():
    frozen = read(OUT / 'FROZEN-BEFORE-REPLAY.json'); verify(frozen['files'])
    go = read(OUT / 'ROOT-REVIEW.json')
    assert go['frozen_before_sha256'] == sha(OUT / 'FROZEN-BEFORE-REPLAY.json')
    assert go['unchanged_current_corrector_safety_replay_only_allowed'] is True
    assert not (OUT / 'RESULTS.json').exists()
    mode = rounding()
    create('FP-ENVIRONMENT.json', dict(public_API='fegetround', platform=sys.platform,
        Darwin_FE_TONEAREST=0, observed=mode, environment_unchanged=True,
        before_helper_import_or_model_math=True))
    assert sys.platform == 'darwin' and mode == 0
    spec = importlib.util.spec_from_file_location('unchanged_legacy_V12_controls', OUT / 'arithmetic/finite_controls.py')
    p = importlib.util.module_from_spec(spec); spec.loader.exec_module(p)
    p.initialize_standard_math_only()
    declaration = read(OUT / 'REPLAY-DECLARATION.json')
    old_declaration = read(declaration['old_declaration'])
    old_results = read(declaration['old_results'])
    expected = {r['history']: r for r in old_results['results'] if r['graph'] == GRAPH}
    assert len(expected) == len(old_declaration['histories']) == 11
    positive = p.positive_controls(old_declaration)
    old_positive = read(declaration['old_positive_controls'])
    positive_diff = differences(positive, old_positive)
    create('POSITIVE-CONTROLS.json', dict(checks=positive,
        all_original_positive_objects_word_exact=not positive_diff, differences=positive_diff))
    assert positive['all_pass'] and not positive_diff, 'Original public-math positive controls must match before replay.'
    Original = p.CoefficientProgram
    observers = []; current_history = None

    class ObservedLegacyProgram(Original):
        def __init__(self, graph):
            assert graph == GRAPH
            super().__init__(graph)
            self.history = current_history
            self.safety = dict(history=current_history, evaluated_frames=0, unsafe_evaluated_frames=0,
                nonfinite_frames=0, first_unsafe_frame=None, failures=[])
            self.minimum = [None, None, None]; self.proofs = {}; self.last_frame = None; self.last_used = None
            self.last_controls = None
            observers.append(self)

        def state(self):
            return dict(current=self.current, intended=self.intended, previous=self.previous, delta=self.delta)

        def sample(self, rate, hz, gain, frame, first_activation):
            before = self.state()
            self.last_controls = dict(rate=rate, hz=hz, gain=gain, frame=frame, first_activation=first_activation)
            try:
                used = super().sample(rate, hz, gain, frame, first_activation)
                self.last_frame, self.last_used = frame, used
                self.safety['evaluated_frames'] += 1
                all_finite = all(math.isfinite(v) for v in (*used, *self.current, *self.intended, *self.previous, *self.delta))
                if not all_finite: self.safety['nonfinite_frames'] += 1
                assert all_finite, 'No nonfinite-state substitution.'
                a1, a2 = Fraction(used[3]), Fraction(used[4])
                margins = (1+a1+a2, 1-a1+a2, 1-abs(a2))
                for j, margin in enumerate(margins):
                    self.minimum[j] = margin if self.minimum[j] is None else min(self.minimum[j], margin)
                if min(margins) <= 0:
                    self.safety['unsafe_evaluated_frames'] += 1
                    if self.safety['first_unsafe_frame'] is None: self.safety['first_unsafe_frame'] = frame
                    self.safety['failures'].append(dict(frame=frame, margins=[rational(v) for v in margins],
                        context=encode(p, dict(rate=rate, hz=hz, gain=gain, used=used,
                                              before=before, after=self.state()))))
                return used
            except Exception as error:
                create('MID-HISTORY-FAILURE.json', dict(error=repr(error), history=self.history, frame=frame,
                    context=encode(p, dict(rate=rate, hz=hz, gain=gain, before=before, after=self.state(),
                                           safety=self.safety)), original_graph_unchanged=True))
                raise

        def stationary(self, exact_target):
            answer = super().stationary(exact_target)
            if answer:
                # Observe/prove the exact legacy skip. Never replace its recurrence.
                next_delta = tuple((t-c)/32 for t, c in zip(exact_target, self.current))
                proof = (words64(self.intended) == words64(exact_target)
                    and words64(self.previous) == words64(exact_target)
                    and words64(self.delta) == words64(next_delta)
                    and all(p.bits(p.f32(c+d)) == p.bits(c) for c, d in zip(self.current, self.delta))
                    and [p.bits(v) for v in self.last_used] == [p.bits(v) for v in self.current])
                assert proof, 'Legacy numerical stationary result failed explicit word proof; no skip claim.'
                a1, a2 = Fraction(self.current[3]), Fraction(self.current[4])
                margins = (1+a1+a2, 1-a1+a2, 1-abs(a2))
                self.proofs[self.last_frame] = dict(
                    current_words=[p.bits(v) for v in self.current],
                    target_words=words64(exact_target), delta_words=words64(self.delta),
                    exact_Jury_margins=[rational(v) for v in margins], safe=min(margins) > 0,
                    proof='Original controls fixed by unchanged simulate; T/P/D/current exact word fixedpoint, same emitted Float words, same global32 recomputation. Stops at unchanged original boundaries.')
            return answer

    p.CoefficientProgram = ObservedLegacyProgram
    replays = []; comparisons = []; safety = []
    try:
        for history in old_declaration['histories']:
            current_history = history['name']
            replay = p.simulate(history, GRAPH)  # UNCHANGED original simulate and parent sample.
            assert len(observers) == len(replays)+1
            observer = observers[-1]
            diff = differences(replay, expected[current_history])
            comparisons.append(dict(history=current_history, every_inspection_and_skip_object_word_exact=not diff,
                                    differences=diff))
            replays.append(replay)
            summary = observer.safety
            summary['minimum_Jury_margins_exact'] = [rational(v) for v in observer.minimum]
            summary['proved_fixed_skips'] = []
            skipped = unsafe_skipped = 0
            for interval in replay['exact_fixed_state_skips']:
                proof = observer.proofs[interval['begin']-1]
                count = interval['end']-interval['begin']; skipped += count
                if not proof['safe']: unsafe_skipped += count
                summary['proved_fixed_skips'].append(dict(**interval, proof=proof))
            summary.update(skipped_fixed_frames=skipped, unsafe_fixed_skipped_frames=unsafe_skipped,
                all_evaluated_and_fixed_skipped_frames_finite_and_Jury_stable=
                    summary['nonfinite_frames'] == 0 and summary['unsafe_evaluated_frames'] == 0 and unsafe_skipped == 0)
            assert summary['evaluated_frames']+skipped == history['inspect_frames'][-1]+1
            safety.append(summary)
        verify(frozen['files'])
        final_mode = rounding(); assert final_mode == 0
        equivalence = all(r['every_inspection_and_skip_object_word_exact'] for r in comparisons)
        all_safe = all(r['all_evaluated_and_fixed_skipped_frames_finite_and_Jury_stable'] for r in safety)
        create('RESULTS.json', dict(status='UNCHANGED_LEGACY_CURRENT_CORRECTOR_SAFETY_REPLAY_COMPLETE',
            freeze_sha256=sha(OUT / 'FROZEN-BEFORE-REPLAY.json'), root_review_sha256=sha(OUT / 'ROOT-REVIEW.json'),
            all11_original_inspection_and_skip_objects_word_exact=equivalence,
            all11_trajectories_finite_and_Jury_stable=all_safe, safety_claim_requires_legacy_equivalence=equivalence,
            eligibility_for_further_consideration=equivalence and all_safe,
            comparisons=comparisons, replay_results=replays, safety=safety,
            final_public_RNE_code=final_mode, old_exact_C1_failures_unchanged=True,
            no_H0_replay_or_new_graph_or_fit=True, no_audio_build_or_actual_sonic_improvement_claim=True))
        print('Legacy word equivalence:', equivalence, 'All trajectories safe:', all_safe, flush=True)
    except Exception as error:
        create('EXECUTION-FAILURE.json', dict(error=repr(error), replay_results=replays,
            comparisons=comparisons, completed_safety=safety,
            pending_history_context=encode(p, dict(history=current_history,
                controls=observers[-1].last_controls, state=observers[-1].state(),
                safety=observers[-1].safety, minima=observers[-1].minimum,
                fixed_proofs=observers[-1].proofs)) if observers else None,
            original_program_and_all_outputs_preserved=True, no_rescue_variant=True))
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('stage', choices=['run'])
    parser.parse_args(); run()
