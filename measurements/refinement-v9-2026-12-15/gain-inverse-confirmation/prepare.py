#!/usr/bin/env python3
"""Generate only fresh matched-instance quiet inputs and static control plans."""
import hashlib
import json
from pathlib import Path
import platform
import sys

import numpy as np
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent
RATES = [44100, 48000, 96000]
ROLES = ['h1-arm64', 'h2-arm64', 'h2-x86_64', 'reference']


def dump(path, value):
    with path.open('x') as stream:
        stream.write(json.dumps(value, indent=2, allow_nan=False) + '\n')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def bits(value):
    return int(np.float32(value).view(np.uint32))


def main():
    assert not (OUT / 'JOBS.json').exists() and not (OUT / 'renders').exists()
    selection = json.loads((OUT / 'PARAMETER-SELECTION.json').read_text())
    lower = selection['fixed_lower_probe']['nodes']['requested_normalized']
    upper = selection['selected_observable_upper_probe']['nodes']['requested_normalized']
    positions = [float(np.float32(v)) for v in [0., .25, .5, .75, 1., lower['float32'], upper['float32']]]
    jobs, inputs = [], []
    for rate in RATES:
        prefix = ((8 * rate + 255) // 256) * 256
        live, tail = round(2.5 * rate), round(.25 * rate)
        t = np.arange(rate // 4, dtype=np.float64) / rate
        phase = 2 * np.pi * 1124 * t + .29
        carrier = np.stack([.96 * np.sin(phase), .96 * np.cos(phase)], axis=1)
        for i, frequency in enumerate([92, 428, 3316, 11212, 19324]):
            a = 2 * np.pi * frequency * t + .13 + .37 * i
            carrier[:, 0] += .006 * np.sin(a)
            carrier[:, 1] += .006 * np.cos(a + .17)
        carrier *= .0035 / np.max(np.abs(carrier))
        period = carrier.astype(np.float32)
        full = np.concatenate([np.zeros((prefix, 2), np.float32),
                               np.tile(period, (10, 1)), np.zeros((tail, 2), np.float32)])
        assert len(full) == prefix + live + tail and prefix % 256 == 0
        half = full * np.float32(.5)
        assert np.array_equal(full, half * np.float32(2.))
        folder = OUT / 'inputs' / str(rate)
        folder.mkdir(parents=True)
        for name, audio in [('full.wav', full), ('half.wav', half)]:
            filename = folder / name
            wavfile.write(filename, rate, audio)
            saved_rate, saved = wavfile.read(filename)
            assert saved_rate == rate and saved.tobytes() == audio.tobytes()
            assert np.all(saved[:prefix].view(np.uint32) == 0)
            assert np.all(saved[prefix + live:].view(np.uint32) == 0)
            inputs.append({'rate': rate, 'name': name, 'path': str(filename), 'sha256': sha(filename),
                           'raw_sha256': hashlib.sha256(audio.tobytes()).hexdigest(),
                           'frames': len(audio), 'prefix_frames': prefix, 'live_frames': live,
                           'tail_frames': tail, 'peak': float(np.max(np.abs(audio))),
                           'dtype': 'float32', 'channels': 2})
        plans = {}
        for reference in [False, True]:
            cases = []
            for i, gain in enumerate(positions):
                parameters = ({'0': 0., '1': 0., '2': gain} if reference else
                              {'Output': float(np.float32(.8)), 'Fatness': 0., 'Color': 0., 'Gain': gain})
                cases.append({'name': f'G{i}', 'parameters': parameters})
            role = 'reference' if reference else 'own'
            filename = OUT / f'plan-{role}-{rate}.json'
            dump(filename, {'cases': cases})
            plans[role] = str(filename)
        jobs.append({'name': f'r{rate}', 'rate': rate, 'block': 128, 'frames': len(full),
                     'prefix_frames': prefix, 'live_frames': live, 'tail_frames': tail,
                     'input': str(folder), 'own_plan': plans['own'], 'reference_plan': plans['reference']})
    dump(OUT / 'JOBS.json', {'expected_actual': {role: 42 for role in ROLES},
        'expected_native': {'native-h1': 42, 'native-h2': 42}, 'jobs': jobs})
    dump(OUT / 'INPUTS.json', {'new_inputs_only': True, 'positions': [
        {'case': f'G{i}', 'normalized': value, 'bits': bits(value),
         'kind': 'anchor' if i < 5 else 'lower_math_discriminator' if i == 5 else 'observable_inverse_discriminator'}
        for i, value in enumerate(positions)], 'files': inputs,
        'selection_receipt_sha256': sha(OUT / 'PARAMETER-SELECTION.json')})
    dump(OUT / 'DECLARATION.json', {
        'status': 'PREPARED_HOLD_FREEZE_UNTIL_H2_ARTIFACTS_AND_ROOT_REVIEW',
        'actual_outputs': 168, 'native_outputs': 84, 'conditions_per_role': 42,
        'rates': RATES, 'roles': ROLES, 'block_size': 128,
        'hypothesis': 'PreselectedGain-onlyexactinverse/desktop-syncpreservesdecodedplaintarget;rawDSPunchangedfromH1. Noassertionthatpublicmathgraphisproprietaryreferencegraph.',
        'instance_lifecycle': 'Frozenhostcreatesanewplugininstanceinsideeachcase/inputloop. FullandhalfWAVsnevershareaninstance. Noaudioamplitudechangeinsidealiveinstance.',
        'history': 'Fixedcontrolssetbeforeprepare;positivezeroprefixceil(8*rate/256)*256frames:44.1k353024,48k384000,96k768000. Prefixhasanevennumberof128framecalls. Nohostwarmup,events,earlyaudioorguard.',
        'input': 'Newliteralquartersecondfloat32period:1124Hzstereoquadraturewithweak92/428/3316/11212/19324Hztones. Fullpeak.0035FS;halffileexactlyfull*.5fromframe0.2.5slivethen.25spositivzerotail.',
        'primary': 'Completerawfloat32stereowordsatoriginalpositions/levels,includingsilentprefix,firstwake,liveaudioandtail. Nofit,alignment,latencyshift,trim,normalizationoromittedfailures.',
        'diagnostic_windows_live_seconds': {'first128': [0, '128frames'], 'first4096': [0, '4096frames'],
             'held': [1.25, 2.25], 'held_first_half': [1.25, 1.75], 'held_second_half': [1.75, 2.25]},
        'mapping_guards': {'matched_full_half_waveform_max_abs_fs': 2e-7,
            'held_peak_below_fs': .4, 'held_minimum64frame_peak_above_idle_multiple': 1.25,
            'idle_threshold_fs_hex': '0x1.4f8bp-17', 'fixed72_level_error_abs_db': .005,
            'fixed_full_half_level_error_abs_db': .005,
            'center_anchor_must_pass': True},
        'old_periodicity_diagnostic': 'Reportold2e-7FSwithinrecordhalfsecondrepeatdiagnosticunchanged;notanacceptancegate. Newcausalinterventionvalidatesmatchedfreshinstancepower2,doesnotrequireselfstatic/historyindependence.',
        'reference_prefix_floor': 'Knownreferenceamplitude-independentsilencefloorcanfailwholefilepower2/bitequality. Retainprefixineveryprimaryscoreandreportprefix/live/tailseparately;do notclaimwholeexactness.',
        'stages': ['bind_and_freeze_review', 'known64_H2_native_reused_diagnostic_separate_lock_and_go',
                   'fresh_audio_go', 'native_h1_h2_all84_publish_before_any_actual', 'h1_arm42_exact_native',
                   'h2_arm42_exact_native', 'h2_intel42_within1e-6_native', 'reference42', 'frozen_analysis'],
        'closed64_evidence': 'gain-auditimmutable;failedgatesandallfailuresremainunchanged. Nopromotionbythisinstrument.',
        'no_audio_yet': True})
    dump(OUT / 'ENVIRONMENT.json', {'python': sys.version, 'python_executable': sys.executable,
        'numpy': np.__version__, 'platform': platform.platform(),
        'no_audio_processor_or_reference_invocation': True})
    print('Prepared6newinputs,42conditions/role,168actual+84native. Noaudiooutputs/freeze.')


if __name__ == '__main__':
    main()
