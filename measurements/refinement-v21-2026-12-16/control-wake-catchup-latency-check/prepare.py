"""108 original recordings / 54 onset pairs: metadata-only H3 adapter prep."""
from pathlib import Path
import ast
import difflib
import hashlib
import json

OUT=Path(__file__).resolve().parent
V20=OUT.parent.parent/'refinement-v20-2026-12-16'
OLD=V20/'control-wake-recovery-extras'
H3=OUT.parent/'control-wake-catchup'
sources={}


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path):
    sources[str(path)]=sha(path);return json.loads(Path(path).read_text())
def dump(path,value):
    with path.open('x')as f:f.write(json.dumps(value,indent=2,allow_nan=False)+'\n')


original=read(OLD/'RECORDS.json');rows=[r for r in original['records']if r['suite']=='latency54']
assert len(rows)==108 and len({r['pair_key']for r in rows})==54 and len({r['group']for r in rows})==18
assert all(r['warmup_cycles']==0 for r in rows)
oldpins=read(OLD/'AUDIO-PINS.json')['files'];h2receipt=read(OLD/'RECEIPT-native-h2.json')
assert h2receipt['all_pass']is True
h2rows={r['key']:r for r in h2receipt['rows']};h2adopt=[];pins={}
for row in rows:
    assert row==next(r for r in original['records']if r['key']==row['key'])
    saved=h2rows[row['key']]
    h2adopt.append({'key':row['key'],'path':saved['output_file'],'sha256':saved['output_sha256']})
    pins[saved['output_file']]=saved['output_sha256']
    for name in('input','golden','reference'):
        item=row[name];assert oldpins[item['path']]==item['sha256'];pins[item['path']]=item['sha256']
dump(OUT/'RECORDS.json',{'records':rows,'count':108,'pairs':54,'groups':18,'exact_ordered_latency54_subset_no_row_change':True})
oldanalysis=read(OLD/'analysis/RAW-RESULTS.json')
onsets=oldanalysis['latency_pair_diagnostics'];assert len(onsets)==54
assert {r['pair']for r in onsets}=={r['pair_key']for r in rows}
assert all(r['H0_and_H2_significant_onset_at_known_input_frame']for r in onsets)
dump(OUT/'H2-ADOPTION.json',{'recordings':h2adopt,'complete_original_54_diagnostics':onsets,
     'H2_source_sha256':'677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6',
     'original_metadata_and_all_reported_H0_H2_reference_onsets_adopted_unchanged':True})
dump(OUT/'AUDIO-PINS.json',{'files':pins,'adopted_hashes_only_no_PCM_read':True})
compiled=read(H3/'executor/BUILD-H3.json');build=read(H3/'executor/AUDIO-BUILD.json')
assert build['all_pass']is True and compiled['model_sha256']=='6992c4cf69319d091e82a9c26aaf1653ecc0df0eb93c41a1ebe97da2522765b2'
assert compiled['bridge_sha256']=='cb6e63770045f65b4cbe4b551c151840b9006af7799c85cfddd9302585e734f9'
dump(OUT/'ARTIFACT-BINDING.json',{'candidate_library':compiled['library'],
    'model':{'path':str(H3/'h3/model.cpp'),'sha256':compiled['model_sha256']},
    'bridge':{'path':str(H3/'h3/bridge.cpp'),'sha256':compiled['bridge_sha256']},
    'compile_receipt':{'path':str(H3/'executor/BUILD-H3.json'),'sha256':sha(H3/'executor/BUILD-H3.json')},
    'build_stage_receipt':{'path':str(H3/'executor/AUDIO-BUILD.json'),'sha256':sha(H3/'executor/AUDIO-BUILD.json')},
    'bridge_and_strict_flags_unchanged_from_admitted_H3_native':True,
    'canonical_head':'74a41459e2fe61e1b23364b6e621b45af96271ea',
    'old_H0_H2_complete152_role_source_guards_not_applicable_to_explicitly_bound_H3_subset':True})
worker=(OLD/'worker.py').read_text();sources[str(OLD/'worker.py')]=sha(OLD/'worker.py')
adapter=worker.replace('choices=("h0", "h2")','choices=("h3",)')
assert adapter!=worker and adapter.replace('choices=("h3",)','choices=("h0", "h2")')==worker
with(OUT/'worker.py').open('x')as f:f.write(adapter)
with(OUT/'WORKER-ROLE-ONLY.patch').open('x')as f:f.write(''.join(difflib.unified_diff(worker.splitlines(True),adapter.splitlines(True),fromfile='V20/worker.py',tofile='V21/worker.py')))
with(OUT/'metrics.py').open('xb')as f:f.write((OLD/'metrics.py').read_bytes())
sources[str(OLD/'metrics.py')]=sha(OLD/'metrics.py');assert sha(OUT/'metrics.py')==sha(OLD/'metrics.py')
ast.parse(adapter,filename=str(OUT/'worker.py'))
dump(OUT/'SOURCE-ORIGIN.json',{'files':sources,'only_worker_change_CLI_admits_explicit_H3_role':True,
     'native_C_API_calls_parameters_Float_words_timing_buffer_retention_unchanged':True,
     'pair_diagnostic_source_and_significant_threshold_exact_old_bytes':True,
     'no_native_reference_compile_audio_or_numeric_execution':True})
print('prepared exact108 recordings /54 pairs /18 groups; no PCM or execution')
