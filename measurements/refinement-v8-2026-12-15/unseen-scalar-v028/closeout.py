#!/usr/bin/env python3
"""Read saved evidence only; add final text disposition/localization/manifest."""
from collections import Counter
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
RESULTS_SHA = '20b70f979fd46ee9a512d953e7674595d38e3917c5a4b8c9b7f2df8e731a1d41'
AFTER_SHA = '6baf38f2b5f90acbacb2ad869891db17cc94c6156c809d2dbadd395e68dfeda8'
RATE = 96000
FRAME = 155194
KEY = Path('main-96000-b128/F0_C0_G0/quiet_periodic_multitone.wav')
ROLES = ['reference', 'old-arm64', 'new-arm64', 'new-x86_64', 'native208']


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def write_new(path, text):
    with path.open('x') as stream:
        stream.write(text)


def word(value):
    return f'0x{int(np.float32(value).view(np.uint32)):08x}'


def load(path, rate):
    actual_rate, audio = wavfile.read(path)
    assert actual_rate == rate and audio.dtype == np.float32 and np.isfinite(audio).all()
    assert audio.shape == (round(2.65 * rate) + 29, 2)
    return audio


def main():
    assert sha(OUT / 'RESULTS.json') == RESULTS_SHA
    assert sha(OUT / 'CONTINUATION2-AFTER.json') == AFTER_SHA
    assert not (OUT / 'CHECKPOINT-MANIFEST.json').exists()
    # These checks read existing dependencies/outputs; no renderer is imported.
    for name in ['FROZEN-BEFORE.json', 'DRIVER-FROZEN-BEFORE.json',
                 'NATIVE-PREDICTIONS-FROZEN.json', 'CONTINUATION-FROZEN-BEFORE.json',
                 'CONTINUATION2-FROZEN-BEFORE.json', 'FROZEN-AFTER.json',
                 'CONTINUATION2-AFTER.json'] + [f'RENDER-{role}.json' for role in ROLES[:-1]]:
        for path, digest in read(OUT / name)['files'].items():
            assert sha(path) == digest, path
    results = read(OUT / 'RESULTS.json')
    assert sum(results['gates'].values()) == 8 and len(results['gates']) == 9
    assert results['all_declared_gates_pass'] is False
    assert len(results['regressions']) == 22
    arrays = {role: load(OUT / 'renders' / role / KEY, RATE) for role in ROLES}
    source_input = load(OUT / 'input-96000/quiet_periodic_multitone.wav', RATE)
    reference, old, new = [arrays[role] for role in ROLES[:3]]
    different = np.argwhere(reference.view(np.uint32) != new.view(np.uint32))
    assert different.tolist() == [[FRAME, 0]]
    assert word(reference[FRAME, 0]) == '0xb0439477'
    assert all(word(arrays[role][FRAME, 0]) == '0xb0439478' for role in ROLES[1:])
    assert all(arrays[role].tobytes() == new.tobytes() for role in ['new-x86_64', 'native208'])
    span = slice(FRAME - 8, FRAME + 9)
    assert np.array_equal(reference[span, 1].view(np.uint32), new[span, 1].view(np.uint32))
    floor_rows, audio_dependencies = [], [OUT / 'input-96000/quiet_periodic_multitone.wav']
    audio_dependencies += [OUT / 'renders' / role / KEY for role in ROLES]
    for rate in [44100, 48000, 96000]:
        suffix = Path(f'main-{rate}-b128/F0_C0_G0/digital_silence.wav')
        floor_path, own_path = OUT / 'renders/reference' / suffix, OUT / 'renders/new-arm64' / suffix
        floor, own = load(floor_path, rate), load(own_path, rate)
        assert set(np.unique(floor.view(np.uint32)).tolist()) == {0x219392ef, 0xa19392ef}
        assert np.all(own.view(np.uint32) == 0)
        floor_rows.append((rate, floor.size, float(np.min(floor)), float(np.max(floor))))
        audio_dependencies += [floor_path, own_path]
    rows = [
        '# Read-only localization of the remaining quiet-control word', '',
        'Saved condition: `main-96000-b128/F0_C0_G0/quiet_periodic_multitone.wav`; normalized Fatness 0, Color 0, nominal Gain 0 dB, Output 0 dB anchor, 96 kHz, host block 128, no automation or warmup.', '',
        f'Exactly one of 508,858 channel samples differs from reference, at zero-based frame {FRAME}, left channel (time {FRAME / RATE:.12g} s).', '',
        '| Role | Exact float32 word | Value widened to double |', '|---|---|---:|']
    for role in ROLES:
        rows.append(f'| {role} | `{word(arrays[role][FRAME, 0])}` | {float(arrays[role][FRAME, 0]):.17g} |')
    rows += ['',
             'The difference is one float32 ULP, 5.551115123125783e-17 FS. The complete recording RMS error is 7.781833435625239e-20 FS. The old and new implementations have the same word here, so this particular failure predates the scalar candidate.', '',
             'The following 17 samples include the required ±8-frame neighborhood. Left output values are shown without alignment, scaling, trimming or correction; hex columns are the raw IEEE 754 words.', '',
             '| Offset | Frame | Reference left | Old left | New left | Ref word | Old word | New word |',
             '|---:|---:|---:|---:|---:|---|---|---|']
    for frame in range(FRAME - 8, FRAME + 9):
        rows.append(f'| {frame-FRAME:+d} | {frame} | {float(reference[frame,0]):.17g} | {float(old[frame,0]):.17g} | {float(new[frame,0]):.17g} | `{word(reference[frame,0])}` | `{word(old[frame,0])}` | `{word(new[frame,0])}` |')
    rows += ['',
             'At the affected frame the input L/R values are '
             f'{float(source_input[FRAME,0]):.17g}/{float(source_input[FRAME,1]):.17g} FS. '
             f'The reference right output is {float(reference[FRAME,1]):.17g} FS (`{word(reference[FRAME,1])}`), exactly equal to new right. '
             f'The minimum stereo input max(|L|,|R|) within this neighborhood is {float(np.min(np.max(np.abs(source_input[span]),axis=1))):.17g} FS. '
             'Thus the left output is near its zero crossing while the stereo input and right output remain active. All 17 right-channel words match, and the other 16 left words match. New Intel and native208 equal new ARM throughout the complete recording.', '',
             'Separate literal-silence controls provide measured floor context:', '',
             '| Rate | Reference channel samples | Minimum | Maximum | New ARM |', '|---:|---:|---:|---:|---|']
    for rate, count, minimum, maximum in floor_rows:
        rows.append(f'| {rate} | {count} | {minimum:.17g} | {maximum:.17g} | literal positive zero |')
    rows += ['',
             'Every reference silence word is either `0x219392ef` or `0xa19392ef` (±1.000000045813705e-18 FS). This is separate observed context; saved outputs do not establish whether that floor causes the isolated quiet-word difference. No floor correction, model change, new prediction, rerender or parameter change was made.', '',
             '| Read-only dependency | SHA256 |', '|---|---|']
    rows += [f'| `{path.relative_to(OUT)}` | `{sha(path)}` |' for path in audio_dependencies]
    rows += ['', 'This note was derived exclusively from the frozen saved WAVs. Source, plans, flags, predictors and raw scoring remain unchanged.', '']
    write_new(OUT / 'QUIET-WORD-LOCALIZATION.md', '\n'.join(rows))
    disposition = [
        '# Final disposition of the fresh scalar v0.2.8 cohort', '',
        '**Eight of nine declared gates pass. This cohort does not accept or promote the candidate as a full sample match.** '
        'The candidate remains an isolated measured precision improvement; no product source, installed plugin or MPC artifact was promoted by this study.', '',
        'The failed gate required all three quiet F0/C0/G0 reference comparisons to be bitwise exact. The 44.1 kHz and 48 kHz recordings are exact. At 96 kHz one left-channel word differs by one ULP (5.551115123125783e-17 FS); the old implementation has the same word as the candidate. The complete raw recording and ±8-frame localization remain retained in `QUIET-WORD-LOCALIZATION.md`.', '',
        'All 102 actual new ARM recordings equal the previously published native208 predictions exactly. All 102 actual Intel recordings equal ARM exactly: 33,901,536 channel words per comparison. All 24 own-product silence controls are numerically zero. These checks establish this cohort\'s predictor and architecture agreement; they do not establish reference identity.', '',
        'Main-audio mean recording RMS error improves strictly at all three rates. Primary worst maxima stay within the declared 1e-6 FS regression bound, and static Color 0 tolerance-pass counts remain 9→9, 13→13, 13→13. All 22 per-case regressions remain reported (19 main, 3 reused odd). Main, silence and reused odd conditions remain separate in `RESULTS.json` and `REFERENCE-SUMMARY.csv`.', '',
        '**Large combined Color/automation residuals remain the priority.** The main bus/chirp/impulse combined-events condition retains these full-recording errors:', '',
        '| Rate | Worst raw absolute error, FS | Raw recording RMS error, FS |', '|---:|---:|---:|']
    for rate in [44100,48000,96000]:
        item = next(row for row in results['records'] if row['rate']==rate and row['suite']=='main' and row['case']=='combined_events' and row['probe']=='bus_chirp_impulses.wav')
        score = item['reference_accuracy']['new-arm64']
        disposition.append(f'| {rate} | {score["max_abs_error"]:.17g} | {score["rmse"]:.17g} |')
    disposition += ['',
        'Every score uses the complete raw stereo float32 recording, including startup, events, quiet interval and reentry. No alignment, gain fit, output scaling, warmup or trimmed samples were used. The microscopic quiet-word remainder is not solved here, and the large automation residuals prevent a broad exact-match claim.', '',
        'Two verifier failures are preserved. First, a double-relative peak check was stricter than public JUCE JSON decimal serialization; the separately frozen continuation instead requires the exact saved peak float32 word. Second, public VST3 actual-parameter metadata reflects the host\'s requested-value cache rather than the core SDK roundtrip; a second separately frozen continuation requires exact requested public float32 words. Both original failures, original driver and locks, successful host attempts, minimal diffs, public JUCE source provenance and licenses remain retained. All existing reference and baseline audio was reused without rerendering. Native DSP mapping, candidate audio, plans, scoring and acceptance gates were unchanged.', '',
        'Independent read-only review reproduced all 102 raw record metrics and hashes, 60 summary rows, 120 actual manifests, all 22 regressions and 829 unique dependency/evidence hashes. The honest outcome remains 8/9, with no full-match or promotion claim.', '',
        f'`RESULTS.json` SHA256: `{RESULTS_SHA}`', '',
        'The original automatically generated `REPORT.md` remains unchanged because it was already frozen. This additive disposition is the final interpretation. `CHECKPOINT-MANIFEST.json` selects regular source/text evidence only; audio, binary arrays, compiled libraries and symlinks remain local and are represented by their existing provenance hashes. Completed cohort files are immutable after this closeout.', '']
    write_new(OUT / 'FINAL-DISPOSITION.md', '\n'.join(disposition))
    # Include original licenses alongside the private own-source/framework copies.
    license_sources = [(ROOT.parent / 'mpc-plugin-builder-sdk/LICENSE', OUT / 'native208-build/framework/LICENSE'),
                       (OUT.parent / 'scalar-candidate/project/LICENSE', OUT / 'native208-build/LICENSE')]
    for source, destination in license_sources:
        with destination.open('xb') as stream:
            stream.write(source.read_bytes())
    allowed_suffixes = {'.py','.json','.md','.csv','.patch','.cpp','.h','.log'}
    selected, sizes, excluded = {}, {}, Counter()
    for path in sorted(OUT.rglob('*')):
        if path.is_symlink():
            excluded['symlink'] += 1
        elif path.is_file():
            if path.suffix in allowed_suffixes or path.name == 'LICENSE':
                data = path.read_bytes()
                assert b'\0' not in data and data.decode('utf-8') is not None
                relative = str(path.relative_to(OUT))
                selected[relative], sizes[relative] = sha(path), len(data)
            else:
                excluded[path.suffix or 'other'] += 1
    required = ['driver.py','continuation.py','continuation2.py','PRIMARY-DRIVER-FAILURE.json',
                'SECOND-VERIFIER-FAILURE.json','DRIVER-FROZEN-BEFORE.json','CONTINUATION-FROZEN-BEFORE.json',
                'CONTINUATION2-FROZEN-BEFORE.json','public-juce-formatter/LICENSE.md',
                'public-juce-host-cache/LICENSE.md','native208-build/framework/LICENSE','native208-build/LICENSE',
                'REPORT.md','FINAL-DISPOSITION.md','QUIET-WORD-LOCALIZATION.md','closeout.py']
    assert all(name in selected for name in required)
    assert not any(Path(name).suffix in {'.wav','.npy','.npz','.dylib','.so','.a'} for name in selected)
    manifest = {'status':'CLOSED_IMMUTABLE_SOURCE_TEXT_CHECKPOINT', 'root':str(OUT),
                'scope':'Regular UTF8 source/text only. No audio, binary arrays, compiled libraries or symlinks selected.',
                'disposition':'8/9 declared gates; no full reference match or promotion. One preexisting96kHz quiet word remains different; large Color/automation residuals remain priority.',
                'file_count':len(selected),'total_bytes':sum(sizes.values()),'files':selected,'sizes':sizes,
                'required_preserved_evidence':required,'excluded_local_files':dict(excluded),
                'license_provenance':[{'source':str(source),'copy':str(destination.relative_to(OUT)), 'sha256':sha(source)} for source,destination in license_sources],
                'original_results_sha256':RESULTS_SHA, 'original_after_sha256':AFTER_SHA,
                'original_report_preserved':True,'no_model_audio_parameter_or_scoring_changes':True,
                'self_excluded_to_avoid_recursive_hash':True}
    write_new(OUT / 'CHECKPOINT-MANIFEST.json', json.dumps(manifest,indent=2,allow_nan=False)+'\n')
    print(json.dumps({'status':manifest['status'],'file_count':len(selected),'total_bytes':sum(sizes.values()),
                      'manifest_sha256':sha(OUT/'CHECKPOINT-MANIFEST.json'),'excluded':dict(excluded)},indent=2))


if __name__ == '__main__':
    main()
