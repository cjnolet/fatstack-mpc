#!/usr/bin/env python3
"""Prepare C1 identification bytes/plans only. Never loads a DSP/plugin."""
import hashlib, json, shutil, sys
from pathlib import Path
sys.dont_write_bytecode = True
import numpy as np
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent
BASE = OUT.parents[2]
OLD = BASE/'measurements/refinement-v6-2026-12-15/color-isolation/impulse-study'
V9 = BASE/'measurements/refinement-v9-2026-12-15'
V10 = BASE/'measurements/refinement-v10-2026-12-15'
CANONICAL = Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
SOURCE = V9/'gain-parameter-candidate/native209-build'
PROBES = ['zero.wav', 'positive_full.wav', 'negative_full.wav', 'positive_half.wav', 'negative_half.wav']
SCALARS = [('quarter', .25, .3327597677707672, 1051352957),
           ('eighth', .125, .2491404414176941, 1048518316)]
RATE, BLOCK, PREFIX, SUFFIX, FRAMES = 96000, 128, 768000, 256421, 1024421
PROBE, TAIL, GAIN_EVENT = 1008000, 16384, 936000
RAW_SHA = '094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b'

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rawsha(x): return hashlib.sha256(x.tobytes()).hexdigest()
def read(p): return json.loads(Path(p).read_text())
def dump(p, value):
    with Path(p).open('x') as stream:
        stream.write(json.dumps(value, indent=2, allow_nan=False)+'\n')
def bits(x): return int(np.float32(x).view(np.uint32))
def verify(files):
    for p, h in files.items(): assert sha(p) == h, p
def inventory(p): return {str(q): sha(q) for q in sorted(Path(p).rglob('*')) if q.is_file()}
def gain_plain(n):
    # Binary32 n *72 -36 is exact in binary64; one final binary32 rounding is fmaf.
    return np.float32(72*float(np.float32(n))-36)
def gain_inverse(plain):
    initial = np.float32(np.float32(plain+np.float32(36))/np.float32(72))
    candidates = [initial, np.nextafter(initial, np.float32(0)), np.nextafter(initial, np.float32(1))]
    return min(candidates, key=lambda c: (abs(float(gain_plain(c))-float(plain)),
                                          abs(float(c)-float(initial)), float(c)))
def load_input(path):
    rate, x = wavfile.read(path)
    assert rate == RATE and x.dtype == np.float32 and x.shape == (FRAMES, 2)
    assert np.isfinite(x).all()
    return np.ascontiguousarray(x)

