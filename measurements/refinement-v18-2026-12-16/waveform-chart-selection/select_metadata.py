#!/usr/bin/env python3
"""Posthoc completed-metadata ranking only. Never reads/decodes/renders a WAV."""
from pathlib import Path
import csv,hashlib,json,struct
OUT=Path(__file__).resolve().parent
BASE=OUT.parents[2]
V15=BASE/'measurements/refinement-v15-2026-12-16/broad-checks'
CANONICAL=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
NATIVE=BASE/'measurements/refinement-v9-2026-12-15/gain-parameter-candidate/native209-build/render.dylib'
BENCH=Path('/Users/cnolet/Documents/New project 2/FATSTACK-three-knob-benchmark-20261215-01a27bbe')
EXPECTED={'BASELINE-PARITY.json':'a7bfb376e2a60a44e73a6f0abbc415ef5e714d90d70076c1b81953a05dfacdb2','RECORDS.json':'47f914be980db26f0ff030c1abbc03daaaf5f51b9af3fa6b29b33c5c3bf36848','EXPECTED-INPUTS.json':'2351e93056f10dce3e0dc9e0af3eb1f6e717a6b2e8850358f32d319252aa8a94'}
RAW_SHA='094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b'
NATIVE_SHA='4af1d673e8f003e7adc243eaef0119b3a8123c9a8f79d1cddf5a3a109bab02fc'

def sha(p):
    assert Path(p).suffix.lower()!='.wav','No WAV bytes may be read in this metadata stage.'
    h=hashlib.sha256()
    with Path(p).open('rb')as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
def read(p):
    assert Path(p).suffix=='.json'
    return json.loads(Path(p).read_text())
def write(name,value):
    with (OUT/name).open('x')as f:f.write(json.dumps(value,indent=2,allow_nan=False)+'\n')
def words(values):return[struct.unpack('<I',struct.pack('<f',float(x)))[0]for x in values]
def mapping(values,role):
    keys=['Output','Fatness','Color','Gain']if role=='fatstack'else['0','1','2']
    return dict(zip(keys,values if role=='fatstack'else values[1:]))
def same_map(a,b):
    return set(a)==set(b)and all(words([a[k]])==words([b[k]])for k in a)
