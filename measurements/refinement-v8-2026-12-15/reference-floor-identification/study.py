#!/usr/bin/env python3
"""Silence-only floor identification, then frozen read-only mechanism checks.

Never loads a plugin/native predictor, processes DSP, writes audio or changes
the closed cohort. Nonzero checks use saved input/output words only.
"""
import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent
COHORT = OUT.parent / 'unseen-scalar-v028'
SOURCE = OUT.parent / 'scalar-candidate/project/plugins/Fatstack/src/Fatstack.cpp'
CLOSED_SHA = '78f84687d88156b7f0d44f3667a451ef40af3062b4ccaa78de77b046da95ce95'
RATES = [44100, 48000, 96000]
OWN = ['old-arm64', 'new-arm64', 'new-x86_64', 'native208']
POSITIVE_WORD = 0x219392ef
A = np.array(POSITIVE_WORD, np.uint32).view(np.float32).item()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def dump_new(path, value):
    with path.open('x') as stream:
        stream.write(json.dumps(value, indent=2, allow_nan=False) + '\n')


def write_new(path, value):
    with path.open('x') as stream:
        stream.write(value)


def load(path, rate):
    sr, data = wavfile.read(path)
    assert sr == rate and data.dtype == np.float32
    assert data.shape == (round(2.65 * rate) + 29, 2) and np.isfinite(data).all()
    return data


def check_closed():
    assert sha(COHORT / 'CHECKPOINT-MANIFEST.json') == CLOSED_SHA
    for relative, digest in read(COHORT / 'CHECKPOINT-MANIFEST.json')['files'].items():
        assert sha(COHORT / relative) == digest, relative


def same_mapping(left, right):
    assert set(left) == set(right)
    assert all(np.float32(left[key]).view(np.uint32) == np.float32(right[key]).view(np.uint32) for key in left)


def calls(count, events, block=128):
    result, offset, event = [], 0, 0
    while offset < count:
        while event < len(events) and events[event] == offset:
            event += 1
        end = offset + min(block, count - offset)
        if event < len(events):
            end = min(end, events[event])
        assert end > offset
        result.append((offset, end))
        offset = end
    return result


def bias_array(count, events):
    result = np.empty(count, np.float32)
    for index, (start, end) in enumerate(calls(count, events)):
        result[start:end] = -A if index % 2 == 0 else A
    return result


def amplitude_cell():
    def exact(word):
        value = np.array(word, np.uint32).view(np.float32).item()
        return Fraction.from_float(value)
    middle = exact(POSITIVE_WORD)
    lower, upper = (exact(POSITIVE_WORD - 1) + middle) / 2, (middle + exact(POSITIVE_WORD + 1)) / 2
    return {'observed_float32_word': hex(POSITIVE_WORD), 'observed_value': A,
            'observed_exact': {'numerator': middle.numerator, 'denominator': middle.denominator},
            'positive_rounding_cell': {
                'lower': {'numerator': lower.numerator, 'denominator': lower.denominator},
                'upper': {'numerator': upper.numerator, 'denominator': upper.denominator},
                'both_endpoints_open_RNE': True,
                'reason': 'Observed word has odd significand; ties round to adjacent even words.'},
            'identifiability': 'Silence identifies the rounded float word and this interval, not a unique unrounded internal bias or injection stage.'}