def protocol():
    return {
      'status': 'PREPARED_ONLY_NO_DSP_NATIVE_PLUGIN_OR_REFERENCE_OUTPUT',
      'purpose': 'Missing C1 silent-first direct-isolation history, not a target-law/production claim.',
      'conditions': {'rate': RATE, 'block': BLOCK, 'warmup_cycles': 0, 'color': 1., 'fatness': 0.,
        'known_scalars': [.25, .125], 'probes': PROBES, 'per_role': 10,
        'roles': ['native-h2', 'h2-arm64', 'reference'], 'actual_outputs': 20},
      'history': {'prefix_frames': PREFIX, 'prefix_input': 'literal float32 positive stereo zero',
        'suffix_frames': SUFFIX, 'frames': FRAMES, 'suffix_origin': str(OLD/'input'),
        'suffix_rule': 'Exact first256421 decoded float32 frames of each original input, copied without resynthesis.',
        'guard_prime_frames': [PREFIX, PREFIX+24000],
        'same_gain_noop_frame': GAIN_EVENT, 'left_probe_frame': PROBE,
        'probe_window_frames': [PROBE, PROBE+TAIL], 'post_probe_extra_frames': 37,
        'fresh_instance': 'Each native API call and each actual input file starts a fresh instance.',
        'prefix_alignment': '6000 complete128-frame calls; even call parity; multiple32/64/128.',
        'later_color_event': 'Absent: original frame384000 is outside the declared256421-frame suffix.'},
      'inputs': {'right': 'Retained6720Hz float32 guard, requested .03125FS for .25s then9.8e-6FS; identical among allfive files.',
        'left_amplitudes': {'zero.wav': 0., 'positive_full.wav': 2.**-17, 'negative_full.wav': -2.**-17,
                            'positive_half.wav': 2.**-18, 'negative_half.wav': -2.**-18},
        'half_definition': 'Only left probe halves; right guard remains unchanged.',
        'no_new_seed_or_waveform': True},
      'primary': 'Each complete1024421-frame raw float32 stereo H2/reference pair at original levels/positions. Include prefix, prime, idle, probe and alltail. No fit/gain/normalization/alignment/latencyshift/startupdeletion/outputcorrection.',
      'metrics': {'required': ['max_abs_error_fs', 'rmse_fs', 'relative_rms_to_reference',
        'different_words', 'equal_words', 'channel_words', 'byte_exact', 'count_above_1e_minus6',
        'passes_1e_minus6', 'maximum_frame_channel', 'max_ordered_float_word_distance_including_zeros',
        'per_channel_max_and_rms', 'output_peak_fs', 'prefix_floor_peak_fs'],
        'float_distance': 'Order finite IEEE binary32 by negative->positive numeric lattice; distinguish signedzero aswords; keep nearzero/tail values. Also retain rawmax/RMS because worddistance nearzero can be large.',
        'relative_rms_zero_denominator': 'null when reference RMS is zero; retain absolute errors.',
        'diagnostic_windows': {'prefix': [0, PREFIX], 'prime': [PREFIX, PREFIX+24000],
          'postprime_before_gainnoop': [PREFIX+24000, GAIN_EVENT],
          'after_gainnoop_before_probe': [GAIN_EVENT, PROBE],
          'probe': [PROBE, PROBE+TAIL], 'extra_tail': [PROBE+TAIL, FRAMES]},
        'quiet_1e_minus6_caveat': 'Quiet identity already passes1e-6; only complete excited exactness can establish tested kernel/word equality.'},
      'gates': {'idle_threshold_fs': float.fromhex('0x1.4f8bp-17'), 'probe_frames': [PROBE, PROBE+TAIL],
        'quarter_probe_stereo_peak_strictly_below_idle': True,
        'right_quarter_equals_float32_twice_eighth_bits_in_probe': True,
        'right_all_complete_probe_files_equal_matched_zero_bits': True,
        'known_scalar_differential_max_error_fs': 2e-17,
        'sign_and_left_half_differential_max_error_fs': 2e-17,
        'preGain_right_activity_rule': 'Infer diagnosticColorcoordinate right independently as4*quarter and8*eighth only after scalarcorroboration; for eachscalar use global64-frame chunkpeaks with activity strictly>threshold; require longestquietrun<96000 fromprimeend throughprobeend.',
        'downstream_quiet_rule': 'Observedquarterstereo global64-frame chunks must be strictlybelowthreshold for>=96000 contiguousframes endingatprobe; retainexactquietrun andallthresholdcrossings.',
        'metadata_and_current_native_actual_parity_required': True,
        'failure_rule': 'Retain allcomplete outputs andfailures; markineligible_for_extraction ifanydeclaredgatefails. No retune/rerender/boundrelaxation.'},
      'causal_limits': ['Old seven successfulpreflight predicates are context, notall freshlyrerun by C1-only.',
        'Threshold/timeout order is a measuredcausalmodel; quietoutput alone doesnot proveisolation.',
        'Tiny referencezero floor isretained; no literalzerostate or recoveredforcing claim.',
        'Samefixed currentcontrols canhave different measuredhistory; ownstaticequality isdiagnostic, not rejection.',
        'Silentfirst observedwords are notautomatically intendedtargets; controls mayupdate/freeze asleep orfirstwake may snap.'],
      'old_fixed_C1': {'coefficients_b0_b1_b2_a1_a2': [1.2481098175048828, -1.5126705169677734,
        .42367255687713623, -1.5126705169677734, .6717815399169922],
        'bits': [1067434512,3217137456,1054403484,3217137456,1059846624],
        'kernel': 'Float DFI chained FMAs; b0*x rounded float first, then b1*x1,b2*x2,-a1*y1,-a2*y2.',
        'support': '98304 fresh excitedsamples, cold/primed C1/96k only; zero_history_exact=false.',
        'rule': 'Fixed comparator only; no selection/refit or additivezero correction in preparation.'},
      'intervention': {'old_reference': str(OLD/'reference'), 'cases': ['quarter','eighth'],
        'old_frames': [0, SUFFIX], 'new_frames': [PREFIX, FRAMES],
        'rule': 'Known suffixcorrespondence is a separate inputhistory intervention, not fittedaligned accuracy. Retainfullcommonsuffix andprobe/zero/even contrasts.'},
      'execution_order': ['prepare+freeze', 'independent audit+kernel freezes', 'root GO boundtoallfreezes',
        'native10+publishpredictionhashes', 'actualH2_10+exactnativeparity+metadata',
        'reference10', 'complete_raw_scores_and_exact_eligibility_conjunction'],
      'not_in_scope': ['C.5/.75, otherColor/rates, reservedC.067 outputs', 'production/Git/UI/device/build changes',
        'selected coefficienttarget/update law', 'newaudio before root GO']}

