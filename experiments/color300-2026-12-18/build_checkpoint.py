"""Build a compact, coefficient-free public summary from local research evidence."""
from pathlib import Path
from collections import Counter
import gzip
import hashlib
import json
import shutil
import numpy as np

S = Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v27-2026-12-18/hundred-agents-round3')
O = Path(__file__).resolve().parent
cache = {}

def load(p):
    return json.loads(p.read_text())

def sha(p):
    p = Path(p)
    stat = p.stat()
    key = str(p), stat.st_size, stat.st_mtime_ns
    if key not in cache:
        with p.open('rb') as f:
            cache[key] = hashlib.file_digest(f, 'sha256').hexdigest()
    return cache[key]

def save(name, data):
    (O/name).write_text(json.dumps(data, indent=2, allow_nan=False)+'\n')

first_notes = {
 1: 'Actual-main, active-checkout and frozen-R3 baseline audit; physical Gain overlap distinguished.',
 2: 'Arithmetic realization/provenance review and bounded owned-kernel controls; no unique private implementation inferred.',
 3: 'Corrected observed-C0 coordinate audit and twelve-condition causal capture preparation; Root performed reference capture.',
 4: 'All six HP1/HP2/Color stage orders screened on 103 complete fixtures; no candidate passed.',
 5: 'Normalized Gain range and saved-state audit found concrete transport and near-zero legacy-state issues.',
 6: 'Color placement after Gain/compression/limiter screened on 103 complete fixtures; no replacement passed.',
 7: 'Owned native Gain mapping/state correction; separate Color deficiency remains.',
 8: 'Independent analysis of twelve public causal captures; repeat and latency guards passed.',
 9: 'Bounded exact Float/FMA stationary membership in the corrected public-C0 coordinate; conditional result only.',
 10: 'Large-pulse causal tomography; activity/makeup confound discovered and retained as a failed acquisition.',
 11: 'History endpoint, activity gate and normalization variants; no all-history analytical controller found.',
 12: 'Gain-only desktop mapping and state-preservation candidate; subsequently integrated with product validation.',
 13: 'Independent audit of failed large-pulse acquisition; block activity effect must not be interpreted as transport delay.',
 14: 'Recovery controls and coordination of 86 actual numbered leaf agents, plus supplementary conditional arithmetic studies.',
}

launch = load(S/'014/LAUNCHES.json')['entries']
done = load(S/'014/COMPLETION.json')['entries']
audit = load(S/'014/FINAL-AUDIT.json')
assert len(launch) == len(done) == 86
assert {r['number'] for r in launch} == {r['number'] for r in done} == set(range(15,101))
assert len({r['agent'] for r in launch}) == 86
bydone = {r['number']: r for r in done}
bylaunch = {r['number']: r for r in launch}
allpins = {}
workers = []
archives = []

def add_pins(mapping):
    for path, expected in mapping.items():
        if not Path(path).is_absolute():
            path = str(S.parents[2]/path)
        assert path not in allpins or allpins[path] == expected, path
        allpins[path] = expected

for n in range(1,101):
    d = S/f'{n:03}'
    p = d/'RESULT.json'
    q = load(p)
    entry = {
      'number': n,
      'local_result_path': str(p),
      'result_sha256': sha(p),
      'result_bytes': p.stat().st_size,
      'product_candidate_for_Color': False,
      'source_role': 'root-delegated scientist' if n < 14 else ('coordinator and scientist' if n == 14 else 'independent per-record scientist/reviewer'),
    }
    if n <= 14:
        entry['scope'] = first_notes[n]
        entry['recorded_status'] = q.get('status', q.get('scientific_status', q.get('scientific_pass', 'see local result')))
    else:
        launchrow, donerow = bylaunch[n], bydone[n]
        assert entry['result_sha256'] == donerow['result_sha256']
        assert sha(d/'REPORT.md') == donerow['report_sha256']
        assert sha(d/'REVIEW.json') == donerow['review_sha256']
        assert q['worker'] == n and q['key'] == launchrow['key'] == donerow['key']
        assert q['technical_pass'] and q['source_data_pins_reverified']
        entry.update({
          'task_key': q['key'], 'Color_normalized': q['color'],
          'known_Gain_scalar': q['scalar'], 'probe': q['probe'],
          'recorded_status': q['scientific_status'],
          'technical_pass': q['technical_pass'],
          'agent': launchrow['agent'], 'launched_at': launchrow['recorded_at'],
          'completed_at': donerow['recorded_at'],
          'report_sha256': sha(d/'REPORT.md'), 'review_sha256': sha(d/'REVIEW.json'),
          'final_receipt_sha256': sha(d/'FINAL-PINS.json'),
          'late_observed_coordinate_scores': q['coordinate_late'],
          'raw_reference_sha256': q['full_reference_raw_sha256'],
          'raw_native_sha256': q['full_native_raw_sha256'],
        })
        add_pins(load(d/'FROZEN-BEFORE.json')['files'])
        add_pins(load(d/'FINAL-PINS.json')['files'])
        if q['color'] > 0:
            assert q['source_known_control']['passed']
            assert q['reference_search']['member_exists_in_declared_domain']
            assert all(x['autonomous_all_late']['unequal_words'] == 0 for x in q['checks'])
            entry['source_known_recovery_control_passed'] = True
            entry['complete_conditioned_validation_from_reset'] = False
            archive = q['conditioned_archive']; ap=Path(archive['path'])
            assert sha(ap) == archive['sha256']
            with gzip.open(ap,'rb') as f:
                x=np.load(f,allow_pickle=False)
            assert x.dtype == np.float32 and x.shape == (137535,2) and np.isfinite(x).all()
            assert hashlib.sha256(x.tobytes()).hexdigest() == archive['raw_sha256']
            archives.append({'number': n, 'local_path': str(ap), 'sha256': sha(ap), 'raw_sha256':archive['raw_sha256'], 'Float_words':int(x.size)})
        else:
            entry['full_raw_native_R3_reference_scores'] = q['full_native_reference']
            assert q['full_native_reference']['unequal_words'] == 0
    workers.append(entry)