def silence():
    check_closed()
    assert not (OUT / 'SILENCE-FINDINGS.json').exists()
    rows, dependencies, static = [], {}, {}
    total_reference, total_own = 0, 0
    for rate in RATES:
        input_path = COHORT / f'input-{rate}/digital_silence.wav'
        input_audio = load(input_path, rate)
        assert np.all(input_audio.view(np.uint32) == 0)
        dependencies[str(input_path)] = sha(input_path)
        plan_path = COHORT / f'plan-main-reference-{rate}.json'
        plan = read(plan_path)
        dependencies[str(plan_path)] = sha(plan_path)
        for case in plan['cases']:
            key = Path(f'main-{rate}-b128') / case['name'] / 'digital_silence.wav'
            path = COHORT / 'renders/reference' / key
            manifest_path = path.parent / 'manifest.json'
            metadata = read(manifest_path)
            same_mapping(metadata['normalized_parameters'], case['parameters'])
            assert len(metadata['automation_events']) == len(case.get('events', []))
            for actual, expected in zip(metadata['automation_events'], case.get('events', [])):
                assert actual['frame'] == expected['frame']
                same_mapping(actual['parameters'], expected['parameters'])
            dependencies[str(path)] = sha(path)
            dependencies[str(manifest_path)] = sha(manifest_path)
            audio = load(path, rate)
            words = audio.view(np.uint32)
            events = [event['frame'] for event in case.get('events', [])]
            intervals = calls(len(audio), events)
            expected = bias_array(len(audio), events)
            assert np.array_equal(words[:,0], words[:,1])
            assert np.array_equal(audio[:,0].view(np.uint32), expected.view(np.uint32))
            transitions = np.flatnonzero(words[1:,0] != words[:-1,0]) + 1
            assert transitions.tolist() == [start for start, _ in intervals[1:]]
            full_sample = np.arange(len(audio))
            per_sample = np.where(full_sample % 2 == 0, -A, A).astype(np.float32)
            absolute64 = np.where((full_sample // 64) % 2 == 0, -A, A).astype(np.float32)
            fixed128 = np.where((full_sample // 128) % 2 == 0, -A, A).astype(np.float32)
            own = {}
            for role in OWN:
                own_path = COHORT / 'renders' / role / key
                own_audio = load(own_path, rate)
                assert np.all(own_audio.view(np.uint32) == 0)
                own[role] = {'sha256': sha(own_path), 'positive_zero_words': int(own_audio.size)}
                dependencies[str(own_path)] = sha(own_path)
                total_own += own_audio.size
            if not events:
                static.setdefault(rate, []).append(audio[:,0].copy())
            rows.append({'rate': rate, 'case': case['name'], 'frames': len(audio),
                         'channel_words': int(audio.size), 'reference_sha256': sha(path),
                         'raw_audio_sha256': hashlib.sha256(audio.tobytes()).hexdigest(),
                         'public_parameters': case['parameters'], 'events': events,
                         'L_equals_R_all_words': True, 'call_model_all_words_exact': True,
                         'call_count': len(intervals), 'transition_count': len(transitions),
                         'first_transition_frames': transitions[:12].tolist(),
                         'last_transition_frames': transitions[-4:].tolist(),
                         'last_call_length': intervals[-1][1] - intervals[-1][0],
                         'countermodels_mismatched_left_words': {
                             'fixed_negative': int(np.count_nonzero(audio[:,0] != np.float32(-A))),
                             'per_sample_flip': int(np.count_nonzero(audio[:,0] != per_sample)),
                             'absolute64_frame_flip': int(np.count_nonzero(audio[:,0] != absolute64)),
                             'absolute128_frame_flip': int(np.count_nonzero(audio[:,0] != fixed128))},
                         'own': own})
            total_reference += audio.size
    assert len(rows) == 24 and total_reference == 7976832 and total_own == 31907328
    for rate, arrays in static.items():
        assert len(arrays) == 7 and all(np.array_equal(arrays[0].view(np.uint32), x.view(np.uint32)) for x in arrays)
    for rate in RATES[1:]:
        count = min(len(static[RATES[0]][0]), len(static[rate][0]))
        assert np.array_equal(static[RATES[0]][0][:count].view(np.uint32), static[rate][0][:count].view(np.uint32))
    dump_new(OUT / 'SILENCE-FINDINGS.json', {
        'status': 'IDENTIFIED_USING_LITERAL_SILENCE_ONLY_BEFORE_NEW_NONZERO_ASSESSMENT',
        'recordings': 24, 'reference_words': total_reference, 'own_native_words': total_own,
        'amplitude': amplitude_cell(),
        'exact_rule': 'L[n]=R[n]=A*(-1)^(j(n)+1), where j is the zero-based actual host process call; j=0 negative.',
        'schedule': 'Each call ends at min(start+128,next automation frame,N), exactly as the frozen host. All calls including event splits and final short call share one sign and every call boundary flips.',
        'static_rule': 'A*(-1)^(floor(n/128)+1)',
        'controls': 'Seven static settings/rate have identical complete raw audio; combined events alter only host-call phase, and call rule remains exact. No observed amplitude effect of Fatness/Color/Gain or rate.',
        'channel_relation': 'Identical same sign in both channels, never opposite.',
        'chunk_relation': 'No extra per-sample or 64-frame subchunk sign flips.',
        'rate_relation': 'Static common frame prefixes are byte-identical across rates; wall-clock sign period therefore scales with rate.',
        'own_zero': 'Every corresponding oldARM/newARM/newIntel/native208 sample is literal positive zero.',
        'scope': 'Only nominal block128 with measured event-split call lengths on literal numerical zero; no proof for unrelated blocks, active signals, injection site or causal mechanism.',
        'prior_knowledge': 'The closed cohort already exposed a one-word96k quiet discrepancy. This is a post-primary mechanism investigation, not blind validation; amplitude/sign/phase here use silence only.',
        'rows': rows, 'files': dependencies})
    check_closed()
    print(json.dumps({'recordings':len(rows),'reference_words':total_reference,'own_words':total_own,
                      'silence_findings_sha256':sha(OUT/'SILENCE-FINDINGS.json')}),flush=True)


def freeze():
    check_closed()
    findings = read(OUT / 'SILENCE-FINDINGS.json')
    for path,digest in findings['files'].items():
        assert sha(path) == digest
    prediction = {
        'status':'FIXED_FROM_SILENCE_BEFORE_NONZERO_SCORING',
        'bias_sign':'Negative in zero-based host call0, positive in call1, alternating every actual call including event splits.',
        'amplitude':amplitude_cell(),
        'canonical_representative':'Use A=float32word0x219392ef as the directly observed representative; no amplitude search. The complete internal rounding cell remains unidentifiable.',
        'nonzero_scope':'All three saved main F0_C0_G0 quiet_periodic_multitone inputs and reference/newARM outputs. No new DSP audio, native call or plugin render.',
        'H0_post_rounded_float_addition':{
            'prediction':'float32(existing_new_ARM_float + signed_float32_A) at every sample, same sign in both channels per host call.',
            'assumption':'The reference differs from the existing graph only by a literal late float addition after its current output rounding.',
            'score':'Complete raw predicted-versus-reference words and RMS/max, including all newly broken baseline matches.'},
        'H1_same_final_unrounded_product_FMA':{
            'prediction':'A final operation round32(P+b) is monotone relative to round32(P): negative-call reference<=baseline; positive-call reference>=baseline, for any positive amplitude in the silence rounding cell.',
            'assumption':'Same unrounded final product P as the existing graph, and the silence-derived phase persists during active processing.',
            'score':'Count every saved quiet reference/baseline word violating the necessary signed inequality. This is a necessary constraint, not a complete numeric FMA prediction or inference of upstream P.'},
        'H2_float_input_addition':{
            'prediction':'The input boundary becomes float32(saved_input_float + signed_float32_A). If every input word is unchanged, deterministic downstream graph output remains baseline.',
            'assumption':'Bias is rounded with the original float input before the unchanged graph; no persistent internal bias/state not represented by this addition.',
            'score':'Count mutated input words; prove unchangedness for the entire silence-derived magnitude cell if its upper magnitude is below every input float rounding half-spacing. Do not rerender any changed input.'},
        'H3_silence_idle_only_emission':{
            'prediction':'No floor addition while a stereo input exceeds the known idle input boundary; quiet output remains baseline.',
            'assumption':'Floor emitted only by the input-inactive path, with no bias inside active filter arithmetic. Input activity alone does not identify downstream stage wake/bypass states, which this limited hypothesis does not model.',
            'score':'Check all saved quiet stereo input joint magnitudes exceed idle threshold; report baseline mismatch count under this input-gate-only hypothesis.'},
        'competing_mechanisms':'A double RBJ unity Color IIR without a zero-gain shortcut can accumulate roundoff near a zero crossing. Parent/startup own that separate trace. Double/internal input bias and more complex stage-specific bias are not numerically identified here.',
        'interpretation':'These are conditional, general operation hypotheses. Do not choose a sign, amplitude, stage or parameter correction to repair a known sample. Reject incompatible hypotheses without changing the model. Passing a necessary bound is not causal proof.',
        'priority':'Audible Color/automation residuals remain the main task; this study does not promote a candidate.'}
    dump_new(OUT / 'MECHANISM-PREDICTIONS.json',prediction)
    files = {str(Path(__file__)):sha(Path(__file__)),str(OUT/'SILENCE-FINDINGS.json'):sha(OUT/'SILENCE-FINDINGS.json'),
             str(OUT/'MECHANISM-PREDICTIONS.json'):sha(OUT/'MECHANISM-PREDICTIONS.json'),str(SOURCE):sha(SOURCE),
             str(COHORT/'CHECKPOINT-MANIFEST.json'):CLOSED_SHA}
    files.update(findings['files'])
    for rate in RATES:
        for path in [COHORT/f'input-{rate}/quiet_periodic_multitone.wav'] + [
            COHORT/'renders'/role/f'main-{rate}-b128/F0_C0_G0/quiet_periodic_multitone.wav' for role in ['reference','new-arm64']]:
            files[str(path)] = sha(path)
    dump_new(OUT/'FROZEN-BEFORE-NONZERO.json',{'before_new_nonzero_scoring':True,'silence_only_pattern_fixed':True,
              'prior_nonzero_failure_already_known':True,'no_fitting_correction_or_rendering':True,'files':files})
    print(json.dumps({'frozen_before_nonzero_sha256':sha(OUT/'FROZEN-BEFORE-NONZERO.json'),
                      'predictions_sha256':sha(OUT/'MECHANISM-PREDICTIONS.json')}),flush=True)


def check():
    check_closed()
    for path,digest in read(OUT/'FROZEN-BEFORE-NONZERO.json')['files'].items():
        assert sha(path)==digest,path


def metric(actual,expected):
    difference=actual.astype(np.float64)-expected.astype(np.float64)
    return {'different_words':int(np.count_nonzero(actual.view(np.uint32)!=expected.view(np.uint32))),
            'max_abs_error':float(np.max(np.abs(difference))),'rmse':float(np.sqrt(np.mean(difference*difference))),
            'raw_sha256':hashlib.sha256(actual.tobytes()).hexdigest()}


def assess():
    check()
    findings=read(OUT/'SILENCE-FINDINGS.json');cell=findings['amplitude']['positive_rounding_cell']['upper']
    amplitude_upper=float(Fraction(cell['numerator'],cell['denominator']))
    rows=[]
    for rate in RATES:
        key=Path(f'main-{rate}-b128/F0_C0_G0/quiet_periodic_multitone.wav')
        x=load(COHORT/f'input-{rate}/quiet_periodic_multitone.wav',rate)
        baseline=load(COHORT/'renders/new-arm64'/key,rate)
        reference=load(COHORT/'renders/reference'/key,rate)
        b=bias_array(len(x),[])[:,None]
        predicted=np.add(baseline,b,dtype=np.float32)
        input_added=np.add(x,b,dtype=np.float32)
        up=np.nextafter(x,np.float32(np.inf)).astype(np.float64)-x.astype(np.float64)
        down=x.astype(np.float64)-np.nextafter(x,np.float32(-np.inf)).astype(np.float64)
        minimum_half_spacing=float(np.min(np.minimum(up,down))*.5)
        wrong_sign=((b<0)&(reference>baseline))|((b>0)&(reference<baseline))
        violations=np.argwhere(wrong_sign)
        baseline_equal=baseline.view(np.uint32)==reference.view(np.uint32)
        predicted_equal=predicted.view(np.uint32)==reference.view(np.uint32)
        joint_minimum=float(np.min(np.max(np.abs(x),axis=1)))
        rows.append({'rate':rate,'samples':int(x.size),'baseline':metric(baseline,reference),
            'H0_post_rounded_float_addition':metric(predicted,reference)|{
                'breaks_previously_exact_words':int(np.count_nonzero(baseline_equal & ~predicted_equal)),
                'repairs_previously_different_words':int(np.count_nonzero(~baseline_equal & predicted_equal)),
                'predicted_changed_vs_baseline_words':int(np.count_nonzero(predicted.view(np.uint32)!=baseline.view(np.uint32)))},
            'H1_same_final_product_FMA_necessary_sign_bound':{
                'violating_words':int(len(violations)),'violations':[{'frame':int(n),'channel':int(c),
                    'zero_based_call':int(n)//128,'predicted_bias_sign':-1 if int(n)//128%2==0 else 1,
                    'reference_word':hex(int(reference[n,c].view(np.uint32))),
                    'baseline_word':hex(int(baseline[n,c].view(np.uint32))),
                    'reference_minus_baseline':float(reference[n,c])-float(baseline[n,c])} for n,c in violations]},
            'H2_float_input_addition':{'changed_input_words':int(np.count_nonzero(input_added.view(np.uint32)!=x.view(np.uint32))),
                'minimum_input_rounding_half_spacing':minimum_half_spacing,
                'entire_silence_amplitude_cell_below_all_input_half_spacings':amplitude_upper<minimum_half_spacing,
                'no_DSP_rerender':True},
            'H3_silence_idle_only':{'minimum_joint_input_magnitude':joint_minimum,
                'all_joint_input_frames_exceed_known_idle_threshold':joint_minimum>float.fromhex('0x1.4f8bp-17'),
                'unexplained_baseline_different_words':int(np.count_nonzero(~baseline_equal))}})
    dump_new(OUT/'NONZERO-ASSESSMENT.json',{'frozen_before_sha256':sha(OUT/'FROZEN-BEFORE-NONZERO.json'),
        'scope':'Read-only arithmetic on complete saved quiet input/output arrays; no DSP, native/model/plugin execution or new audio files.',
        'rows':rows,'no_source_candidate_correction_or_fit':True,
        'interpretation':'H0 tests one direct observed-float representative. H1 is a necessary monotonic constraint valid throughout the silence rounding cell under its same-product/phase assumption. H2 whole-cell input invariance is proved only when its spacing bound holds. H3 is limited to an input-inactive emission path and does not identify downstream stage wake/bypass states. None establishes an injection stage or causal explanation; untested double/internal bias and unity-IIR roundoff remain competitors.'})
    check()
    print(json.dumps({'assessment_sha256':sha(OUT/'NONZERO-ASSESSMENT.json'),'rows':rows},indent=2),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['silence','freeze','assess'])
    arguments=parser.parse_args();globals()[arguments.stage]()
