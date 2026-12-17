"""Metadata-only completion of source preparation after historical freeze-name fix."""
from pathlib import Path
import ast,hashlib,json,subprocess
OUT=Path(__file__).resolve().parent;BASE=OUT.parent.parent
TEMPLATE=OUT.parent/'color-normalized-float-no-control-snap'
FRESH=OUT.parent/'color-left-polarity-zero-fresh-process'
CANONICAL=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
NAME='callback-active-feedback-floor';HEAD='e5ca2137289f1c07e018ded9d94fc9cdd44d66e1'
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path):return json.loads(Path(path).read_text())
def dump(path,value):
    with Path(path).open('x')as stream:json.dump(value,stream,indent=2,allow_nan=False);stream.write('\n')
assert not (OUT/'SOURCE-LOCK.json').exists()
assert subprocess.check_output(['/usr/bin/git','-C',str(CANONICAL),'rev-parse','HEAD'],text=True).strip()==HEAD
dump(OUT/'SOURCE-PREPARATION-ATTEMPT-01-FAILURE.json',dict(status='SOURCE_METADATA_FINALIZATION_STOP_NO_NUMERIC_EXECUTION',
    failed_script=str(OUT/'construct_source.py'),failed_script_sha256=sha(OUT/'construct_source.py'),
    error="FileNotFoundError: fresh-process historical freeze is FROZEN-BEFORE.json, not SOURCE-FROZEN.json",line=197,
    all_constructed_source_protocol_records_and_diffs_retained=True,no_model_or_data_execution=True,
    correction='This independent metadata-only finalizer pins the existing correct FROZEN-BEFORE.json; no source graph/gate/record changes.'))
binding=read(OUT/'HEAD-BINDING.json');assert len(binding['canonical_files'])==len(binding['canonical_file_modes'])==58
for path,h in binding['canonical_files'].items():assert sha(path)==h and Path(path).stat().st_mode&0o7777==binding['canonical_file_modes'][path],path
for path in OUT.rglob('*.py'):ast.parse(path.read_text(),filename=str(path))
lock=read(TEMPLATE/'SOURCE-LOCK.json');build=read(OUT/'BUILD-COMMANDS.json')
external={path:h for path,h in lock['external_source_files'].items()if '/source209/'in path}
paths=[BASE/'refinement-v13-2026-12-16/input-floor/models/input-floor/model.cpp',CANONICAL/'plugins/Fatstack/src/Fatstack.cpp',CANONICAL/'LICENSE',TEMPLATE/'prepare.py',TEMPLATE/'run.py',TEMPLATE/'shared_metrics.py',
    FRESH/'experiment.py',FRESH/'RECORDS.json',FRESH/'PRIMARY-SCORES.json',FRESH/'INPUT-MANIFEST.json',FRESH/'FROZEN-BEFORE.json',FRESH/'SOURCE-LOCK.json',FRESH/'RECEIPT-native.json',FRESH/'RECEIPT-actual.json',FRESH/'RECEIPT-reference.json',FRESH/'PROTOCOL.json',
    Path(build['source_compile_receipt']['path']),OUT.parent/'prior-forcing-review/REPORT.md',OUT.parent/'color-zero-clock-guard/PROTOCOL.json',OUT.parent/'color-zero-clock-guard/SOURCE-LOCK.json']
for path in paths:external[str(path)]=sha(path)
for key in ['toolchain_metadata','python_runtime_metadata']:
    meta=lock[key];assert sha(meta['path'])==meta['sha256'];external[meta['path']]=meta['sha256']
for path,h in external.items():assert sha(path)==h,path
records=read(OUT/'RECORDS.json')['records'];assert len(records)==12 and sum(item['C0_target']for item in records)==6
assert [item['accepted_H2_score']for item in records[6:]]==[item['accepted_H2_score']for item in read(TEMPLATE/'RECORDS.json')['records']]
fresh_scores={row['key']:row['native_reference']for row in read(FRESH/'PRIMARY-SCORES.json')['rows']}
for item in records[:6]:assert item['accepted_H2_score']==fresh_scores[item['record']['source_record_key']]
dump(OUT/'SOURCE-LOCK.json',dict(status='SOURCE_ONLY_ONE_INTERNAL_FORCING_COMPOSITION_PENDING_ROOT_REVIEW_CLOCK_EVIDENCE_FREEZE_GO',
    files={str(path):sha(path)for path in sorted(OUT.rglob('*'))if path.is_file()},external_source_files=external,
    toolchain_metadata=lock['toolchain_metadata'],python_runtime_metadata=lock['python_runtime_metadata'],canonical_head_observed_read_only=HEAD,
    one_candidate_only=True,old_failures_and_gates_unchanged=True,no_model_math_PCM_build_library_reference_execution=True))
dump(OUT/'SOURCE-PREPARATION.json',dict(status='READY_FOR_ROOT_SOURCE_REVIEW_NO_EXECUTION',source_lock_sha256=sha(OUT/'SOURCE-LOCK.json'),protocol_sha256=sha(OUT/'PROTOCOL.json'),candidate_sha256=sha(OUT/'models'/NAME/'model.cpp'),
    protected_source_hashes_and_modes_checked=58,baseline_H2_bytes_exact=sha(OUT/'models/baseline/model.cpp')=='677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6',complete_inverse_source_exact=True,
    records=12,old_six_and_fresh_C0_original_score_dictionaries_exact_metadata=True,source_selection_no_PCM_read=True,clock_guard_results_pending_Root_review=True,
    retained_metadata_preparation_failure_sha256=sha(OUT/'SOURCE-PREPARATION-ATTEMPT-01-FAILURE.json'),no_graph_gate_record_change_in_metadata_finalization=True,
    no_source_freeze_GO_compile_receipt_library_or_audio_created=True))
print(json.dumps(read(OUT/'SOURCE-PREPARATION.json'),indent=2))