leaf_pin_count = len(allpins)
assert leaf_pin_count == audit['source_data_and_output_pins_verified'] == 757
assert len(archives) == audit['conditioned_archives_verified'] == 72
assert sum(r['Float_words'] for r in archives) == audit['conditioned_archived_Float_words'] == 19805040
for r in audit['case_receipts']:
    assert sha(S/f'{r["number"]:03}'/'FINAL-PINS.json') == r['receipt_sha256']
for name in ['014/FINAL-PINS.json','014/tail-bias/FINAL-PINS.json','014/static-initial/FINAL-PINS.json','014/color15/FINAL-PINS.json','014/color-decay/FINAL-PINS.json']:
    add_pins(load(S/name)['files'])
for path, expected in allpins.items():
    assert sha(path) == expected, path

supplemental = []
for relative in ['014/RESULT.json','014/FINAL-AUDIT.json','014/FINAL-PINS.json','014/PUBLIC-SUMMARY.md',
 '014/tail-bias/REPORT.md','014/tail-bias/CORPUS-RESULT.json','014/tail-bias/HELD-RESULT.json',
 '014/static-initial/RESULT.json','014/color15/RESULT.json','014/color-decay/SUMMARY.json',
 'ROOT-PULSE/CAPTURE-SUMMARY.json','ROOT-PULSE/HELD-WITNESS-RESULT.json',
 'ROOT-TOMOGRAPHY/CAPTURE-SUMMARY.json','ROOT-STATIC-COLOR/CAPTURE-SUMMARY.json',
 'ROOT-CALIBRATION/AUDIO-RESULT.json','ROOT-NORMALIZATION-CALIBRATION/RESULT.json',
 'ROOT-SNAP-CALIBRATION/RESULT.json','ROOT-SNAP-NODES/AUDIO-RESULT.json','ROOT-UNITY/AUDIO-RESULT.json']:
    p=S/relative
    assert p.exists(), p
    supplemental.append({'local_path':str(p),'sha256':sha(p),'bytes':p.stat().st_size})

screens=[]
for relative in ['ROOT-CALIBRATION/AUDIO-RESULT.json','ROOT-SNAP-NODES/AUDIO-RESULT.json','ROOT-UNITY/AUDIO-RESULT.json']:
    q=load(S/relative)
    # Explicit whitelist: only full audio errors and source-known control outcomes.
    screens.append({'source_result':relative,'sha256':sha(S/relative),
      'technical_pass':q['technical_pass'],'accepted':q['accepted'],
      'source_pins_verified':q['source_pins_verified'],
      'full_processor_oracle_controls':q['full_processor_oracle_controls'],
      'results':q['results']})

save('WORKERS.json',{'study':'third 100-worker Color investigation','numbered_result_count':100,'actual_leaf_journal_count':86,'workers':workers})
save('SOURCE-DATA-PINS.json',{'hash_algorithm':'SHA-256','leaf_union_verified_count':leaf_pin_count,'all_included_pins_independently_verified':True,'local_files':allpins,'publication_note':'Hashes identify local evidence; audio, binaries, buffers and measured coefficient tuples are omitted.'})
save('EVIDENCE.json',{'source_study_root':str(S),'main_product_commit':'43b23c1ae21864eeb88bda70cef6942a70e03935','status':'Color mismatch remains unresolved; no candidate promoted',
 'audit':{'numbered_result_count':len(workers),'distinct_leaf_agents_launched_and_completed':86,'first_scientists_and_coordinator':14,
 'leaf_pin_union_verified':leaf_pin_count,'total_pins_verified_including_supplemental':len(allpins),'conditioned_archives_verified':len(archives),
 'conditioned_archived_Float_words_roundtrip_checked':sum(r['Float_words'] for r in archives),
 'leaf_status_counts':dict(Counter(w['recorded_status'] for w in workers[14:]))},
 'receipt_files':supplemental,'local_archives':archives,'no_audio_binary_or_measured_coefficients_in_public_checkpoint':True})
save('AUDIO-SCREENS.json',{'purpose':'Rejected autonomous analytical candidate screens; results are retained rather than promoted','screens':screens})
shutil.copyfile(S/'014/kernel.cpp',O/'conditional_float_kernel.cpp')
for relative in ['014/PUBLIC-SUMMARY.md','014/tail-bias/REPORT.md','014/static-initial/REPORT.md','014/color15/REPORT.md','014/color-decay/REPORT.md']:
    name={'014/PUBLIC-SUMMARY.md':'COORDINATOR-SUMMARY.md','014/tail-bias/REPORT.md':'CONDITIONAL-FORCING.md','014/static-initial/REPORT.md':'INITIAL-COLOR.md','014/color15/REPORT.md':'COLOR15.md','014/color-decay/REPORT.md':'DECAY-PROVENANCE.md'}[relative]
    shutil.copyfile(S/relative,O/name)
print(json.dumps({'technical_pass':True,'workers':len(workers),'leaf_pins':leaf_pin_count,'all_pins':len(allpins),'archives':len(archives),'supplemental_results':len(supplemental),'output':str(O)}))
