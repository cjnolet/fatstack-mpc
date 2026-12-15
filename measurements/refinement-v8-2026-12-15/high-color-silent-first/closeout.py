#!/usr/bin/env python3
"""Add source/text closeout from frozen results; no renders, fitting or changes."""
from collections import Counter
import hashlib
import json
import os
from pathlib import Path

import numpy as np

OUT=Path(__file__).resolve().parent
FREEZE_SHA='fcc4748b4d13c6d4b53f8ba272ef95cdbf8c646454d15154421befccb9811bba'
REPEAT_SHA='bebc04bd7682276da7c5f16a4f4927ec93b34660f5e53810c864f36f91ca0d30'
RESULT_SHA='303fe71b64a8929fc6eee1a6b9b4ef69063f089c2d5e7fa6125a9cac5c3d7d5e'


def sha(path):
    result=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):result.update(block)
    return result.hexdigest()


def read(path):return json.loads(path.read_text())
def write_new(path,text):
    with path.open('x') as stream:stream.write(text)
def dump(path,value):write_new(path,json.dumps(value,indent=2,allow_nan=False)+'\n')


def main():
    assert sha(OUT/'FROZEN-BEFORE.json')==FREEZE_SHA
    assert sha(OUT/'REPEATABILITY-FROZEN-BEFORE.json')==REPEAT_SHA
    assert sha(OUT/'RESULTS.json')==RESULT_SHA
    results=read(OUT/'RESULTS.json')
    repeat=read(OUT/'C0-REPEATABILITY.json')
    assert results['actual_outputs']==44 and results['native_outputs']==28
    assert len(results['primary_raw'])==16 and len(results['native_only_cold_scores'])==12
    assert len(results['reference_history_intervention'])==16
    assert len(results['guards'])==24 and len(results['fits'])==18
    assert len(results['transfer_records'])==216 and len(results['reference_transfer_history_contrasts'])==72
    assert all(row['bitwise_equal'] for row in results['native_actual_checks'])
    assert all(row['complete_raw']['audio_bytes_equal'] for row in repeat['rows'])
    files={};components={}
    for name in ['FROZEN-BEFORE.json','REPEATABILITY-FROZEN-BEFORE.json',
                 'NATIVE-PREDICTIONS-FROZEN.json','RENDER-fatstack.json','RENDER-reference.json']:
        data=read(OUT/name);component=data['files'];components[name]=len(component)
        for path,digest in component.items():
            assert path not in files or files[path]==digest,path
            files[path]=digest
        files[str(OUT/name)]=sha(OUT/name)
    for path,digest in files.items():assert sha(path)==digest,path
    for path,target in read(OUT/'FROZEN-BEFORE.json')['input_symlinks'].items():assert os.readlink(path)==target
    actual_paths=list((OUT/'renders/fatstack').rglob('*.wav'))+list((OUT/'renders/reference').rglob('*.wav'))
    native_paths=list((OUT/'renders/native208').rglob('*.wav'))
    assert len(actual_paths)==44 and len(native_paths)==28
    assert not list(OUT.rglob('*.tmp.wav')) and not list(OUT.glob('*FAILURE*.json'))
    strict={window:{'exact':sum(next(x for x in g['power2'] if x['window']==window)['bitwise_equal'] for g in results['guards']),
                    'groups':len(results['guards'])} for window in ['complete','live','first128','first4096','live2_4','live10_12','live14_22']}
    text=['# High-Color silent-first identification', '',
          'The bounded experiment completed all 44 actual recordings and 28 prepublished native predictions. All 16 actual raw208 silent-first outputs match native predictions exactly. No target law, correction, lookup table or production candidate was selected.', '',
          'Complete 30-second raw actual-baseline/reference comparisons pass 1e-6 FS in 15 of 16 conditions. The remaining case is Color .5/full at 96 kHz, with maximum error 1.259148120880127e-6 FS. These are identification results, not a full-match or promotion claim.', '',
          'Counts are 16 actual baseline silent-first, 16 actual reference silent-first, and 12 actual reference immediate positive-Color recordings. Four frozen reference C0 cold controls are reused. Native predictions include the 16 silent-first conditions and 12 cold positive-Color conditions; the latter have no new actual baseline counterpart.', '',
          'The first eight seconds of every silent-first input are literal positive digital zero. The next 22 seconds are the unchanged dense input bytes used for immediate recordings. Fatness 0, Gain 0 dB, and Color 0/.5/.75/1 are fixed before preparation; there is no warmup, parameter event, early guard or input retune.', '',
          'The following primary scores average the full/half recording RMS errors and retain the larger raw maximum. All prefix, startup, live audio and tail samples remain included.', '',
          '| Rate | Color | Mean complete raw RMS, FS | Worst raw maximum, FS | Passes ≤1e-6 |',
          '|---:|---:|---:|---:|---:|']
    for rate in [48000,96000]:
        for color in [0.,.5,.75,1.]:
            rows=[row['complete_raw'] for row in results['primary_raw'] if row['rate']==rate and row['color']==color]
            text.append(f'| {rate} | {color:g} | {np.mean([r["rmse"] for r in rows]):.12g} | {max(r["max_abs_error"] for r in rows):.12g} | {sum(r["passes_1e_minus6"] for r in rows)}/2 |')
    text+=['',
           'Every observational guard passes. The largest output peak is 0.05801855027675629 FS, well below the fixed .5 FS guard. All 64-frame live activity checks pass. All 24 live, first-128, first-4096 and held-window full/half comparisons are bitwise exact after the declared factor of two. Complete-record equality is 16/24: the eight reference silent-first prefixes retain the amplitude-independent ±1e-18 floor and fail exact power-of-two equality. These failures remain in the data.', '',
           'All four new C0 reference recordings reproduce their prior complete silent-first recordings bit for bit. Their complete 22-second live suffixes also equal the reused immediate C0 controls exactly. Positive Color retains measured cold/silent differences. Complete onset-intervention maxima reach about .0261 FS and include startup; they are distinct from the held transfer contrasts below.', '',
           '| Rate | Color | Cold fitted pole frequency, Hz | Silent-first fitted pole frequency, Hz | Held 14–22 s maximum amplitude difference, dB | Maximum phase difference, degrees |',
           '|---:|---:|---:|---:|---:|---:|']
    for rate in [48000,96000]:
        for color in [.5,.75,1.]:
            cold=next(row['free_fit'] for row in results['fits'] if row['product']=='reference' and row['suite']=='cold' and row['rate']==rate and row['color']==color)
            silent=next(row['free_fit'] for row in results['fits'] if row['product']=='reference' and row['suite']=='silent' and row['rate']==rate and row['color']==color)
            rows=[row for row in results['reference_transfer_history_contrasts'] if row['rate']==rate and row['color']==color and row['live_start']==14]
            text.append(f'| {rate} | {color:g} | {cold["pole_natural_frequency_hz"]:.12g} | {silent["pole_natural_frequency_hz"]:.12g} | {max(r["silent_first_vs_immediate_max_amplitude_db"] for r in rows):.12g} | {max(r["silent_first_vs_immediate_max_phase_degrees"] for r in rows):.12g} |')
    text+=['',
           'The generic five-coefficient fits converge with full rank, stable poles and no active bounds. Jacobian condition numbers span approximately 12.67–19.99. The fixed physical frequency bounds are 5 through min(18000,.45×rate), with the previously declared damping/numerator bounds and one nominal initialization. No b1=a1 constraint, C0 fit, adaptive restart, fitted output gain or bandwidth search was introduced.', '',
           'Primary fits use left/full live 14–22 seconds. Other time/channel/half measurements and six correlated full-level fits retain covariance and variability. The 18 primary fits, 216 transfer rows and 72 history-transfer contrasts remain in RESULTS.json. Fitted pole frequencies and coefficients are conditional effective transfers. Waiting eight seconds does not prove that they are intended internal targets: updates during sleep, first-wake handling, coefficient accumulation and audio-state rounding remain possible contributors. DC is extrapolated, and nearest float words are diagnostics only.', '',
           'The 12 native-only cold positive-Color predictions have mean complete raw RMS error 2.191939923877904e-7 FS and worst raw maximum 0.00017263460904359818 FS against reference. They remain explicitly separate from actual-baseline accuracy. No data were aligned, scaled, normalized, gain-fitted or trimmed.', '',
           'The original dependency freeze and separately frozen C0 repeatability supplement preceded every new native or actual output. All source, inputs, plans, fitter bounds, artifacts and scoring remain unchanged. No reserved .067 output or impulse complement was rendered.', '',
           f'RESULTS.json SHA256: `{RESULT_SHA}`', '',
           'FINAL-HASH-AUDIT.json records the retained dependency/output audit. CHECKPOINT-MANIFEST.json selects regular source/text evidence only; all audio and input symlinks remain local with provenance hashes.', '']
    write_new(OUT/'REPORT.md','\n'.join(text))
    audit={'status':'ALL_FROZEN_DEPENDENCIES_AND_OUTPUT_RECEIPTS_REVERIFIED_UNCHANGED',
           'unique_dependency_output_hashes_verified':len(files),'component_file_counts':components,
           'actual_WAVs':44,'native_WAVs':28,'input_symlinks':8,'temporary_WAVs':0,
           'technical_execution_failure_records':0,'native_actual_bitwise_recordings':16,
           'raw_primary_tolerance_passes':sum(row['complete_raw']['passes_1e_minus6'] for row in results['primary_raw']),
           'raw_primary_conditions':16,'strict_power_two_diagnostics':strict,
           'all_observational_guard_gates':results['observational_guard_gates'],
           'C0_complete_repeatability_comparisons':4,
           'all_C0_complete_repeatability_bitwise_equal':True,
           'original_freeze_sha256':FREEZE_SHA,'repeatability_pre_audio_freeze_sha256':REPEAT_SHA,
           'results_sha256':RESULT_SHA,'no_model_candidate_or_correction':True}
    dump(OUT/'FINAL-HASH-AUDIT.json',audit)
    artifact_paths=[OUT/name for name in ['RESULTS.json','SUMMARY.json','C0-REPEATABILITY.json','REPORT.md',
        'FINAL-HASH-AUDIT.json','FROZEN-BEFORE.json','REPEATABILITY-FROZEN-BEFORE.json',
        'NATIVE-PREDICTIONS-FROZEN.json','RENDER-fatstack.json','RENDER-reference.json']]
    dump(OUT/'FROZEN-AFTER.json',{'all_frozen_sources_inputs_artifacts_and_scoring_unchanged':True,
        'all_native_actual_and_reused_control_hashes_verified':True,
        'files':{str(path):sha(path) for path in artifact_paths}})
    selected,sizes,excluded={}, {}, Counter()
    for path in sorted(OUT.rglob('*')):
        if path.is_symlink():excluded['symlink']+=1
        elif path.is_file():
            if path.suffix in {'.py','.json','.md','.log','.csv','.patch'}:
                data=path.read_bytes();assert b'\0' not in data;data.decode('utf-8')
                selected[str(path.relative_to(OUT))]=sha(path);sizes[str(path.relative_to(OUT))]=len(data)
            else:excluded[path.suffix or 'other']+=1
    dump(OUT/'CHECKPOINT-MANIFEST.json',{'status':'CLOSED_SOURCE_TEXT_IDENTIFICATION_NO_PROMOTION',
        'root':str(OUT),'file_count':len(selected),'total_bytes':sum(sizes.values()),'files':selected,'sizes':sizes,
        'scope':'Regular UTF8 source/text only; no audio, binary arrays, libraries or symlinks selected.',
        'excluded_local_files':dict(excluded),'original_freeze_sha256':FREEZE_SHA,
        'results_sha256':RESULT_SHA,'no_frozen_files_changed':True,'no_source_candidate_or_promotion':True,
        'self_excluded_to_avoid_recursive_hash':True})
    print(json.dumps({'manifest_sha256':sha(OUT/'CHECKPOINT-MANIFEST.json'),
        'selected_source_text_files':len(selected),'selected_bytes':sum(sizes.values()),
        'unique_hashes_verified':len(files),'excluded':dict(excluded)},indent=2))


if __name__=='__main__':main()
