#!/usr/bin/env python3
"""Close the reused native-only cohort without editing its frozen instrument."""
import driver as d


def main():
    lock = d.check()
    d.verify_outputs()
    result = d.old.read(d.OUT / 'RESULTS.json')
    quiet = [r for r in result['records'] if r['family'] == 'quiet-events']
    assert result['all_gates_pass'] and result['regressions_any_metric_count'] == 0
    assert all(r['H2_native_vs_reference']['audio_bytes_equal'] for r in quiet)
    text = '\n'.join([
        '# Known64 native H2 selection check', '',
        'All5 predeclared gates pass, with zero regressions. Sixteen H2 native',
        'predictions were frozen before scoring against unchanged historical H1',
        'and reference recordings. This is reused selection evidence only; there',
        'is no new actual H2 or reference audio and no claim of fresh validation.', '',
        'Both quiet off-grid automation recordings now match reference bit for bit',
        'over2,880,000float32 channel words combined. Their prior H1 RMS errors were',
        '2.740632850665101e−8 and2.8243750356425883e−8FS; H2 errors are zero.',
        'All10 static anchors remain byte-identical to H1. All four hot outputs',
        'are also unchanged, including their unresolved reference residuals.', '',
        'No source, old output, plan, guard, threshold or closed64 failure was',
        'changed. Full raw startup, transitions, automation and tails were scored.', ''])
    with (d.OUT / 'REPORT.md').open('x') as stream:
        stream.write(text)
    files = [p for p in sorted(d.OUT.rglob('*')) if p.is_file() and p.suffix != '.wav']
    audio = list(sorted((d.OUT / 'renders').rglob('*.wav')))
    assert len(audio) == 16
    d.dump(d.OUT / 'CHECKPOINT-MANIFEST.json', {
        'status': 'CLOSED_KNOWN64_NATIVE_ONLY_ALL5_GATES_PASS_NO_REGRESSIONS',
        'freeze_sha256': d.sha(d.OUT / 'FROZEN-BEFORE.json'),
        'predictions_sha256': d.sha(d.OUT / 'PREDICTIONS-FROZEN.json'),
        'results_sha256': d.sha(d.OUT / 'RESULTS.json'), 'frozen_dependency_files_verified': len(lock['files']),
        'new_native_outputs': 16, 'new_actual_or_reference_outputs': 0,
        'source_text_files_count': len(files), 'source_text_bytes': sum(p.stat().st_size for p in files),
        'source_text_files': {str(p.relative_to(d.OUT)): {'sha256': d.sha(p), 'bytes': p.stat().st_size} for p in files},
        'audio_files': {str(p.relative_to(d.OUT)): {'sha256': d.sha(p), 'bytes': p.stat().st_size} for p in audio},
        'not_fresh_not_actual_H2_not_promotion': True,
        'prior64_cohort_and_all_failures_unchanged': True})
    print('Knowncloseout:', d.sha(d.OUT / 'CHECKPOINT-MANIFEST.json'))


if __name__ == '__main__':
    main()