def main():
    assert not (OUT/'INPUTS.json').exists() and not (OUT/'renders').exists()
    assert sha(CANONICAL/'plugins/Fatstack/src/Fatstack.cpp') == RAW_SHA
    assert sha(SOURCE/'model.cpp') == RAW_SHA
    mapping=[]; own=[]; reference=[]; calls=[]
    for name, scale, norm, word in SCALARS:
        assert bits(norm) == word
        plain = gain_plain(norm); internal = gain_inverse(plain)
        assert bits(internal) == word and bits(gain_plain(internal)) == bits(plain)
        mapping.append({'case': name, 'known_scalar': scale, 'requested_normalized': norm,
          'requested_bits': word, 'gain_plain_db': float(plain), 'gain_plain_bits': bits(plain),
          'H2_internal_normalized_bits': bits(internal), 'same_72dB_range': [-36.,36.],
          'mapping_source': str(SOURCE/'FloatGainMapping.h'), 'roundtrip_plain_exact': True})
        q={'name':name,'parameters':{'Output':float(np.float32(.8)),'Fatness':0.,'Color':1.,'Gain':norm},
           'events':[{'frame':GAIN_EVENT,'parameters':{'Gain':norm}}]}
        r={'name':name,'parameters':{'0':0.,'1':1.,'2':norm},
           'events':[{'frame':GAIN_EVENT,'parameters':{'2':norm}}]}
        own.append(q);reference.append(r)
        initial=[q['parameters'][k] for k in ['Output','Fatness','Color','Gain']]
        calls.append({'case':name,'initial_float32':initial,'event_frames_int32':[GAIN_EVENT],
          'event_values_float32_rowmajor':[initial], 'event_count':1,'block':BLOCK,'rate':RATE,'count':FRAMES})
    dump(OUT/'plan-own.json',{'cases':own});dump(OUT/'plan-reference.json',{'cases':reference})
    dump(OUT/'GAIN-MAPPING.json',{'method':'Pure publicbinary32 arithmetic, no DSPload/outputselection.',
      'formula':'fmaf(72.f,n,-36.f), then unchangedH2 gainNormalised neighboringpreimage selection.',
      'public_bins_evidence':str(OLD.parent/'PREFLIGHT.json'),'rows':mapping})
    folder=OUT/'input';folder.mkdir()
    inputs=[]; right=None
    amps=protocol()['inputs']['left_amplitudes']
    for probe in PROBES:
        oldpath=OLD/'input'/probe;rate,old=wavfile.read(oldpath)
        assert rate==RATE and old.dtype==np.float32 and old.shape==(424421,2)
        x=np.zeros((FRAMES,2),np.float32);x[PREFIX:]=old[:SUFFIX]
        assert x[:PREFIX].view(np.uint32).max()==0
        assert x[PREFIX:].tobytes()==old[:SUFFIX].tobytes()
        left=np.flatnonzero(x[:,0]);assert list(left)==([] if amps[probe]==0 else [PROBE])
        if len(left):assert bits(x[PROBE,0])==bits(amps[probe])
        if right is None:right=x[:,1].tobytes()
        assert x[:,1].tobytes()==right
        path=folder/probe;wavfile.write(path,RATE,x);assert load_input(path).tobytes()==x.tobytes()
        inputs.append({'file':str(path),'sha256':sha(path),'raw_audio_sha256':rawsha(x),
          'source':str(oldpath),'source_sha256':sha(oldpath),'source_prefix_raw_sha256':rawsha(old[:SUFFIX]),
          'new_suffix_raw_sha256':rawsha(x[PREFIX:]),'frames':FRAMES,'rate':RATE,
          'prefix_positive_zero_words':PREFIX*2,'left_impulse_frame':PROBE,'left_amplitude':amps[probe],
          'complete_peak_fs':float(np.max(np.abs(x)))})
    dump(OUT/'INPUTS.json',{'files':inputs,'decoded_suffix_word_exact':True,
      'all_right_words_identical':True,'new_zero_prefix_words_exact_positive_zero':True})
    dump(OUT/'JOBS.json',{'rate':RATE,'block':BLOCK,'frames':FRAMES,'input':str(folder),
      'own_plan':str(OUT/'plan-own.json'),'reference_plan':str(OUT/'plan-reference.json'),
      'probes':PROBES,'cases':['quarter','eighth'],'conditions_per_role':10,'native_outputs':10,'actual_outputs':20,
      'output_layout':'renders/{native-h2,h2-arm64,reference}/{quarter,eighth}/{probe}.wav'})
    dump(OUT/'NATIVE-CALLS.json',{'symbol':'render_schedule','signature':
      'int(int count,const float*interleaved_input,float*interleaved_output,const float*initial4,int eventCount,const int32_t*eventFrames,const float*eventValues4rowmajor,int block,double rate)',
      'names_order':['Output','Fatness','Color','Gain'],'fresh_instance_per_call':True,
      'bridge':str(SOURCE/'bridge.cpp'),'library':str(SOURCE/'render.dylib'),'calls':calls,
      'array_requirements':'Ccontiguous float32 inputs/outputs/initial/eventsvalues, int32 eventframes; output initializedNaN; return0 andfiniteoutput required.',
      'same_gain_noop_preserved':'Eventfullstate equalsinitial; event stillsplits hostcalls at936000.'})
    dump(OUT/'PROTOCOL.json',protocol())
    snap=OUT/'source-snapshot';snap.mkdir()
    for name in ['model.cpp','bridge.cpp','FastApproxMath.h','FloatGainMapping.h','LICENSE']:
        shutil.copy2(SOURCE/name,snap/name)
    shutil.copytree(SOURCE/'framework',snap/'framework')
    shutil.copy2(V9/'gain-parameter-candidate/project/desktop/PluginProcessor.cpp',snap/'PluginProcessor.cpp')
    dump(OUT/'PREPARATION-REPORT.json',{'prepared_inputs':5,'cases':2,'conditions_per_role':10,
      'no_DSP_or_plugin_load':True,'no_native_or_actual_output':True,'no_build':True,
      'canonical_source':str(CANONICAL/'plugins/Fatstack/src/Fatstack.cpp'),'canonical_source_sha256':RAW_SHA,
      'stale_staging_root_not_used':True,'retained_initial_metadata_read_failure':
      'An interactive read first requested nonexistent color-isolation/frozen-before.json; corrected to impulse-study/frozen-before.json before mapping/preparation. No output/DSP action occurred.'})
    print(json.dumps({'prepared_input_wavs':5,'conditions_per_role':10,'no_DSP_or_plugin_output':True}))

if __name__=='__main__':main()
