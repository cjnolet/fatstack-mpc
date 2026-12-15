#!/usr/bin/env python3
"""Prepare fresh inputs/plans only. No candidate, native DSP or plugin calls."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

import numpy as np
import scipy
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
GAIN_SOURCE = ROOT / 'measurements/refinement-v7-2026-12-15/unseen-actual-v027/run.py'
GAIN_SOURCE_SHA = '18b9ddf6639d80db01590ea292a4fc46b1758d5700dd496668e2e90253c05b21'
PREVIOUS = OUT.parent / 'unseen-scalar-v028'
SEED = 2026121597
RATES = [44100, 48000, 96000]
ROLES = ['reference', 'old-arm64', 'new-arm64', 'new-x86_64']
CASES = [
    ('F0_C0_G0', 0., 0., 0.),
    ('F0_C0_Gn1079', 0., 0., -10.79),
    ('F0_C0_Gp617', 0., 0., 6.17),
    ('F283_C0_Gn311', .283, 0., -3.11),
    ('F917_C0_Gp183', .917, 0., 1.83),
    ('F337_C091_Gn513', .337, .091, -5.13),
    ('F687_C61_Gp229', .687, .61, 2.29),
    ('combined_events', .193, .39, -2.17),
]
EVENT_VALUES = [
    (.773, .029, 7.43), (.119, .71, -8.57), (.941, .49, 3.19),
    (.037, .101, -13.07), (.563, .33, 4.61), (.389, .047, -6.71),
    (.809, 0., 9.11), (.149, .23, -4.37), (.467, .127, 2.71),
]
PROBES = ['digital_silence', 'quiet_periodic_multitone', 'stepped_full_band_white', 'bus_chirp_impulses']
sys.dont_write_bytecode = True


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump_new(path, value):
    with path.open('x') as stream:
        stream.write(json.dumps(value, indent=2, allow_nan=False) + '\n')


def gain_module():
    assert sha(GAIN_SOURCE) == GAIN_SOURCE_SHA
    text = GAIN_SOURCE.read_text()
    names = ['fma', 'bits', 'word', 'gain_pair']
    pieces = {node.name: ast.get_source_segment(text, node) for node in ast.parse(text).body
              if isinstance(node, ast.FunctionDef) and node.name in names}
    assert set(pieces) == set(names)
    preamble = ("import ctypes\nimport numpy as np\n"
                "lib=ctypes.CDLL('/usr/lib/libSystem.B.dylib')\n"
                "lib.fmaf.argtypes=[ctypes.c_float]*3\nlib.fmaf.restype=ctypes.c_float\n")
    path = OUT / 'gain_mapping.py'
    with path.open('x') as stream:
        stream.write(preamble + '\n\n'.join(pieces[name] for name in names) + '\n')
    spec = importlib.util.spec_from_file_location('parameter_only_gain_mapping', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module, {'source': str(GAIN_SOURCE), 'source_sha256': GAIN_SOURCE_SHA,
                    'copied_functions': names, 'copied_function_sha256': {
                        name: hashlib.sha256(pieces[name].encode()).hexdigest() for name in names},
                    'system_library_scope': 'libSystem fmaf only, to evaluate public float parameter formulas. No DSP/plugin/native predictor loaded.'}


def event_frames(rate):
    return [1, 31, 63, 64, 65, round(.521 * rate) + 17,
            round(1.793 * rate) + 23, round(2.041 * rate) + 29,
            round(2.519 * rate) + 31]


def plan(rate, reference, gain_pair, odd=False):
    def parameters(fatness, color, gain):
        pair = gain_pair(gain)
        return ({'0': fatness, '1': color, '2': pair['reference_normalized']} if reference else
                {'Output': .8, 'Fatness': fatness, 'Color': color, 'Gain': pair['fatstack_normalized']})
    result = []
    for name, fatness, color, gain in CASES:
        if odd and name != 'combined_events':
            continue
        case = {'name': name, 'parameters': parameters(fatness, color, gain)}
        if name == 'combined_events':
            case['events'] = [{'frame': frame, 'parameters': parameters(*values)}
                              for frame, values in zip(event_frames(rate), EVENT_VALUES)]
        result.append(case)
    return {'cases': result}


def signals(rate):
    frames = round(2.79 * rate) + 37
    t = np.arange(frames, dtype=np.float64) / rate
    quiet_rng, white_rng, bus_rng = [np.random.default_rng(np.random.SeedSequence([SEED, rate, stream]))
                                   for stream in [11, 23, 37]]
    period_frames = round(.04 * rate)
    pt = np.arange(period_frames, dtype=np.float64) / rate
    pilot = 25 * int(quiet_rng.integers(20, 54))
    pilot_phase = quiet_rng.uniform(-np.pi, np.pi)
    period = np.column_stack((np.cos(2*np.pi*pilot*pt + pilot_phase),
                              np.sin(2*np.pi*pilot*pt + pilot_phase)))
    available = np.array([k for k in range(1, int(min(.447*rate, 21300)/25)) if 25*k != pilot])
    frequencies = sorted((25 * quiet_rng.choice(available, 11, replace=False)).tolist())
    phases = quiet_rng.uniform(-np.pi, np.pi, (11, 2))
    for index, frequency in enumerate(frequencies):
        period += (.047 / (1 + .19*index)) * np.sin(2*np.pi*frequency*pt[:,None] + phases[index])
    period = (period * (.00013 / np.max(np.abs(period)))).astype(np.float32)
    quiet = np.tile(period, (int(np.ceil(frames / period_frames)), 1))[:frames].copy()
    joint_minimum = float(np.min(np.max(np.abs(quiet), axis=1)))
    assert joint_minimum > 2.5e-5
    assert float(np.max(np.abs(quiet))) == float(np.float32(.00013))
    assert np.array_equal(quiet[period_frames:], quiet[:-period_frames])
    white = white_rng.standard_normal((frames, 2))
    white /= np.max(np.abs(white))
    envelope = np.select([t < .173, t < .647, t < 1.163, t < 1.531, t < 2.119],
                         [.00013, .027, .41, .0000007, .093], default=.57)
    white = (white * envelope[:,None]).astype(np.float32)
    endpoint = min(.477*rate, 23400.)
    ratio = np.log(endpoint / 17.)
    phase = 2*np.pi*17*2.79/ratio * np.expm1(ratio*np.minimum(t,2.79)/2.79)
    bus = np.column_stack((.079*np.sin(phase+.257), .069*np.cos(phase+.613)))
    onsets = [.029, .181, .319, 1.757, 1.963, 2.197, 2.543]
    for index, onset in enumerate(onsets):
        u = np.maximum(t - onset, 0.)
        active = (t >= onset) & (u < .181)
        kick = .34*np.exp(-u/.038) * np.sin(2*np.pi*(53*u + 97*.017*-np.expm1(-u/.017)) + .53)
        transient = .053*np.exp(-u/.0157)*bus_rng.standard_normal(frames)
        hat = .024*np.exp(-u/.0073)*np.sin(2*np.pi*15347*t+.31*index)
        bus[:,index%2] += active*(kick + transient + hat)
        bus[:,1-index%2] += active*(.61*kick - .29*transient + .47*hat)
    for index, position in enumerate([.083, .263, 1.787, 2.073, 2.617]):
        frame = round(position*rate) + [5, 7, 13, 17, 23][index]
        bus[frame] += np.array([.29, -.33])*(-1 if index%2 else 1)
    quiet_mask = (t >= .433) & (t < 1.741)
    bus[quiet_mask] *= 7e-8
    bus[:11] = 0.
    bus = bus.astype(np.float32)
    silence = np.zeros((frames,2), np.float32)
    assert np.count_nonzero(quiet_mask) > rate
    assert float(np.max(np.abs(bus[quiet_mask]))) < 1e-7
    assert float(np.max(np.abs(bus[t >= 1.757]))) > .25
    assert np.all(silence.view(np.uint32) == 0)
    arrays = dict(zip(PROBES, [silence, quiet, white, bus]))
    assert all(x.shape == (frames,2) and x.dtype == np.float32 and np.isfinite(x).all() for x in arrays.values())
    spectrum = np.sum(np.abs(np.fft.rfft(white.astype(np.float64),axis=0))**2,axis=1)
    bands = [float(np.sum(part)/np.sum(spectrum)) for part in np.array_split(spectrum,10)]
    assert all(.08 < fraction < .12 for fraction in bands)
    return arrays, {
        'rng': 'Independent PCG64 streams from SeedSequence([2026121597,rate,11/23/37])',
        'quiet': {'period_frames':period_frames,'period_seconds':.04,'pilot_hz':pilot,'pilot_phase':pilot_phase,
                  'additional_frequencies_hz':frequencies,'phases':phases.tolist(),
                  'float32_peak':float(np.max(np.abs(quiet))),'minimum_stereo_max_abs':joint_minimum},
        'white': {'unfiltered_full_sample_band':True,'ten_equal_Nyquist_band_energy_fractions':bands,
                  'envelope_boundaries_seconds':[.173,.647,1.163,1.531,2.119],
                  'envelope_levels':[.00013,.027,.41,.0000007,.093,.57]},
        'bus': {'chirp_hz':[17.,endpoint],'transient_onsets_seconds':onsets,
                'quiet_seconds':[.433,1.741],'quiet_frames':int(np.count_nonzero(quiet_mask)),
                'quiet_peak':float(np.max(np.abs(bus[quiet_mask]))),
                'reentry_seconds':1.757,'reentry_peak':float(np.max(np.abs(bus[t >= 1.757]))),
                'Color0_then_positive': 'Color0 event after reentry at round(1.793*rate)+23; positive Color.23 at round(2.041*rate)+29, with continuing chirp and1.963s transient during zero interval.'}}


def main():
    assert not (OUT/'INPUTS-PLANS-FROZEN.json').exists()
    assert not any((OUT/name).exists() for name in ['renders','native208-build','ARTIFACT-LOCK.json'])
    module, gain_provenance = gain_module()
    gains = sorted({case[3] for case in CASES} | {event[2] for event in EVENT_VALUES})
    dump_new(OUT/'GAIN-MAPPING.json', {'provenance':gain_provenance,
        'scope':'Exact prior deterministic public-float Gain selection, unchanged ±16 normalized-ULP search/nearest common decoded value. No audio fitting or opaque reference internal plain-value claim.',
        'rows':[module.gain_pair(gain) for gain in gains]})
    previous = json.loads((PREVIOUS/'INPUTS-LOCK.json').read_text())
    previous_raw = {row['raw_audio_sha256'] for row in previous['inputs']}
    inputs, details = [], {}
    for rate in RATES:
        folder=OUT/f'input-{rate}'
        folder.mkdir()
        arrays, details[rate] = signals(rate)
        for name, data in arrays.items():
            path=folder/(name+'.wav')
            wavfile.write(path,rate,data)
            sr,decoded=wavfile.read(path)
            assert sr==rate and decoded.tobytes()==data.tobytes()
            raw=hashlib.sha256(data.tobytes()).hexdigest()
            assert raw not in previous_raw
            inputs.append({'file':str(path.relative_to(OUT)),'rate':rate,'frames':len(data),'channels':2,
                           'dtype':'float32','kind':'silence' if name=='digital_silence' else 'audio',
                           'probe':name,'sha256':sha(path),'raw_audio_sha256':raw,
                           'peak':float(np.max(np.abs(data)))})
        bus_folder=OUT/f'input-bus-{rate}'
        bus_folder.mkdir()
        (bus_folder/'bus_chirp_impulses.wav').symlink_to(Path('..')/folder.name/'bus_chirp_impulses.wav')
        for suite in ['main','odd']:
            for role in ['reference','fatstack']:
                dump_new(OUT/f'plan-{suite}-{role}-{rate}.json',plan(rate,role=='reference',module.gain_pair,suite=='odd'))
    assert all(case[2] != .067 for case in CASES) and all(event[1] != .067 for event in EVENT_VALUES)
    assert EVENT_VALUES[6][1] == 0. and EVENT_VALUES[7][1] > 0
    dump_new(OUT/'INPUT-DETAILS.json',details)
    dump_new(OUT/'DECLARATION.json',{
        'status':'INPUTS_AND_PLANS_ONLY_STOP_FOR_REVIEW_BEFORE_CANDIDATE_BIND_OR_ANY_DSP',
        'seed':SEED,'rates':RATES,'frames':'round(2.79*rate)+37',
        'frames_by_rate':{rate:round(2.79*rate)+37 for rate in RATES},
        'cases':CASES,'event_values':EVENT_VALUES,'event_frames':{rate:event_frames(rate) for rate in RATES},
        'probes':PROBES,'roles_after_artifact_binding':ROLES,
        'main':{'cases':8,'probes':4,'rates':3,'block':128,'outputs_per_role':96,'audio':72,'silence':24},
        'odd':{'case':'combined_events','probe':'bus_chirp_impulses','blocks':[63,65],'outputs_per_role':6,
               'scope':'Reuses the exact main bus input and automation plan; not independent waveforms.'},
        'total_conditions_per_role':102,'no_self_static_gate':True,
        'combined_history':'Color returns from positive to0 after bus reentry, then later returns topositive Color. Combined history intervals are not additional static C0 cases.',
        'comparison':'Complete raw unaligned/unscaled stereo samples, startup/events/quiet/reentry/tail retained. No output normalization, gain fit, warmup or latency shift.',
        'primary_cohorts':'Main24audio/rate and15staticC0audio/rate. Main24silence and reusedodd6audio reported separately, with optional clearly labelled reused aggregate.',
        'gates':[
            'All outputs finite, exact declared frame count/rate/float32 stereo, parameters/events/warmup0 and uncompensated latency metadata.',
            'All own-product silence numerically exactly0; positive/negative-zero words reported separately.',
            'All3main F0_C0_G0 quiet periodic multitone newARM outputs bitwise exact reference.',
            'All102newARM outputs bitwise exact independently frozen native predictions.',
            'All102newIntel outputs maximum absolute difference<=1e-6FS versus newARM.',
            'At eachrate, primary main24audio mean recording RMS error strictly improves versus oldARM0.2.7.',
            'At eachrate, primary main24audio worst raw maximum does not exceed oldARM0.2.7 by more than1e-6FS.',
            'At eachrate, main15staticC0audio tolerance-pass count(max<=1e-6FS) does not decrease versus oldARM0.2.7.',
            'Every per-case regression retained, including worse RMS/max/equal-word counts; reusedodd and main+odd aggregates reported separately.'
        ],
        'pending_candidate_metadata':{'name':'Fatstack','vendor':'FreqHeads','planned_public_branding_version':'0.2.19',
            'planned_raw_version':'0.2.8','UID_and_bundle_IDs':'Unchanged; parent to validate and bind final source/signed bundle.',
            'not_yet_bound':True},
        'freshness':'New declared seed, duration, independent random streams and signal recipes. Literal silence is a control; odd inputs intentionally reuse main bus. Nonzero input hashes differ from prior scalar cohort.',
        'limits':'Finite fresh cohort cannot prove whole-plugin identity. Measured reference history behavior is the goal; no history-independent settled-control acceptance gate.',
        'no_model_plugin_native_or_candidate_action':True})
    dump_new(OUT/'VERIFICATION-CONTRACT.json',{
        'status':'REQUIREMENTS_FOR_LATER_SEPARATELY_FROZEN_DRIVER_NOT_AN_EXECUTION_STAGE',
        'phase_order':['Bind and pin final candidate source/headers/SDK/compiler/signed bundle and old/reference/host artifacts.',
                       'Freeze exact native bridge, driver, metadata expectations and raw scorer before any output.',
                       'Publish/hash all102native predictions before any actual reference.',
                       'Render reference thenoldARM thennewARM thennewIntel,102each; score complete raw audio.'],
        'metadata':{
            'normalized_parameters_and_events':'Exact keysets and requested float32 words; eventframes exact.',
            'actual_parameters':'Public VST3 host/controller cache read-back equals requested normalized float32 words, not predicted core SDK roundtrip.',
            'peak':'Exact float32word(metadata_peak)==float32word(actual_saved_WAV_peak), including tiny scientific values. No double-relative precision assumption.',
            'rms':'Independently recompute from savedWAV and allow only documented host serial-sum/JSON precision; unchanged raw scoring.',
            'artifact_identity':'Final name/vendor/public versus rawversions must be bound to exact final artifact metadata, not assumed from filenames; parent validates stable IDs.'},
        'native':{'parameter_order':['Output','Fatness','Color','Gain'],
            'mapping':'Explicit floatFMA(max-min,requested_normalized,min), then unchanged SDK dsp.set plain/normalized roundtrip; public cache read-back is a separate coordinate.',
            'ABI':'Bind render_schedule restype=c_int; require0 on everycall and finite NaN-prefilled stereo output.',
            'scheduling':'Hostrelative blocks restart after every exact automation boundary; sync allparameters eachcall; prepare/reset sequence mirrors host.',
            'freeze':'Compile/pin predictor before nativeaudio; pin compiler/SDK/source/flags; exactactualARM/native gate decides any contraction differences.'},
        'scoring':'Float64 difference/RMS of all original float32samples, rawbytes/uint32 exactness. No alignment/scaling/fit/trim. Primary maingates exclude silence and reusedodd.',
        'not_implemented_or_executed_yet':True})
    dump_new(OUT/'INPUTS-LOCK.json',{'status':'TWELVE_FRESH_INPUTS_ONLY_NO_PLUGIN_OUTPUT','inputs':inputs})
    dump_new(OUT/'ENVIRONMENT.json',{'python':sys.version,'python_executable':sys.executable,
        'numpy':np.__version__,'scipy':scipy.__version__,
        'processing':'Only deterministic input generation and parameter-only libSystem fmaf. No DSP/native/plugin process, artifact binding or external network.'})
    paths=[Path(__file__),OUT/'gain_mapping.py',OUT/'GAIN-MAPPING.json',OUT/'INPUT-DETAILS.json',OUT/'DECLARATION.json',
           OUT/'VERIFICATION-CONTRACT.json',OUT/'INPUTS-LOCK.json',OUT/'ENVIRONMENT.json']
    paths+=sorted(OUT.glob('plan-*.json'))+[OUT/row['file'] for row in inputs]
    dump_new(OUT/'INPUTS-PLANS-FROZEN.json',{
        'status':'STOP_FOR_REVIEW_INPUTS_PLANS_ONLY_BEFORE_CANDIDATE_BIND_NATIVE_OR_ACTUAL_AUDIO',
        'before_any_native_or_actual_audio':True,'no_candidate_artifacts_bound':True,'seed':SEED,
        'conditions_per_role':102,'files':{str(path):sha(path) for path in sorted(paths)},
        'external_parameter_only_source':{'path':str(GAIN_SOURCE),'sha256':GAIN_SOURCE_SHA},
        'prior_inputs_provenance':{'path':str(PREVIOUS/'INPUTS-LOCK.json'),'sha256':sha(PREVIOUS/'INPUTS-LOCK.json')},
        'bus_input_symlinks':{str(OUT/f'input-bus-{rate}/bus_chirp_impulses.wav'):f'../input-{rate}/bus_chirp_impulses.wav' for rate in RATES},
        'closed_evidence_untouched':True})
    print(json.dumps({'status':'PREPARED_INPUTS_PLANS_ONLY_STOPPED','input_count':len(inputs),
                      'conditions_per_role':102,'freeze_sha256':sha(OUT/'INPUTS-PLANS-FROZEN.json')},indent=2),flush=True)


if __name__=='__main__':
    main()