def main():
    for name,h in EXPECTED.items():assert sha(V15/name)==h
    raw=CANONICAL/'plugins/Fatstack/src/Fatstack.cpp';assert sha(raw)==RAW_SHA;assert sha(NATIVE)==NATIVE_SHA
    proof=read(V15/'BASELINE-PARITY.json');rows=read(V15/'RECORDS.json')['records'];expected=read(V15/'EXPECTED-INPUTS.json')['files']
    assert len(rows)==len(proof['records'])==930
    by_key={x['key']:x for x in rows};old={x['key']:x for x in proof['records']}
    assert len(by_key)==len(old)==930 and set(by_key)==set(old)
    assert proof['accepted_native_sha256']==NATIVE_SHA and proof['all930_byte_exact_by_reused_prior_proof']
    assert proof['all_baseline_reference_full_raw_metrics_freshly_recomputed']
    assert proof['original_sample_positions_no_alignment_latencycompensation_shift_or_padding']
    for key,r in by_key.items():
        x=old[key];assert x['suite']==r['suite']and x['original_row_parameters_events_rate_block_file_identity_exact']
        assert x['before_reference']['all']['words']==2*r['frames']
        assert x['latency_metadata']==r['latency']
        assert expected[r['golden']]==r['golden_sha256']and expected[r['reference']]==r['reference_sha256']
    orders={field:sorted(by_key,key=lambda k:(-old[k]['before_reference']['all'][field],k))for field in('peak_FS','rms_FS')}
    ranks={field:{k:i+1 for i,k in enumerate(order)}for field,order in orders.items()}
    def witness(r):
        frame,ch=old[r['key']]['before_reference']['all']['peak_at_frame_channel']
        prior=[(i,e)for i,e in enumerate(r['events'])if e['frame']<=frame]
        return dict(absolute_frame=frame,channel_index_zero_based=ch,channel_name='LEFT'if ch==0 else'RIGHT',time_seconds=frame/r['rate'],time_exact_fraction=f"{frame}/{r['rate']}",frame_relative_to_live_input=frame-r['prefix'],seconds_relative_to_live_input=(frame-r['prefix'])/r['rate'],latest_preceding_requested_event=None if not prior else dict(index_zero_based=prior[-1][0],event=prior[-1][1],frames_after_request=frame-prior[-1][1]['frame']),meaning='Location of maximum absolute residual in complete raw recording; not signed sample values, onset or latency. No WAV samples were read.')
    def rankrow(key):
        r=by_key[key];m=old[key]['before_reference']['all'];w=witness(r)
        return dict(rank_peak=ranks['peak_FS'][key],rank_RMS=ranks['rms_FS'][key],key=key,suite=r['suite'],kind=r['kind'],family=r['family'],rate=r['rate'],block=r['block'],history=r['history'],scalar=r['scalar'],frames=r['frames'],prefix_frames=r['prefix'],duration_seconds=r['frames']/r['rate'],peak_error_FS=m['peak_FS'],RMS_error_FS=m['rms_FS'],reference_RMS_FS=m['reference_rms_FS'],relative_RMS_error_dB=m['relative_rms_db'],word_equal_count=m['equal_words'],total_words=m['words'],bitwise_exact=m['bitwise_exact'],peak_pass_1e_minus6=m['peak_pass'],count_above_1e_minus6=m['count_above_1e_minus6'],maximum_ordered_Float_distance=m['maximum_ordered_Float_distance'],peak_frame=w['absolute_frame'],peak_channel=w['channel_name'],peak_time_seconds=w['time_seconds'],initial_Output_Fatness_Color_Gain_json=json.dumps(r['initial'],separators=(',',':')),events_json=json.dumps(r['events'],separators=(',',':')),input_WAV=r['input'],H0_WAV=r['golden'],reference_WAV=r['reference'],expected_input_SHA256=expected[r['input']],expected_H0_SHA256=r['golden_sha256'],expected_reference_SHA256=r['reference_sha256'])
    for field,name in [('peak_FS','ALL930-RANKED-BY-PEAK.csv'),('rms_FS','ALL930-RANKED-BY-RMS.csv')]:
        with(OUT/name).open('x',newline='')as f:
            writer=csv.DictWriter(f,fieldnames=list(rankrow(orders[field][0])));writer.writeheader();writer.writerows(rankrow(k)for k in orders[field])
    recommended=[
      dict(role='largest_complete_peak_and_RMS_stress',key=orders['peak_FS'][0],reason='Largest accepted209 complete-record peak and RMS residual among all930; delayed rapid multi-control jumps including endpoint changes. Explicit posthoc worst case, not representative ordinary use.'),
      dict(role='ordinary_controls_reference_example',key='main-r48000-immediate/grid_F2_C2_G2/probe.wav',reason='Predefined centered control setting: 48k, block128, no automation, Fatness50%, Color50%, normalizedGain.5/native0dB. Chosen by ordinary control coordinates, not by maximizing or minimizing residual. Input is synthetic spectral/dynamic benchmark, not real music.'),
      dict(role='nonextreme_controls_known_lowColor_discrepancy',key='main-r96000-immediate/grid_F2_C1_G2/probe.wav',reason='Posthoc illustration of a substantial static discrepancy without endpointGain or automation: 96k, Fatness50%, Color25%, normalizedGain.5/native0dB. This is a known weak condition, not an average-case claim.'),
      dict(role='largest_static_grid_RMS_extreme_gain',key='main-r96000-immediate/grid_F4_C1_G4/probe.wav',reason='Largest static-grid complete RMS residual; Fatness100%, Color25%, normalizedGain1/native+36dB endpoint. Explicit high-Gain stress case.'),
    ]
    assert recommended[0]['key']==orders['rms_FS'][0]
    selected=sorted(set(orders['peak_FS'][:10]+orders['rms_FS'][:10]+[x['key']for x in recommended]))
    details={};manifest_pins={}
    for key in selected:
        r=by_key[key];manifest_details={}
        for role,path in r['manifests'].items():
            digest=sha(path);assert digest==expected[path]==r['latency'][role]['manifest_sha256'];manifest_pins[path]=digest
            manifest=read(path);assert manifest['sample_rate']==r['rate']and manifest['buffer_size']==r['block']and manifest['warmup_cycles']==0
            assert manifest['latency_compensation']is False
            assert same_map(manifest['normalized_parameters'],mapping(r['initial'],role))
            assert len(manifest['automation_events'])==len(r['events'])
            for a,e in zip(manifest['automation_events'],r['events']):assert a['frame']==e['frame']and same_map(a['parameters'],mapping(e['values'],role))
            files=[x for x in manifest['files']if x['file']==Path(r['input']).name];assert len(files)==1
            file=files[0];assert file['frames']==r['frames']and Path(file['input'])==Path(r['input'])and file['latency_samples']==0
            manifest_details[role]=dict(path=path,sha256=digest,plugin=manifest['plugin'],plugin_name=manifest['plugin_name'],plugin_version=manifest['plugin_version'],host=manifest['host'],normalized_parameters=manifest['normalized_parameters'],automation_events=manifest['automation_events'],actual_parameters=manifest['actual_parameters'],file_metadata=file,latency_compensation=False)
        details[key]=dict(record=r,full_raw_metrics=old[key]['before_reference'],proof_record=old[key],rank_peak=ranks['peak_FS'][key],rank_RMS=ranks['rms_FS'][key],duration_seconds=r['frames']/r['rate'],full_peak_witness=witness(r),input_expected_sha256=expected[r['input']],H0_expected_sha256=r['golden_sha256'],reference_expected_sha256=r['reference_sha256'],audio_hash_status='Inherited exact pinned file hashes only; no WAV bytes read/rehashed in this metadata stage. Root must verify/decode exact paths before plotting.',manifest_details=manifest_details,original_complete_samples_required=True)
    selection=dict(status='POSTHOC_COMPLETED_ACCEPTED209_METADATA_ONLY_SELECTION_NO_WAV_READ',selection_policy='All930 joined one-to-one by exact key; top10 descending complete peak/RMS with lexical-key tie break. Worst cases explicitly posthoc. All930 rankings retained. No runtime candidate selection and no fresh/heldout data access.',accepted_H0=dict(canonical_raw_source=str(raw),canonical_raw_sha256=RAW_SHA,native_artifact=str(NATIVE),native_sha256=NATIVE_SHA,proof_file=str(V15/'BASELINE-PARITY.json'),proof_sha256=EXPECTED['BASELINE-PARITY.json'],proof_alias='All accepted native209 output words alias pinned original actual raw/Desktop0.2.9 H2 golden recordings by existing exact proof.',wrapper_scope='Raw desktop/core with own Output float32.8 nominal0dB; enhanced MPC oversampling/AGC/Mix wrapper excluded.'),count=930,raw_stereo_words=proof['raw_stereo_words'],top10_by_complete_peak=[rankrow(k)for k in orders['peak_FS'][:10]],top10_by_complete_RMS=[rankrow(k)for k in orders['rms_FS'][:10]],recommended_charts=recommended,details=details,plot_policy='Root will plot actual original raw samples from frame0 to EOF at original positions/levels. No alignment, lag/gain fit, shift, padding, trim, normalization, correction trace or waveform change. Optional full-waveform min/max display envelopes or explicitly labelled local zoom must retain full-record context and must not become new primary metrics.',input_characterization='Synthetic 6s live +.5s tail: low-level stereo witnesses,20Hz-20kHz sweeps, stepped broadband noise, unilateral keys, hot noise, sparse +/− transients and release. No real music is present. Ordinary-control example does not imply average music/perceptual behavior.',units='FS residuals are absolute float-sample errors; relative_RMS_error_dB comes unchanged from completed metadata. No audibility/ABX conclusion. Complete peak witness is not physical latency.',no_candidate_outputs_or_new_reference_or_audio_decode_or_render=True,no_fresh72_offgrid32_C067_or_V17_reads=True)
    write('SELECTION.json',selection)
    pins={str(V15/n):EXPECTED[n]for n in EXPECTED};pins.update(manifest_pins);pins[str(raw)]=RAW_SHA;pins[str(NATIVE)]=NATIVE_SHA
    for path in [BENCH/'PROTOCOL.json',BENCH/'benchmark.py']:pins[str(path)]=sha(path)
    write('SOURCE-PINS.json',dict(status='READ_ONLY_METADATA_AND_ACCEPTED_ARTIFACT_PINS_NO_AUDIO_READ',files=pins,record_metadata_SHA256=EXPECTED['RECORDS.json'],inherited_audio_hashes_not_rehashed=True,selector_source_sha256=sha(__file__)))
    write('METADATA-JOIN.json',dict(status='PASS_EXACT930_METADATA_JOIN',rows=930,unique_keys=930,raw_stereo_words=proof['raw_stereo_words'],record_suite_identity_exact=True,per_record_word_count_equals_frames_times_two=True,all_row_parameters_events_identity_proof_flags_true=True,all_record_latency_metadata_equals_existing_proof=True,all_selected_manifest_hashes_initial_event_float_words_rate_block_frames_paths_and_no_compensation_verified=True,selected_detail_count=len(details),selected_manifest_count=len(manifest_pins),no_WAV_bytes_read=True,no_decoder_numerical_native_DSP_or_render_import=True))
    lines=['# Accepted Fatstack209 waveform selection — metadata only','', 'This is an explicit posthoc worst-case selection from all930 completed records. No waveform has been decoded or newly rendered. All930 peak/RMS rankings remain in the two CSV files.','', '| Example | Complete peak error FS | Complete RMS error FS | Relative RMS dB | Peak witness |','| --- | ---: | ---: | ---: | --- |']
    for item in recommended:
        d=details[item['key']];m=d['full_raw_metrics']['all'];w=d['full_peak_witness'];lines.append(f"| {item['role']} | {m['peak_FS']:.12g} | {m['rms_FS']:.12g} | {m['relative_rms_db']:.12g} | frame{w['absolute_frame']} {w['channel_name']}, {w['time_seconds']:.9g}s |")
    lines+=['', 'There are genuinely large residuals in the worst automation case and in some96k static low-Color settings. The centered48k example is much closer. These chosen records do not establish the distribution of real-music audibility. The corpus is synthetic; no real-music example is available in this930.','', 'SELECTION.json retains exact initial normalized controls, complete event vectors, rate/block/history/prefix, complete/per-channel/window metrics, original input/H0/reference paths and inherited hashes, full peak witness and source manifests. H0 is accepted raw209 only, proven byte-equivalent to the cached original actual Desktop0.2.9 recordings. The enhanced MPC wrapper and new composition candidate are outside this selection.','', 'Root should plot complete frame0…EOF raw data with original stereo positions and levels. No alignment, trimming, normalization, fitted gain/delay or correction. A labelled local zoom can explain a peak but does not replace the full waveform. Peak-error time is a residual witness, not measured latency.','']
    with(OUT/'README.md').open('x')as f:f.write('\n'.join(lines))
    files={str(p):sha(p)for p in sorted(OUT.iterdir())if p.is_file()}
    write('SELECTION-RECEIPT.json',dict(status='COMPLETE_READ_ONLY_METADATA_SELECTION_NO_AUDIO',files=files,all930_ranking_retained=True,accepted209_only=True,posthoc_worst_case_explicit=True,source_and_manifest_checks_pass=True,no_WAV_read_decode_render_alignment_gainfit_candidate_sealed_data_Git_or_device_action=True))
    print(json.dumps(dict(receipt=str(OUT/'SELECTION-RECEIPT.json'),receipt_sha256=sha(OUT/'SELECTION-RECEIPT.json'),selection_sha256=sha(OUT/'SELECTION.json'),selected_records=len(details),largest_peak=old[orders['peak_FS'][0]]['before_reference']['all']['peak_FS'],largest_RMS=old[orders['rms_FS'][0]]['before_reference']['all']['rms_FS']),indent=2))
if __name__=='__main__':main()
