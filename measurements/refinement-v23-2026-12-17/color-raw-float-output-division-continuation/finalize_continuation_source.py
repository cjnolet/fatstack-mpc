#!/usr/bin/env python3
"""Pin the unchanged continuation and original interruption as opaque evidence."""
from pathlib import Path
import ast,hashlib,json
O=Path(__file__).resolve().parent;R=O.parent/'color-raw-float-output-division'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def put(n,v):
    with(O/n).open('x')as f:json.dump(v,f,indent=2);f.write('\n')
interruption=R/'ROOT-TOOL-INTERRUPTION.json'
assert sha(interruption)=='697947b0db86bf7b4fe256a8fd5955a96707925739406807f729a6da7d6143a8'
event=read(interruption)
assert event['outer_tool_timeout_ms']==120000 and event['outer_tool_exit_code']==124
assert event['compiler_returncode']==0 and event['stage_post_audit_missing']is True
assert event['no_baseline_audio_or_candidate_library_or_audio']is True
assert not(R/'STAGE-AUDIT-build-baseline.json').exists()and not(R/'renders').exists()
assert not(R/'models/raw-six-float-output-division/render.dylib').exists()
assert not any(O.rglob('*.dylib'))and not(O/'SOURCE-FROZEN.json').exists()
old=read(R/'SOURCE-LOCK.json');external=dict(old['external_source_files'])
external.update(old['files']);external.update(event['files_when_recorded']);external[str(interruption)]=sha(interruption)
for path,h in external.items():assert sha(path)==h,path
copied=read(O/'BYTE-IDENTITY.json')['files']
for name,item in copied.items():assert sha(O/name)==sha(R/name)==item['old_sha256']==item['new_sha256'],name
oldcommands=read(R/'BUILD-COMMANDS.json');newcommands=read(O/'BUILD-COMMANDS.json')
expected=json.loads(json.dumps(oldcommands));expected['commands']={k:[s.replace(str(R),str(O))for s in v]for k,v in oldcommands['commands'].items()}
assert newcommands==expected
put('ENVIRONMENT-CONTINUATION.json',dict(status='ORIGINAL_OUTER_TIMEOUT_INCOMPLETE_NOT_MODEL_RESULT',
    original_packet=str(R),interruption_receipt=dict(path=str(interruption),sha256=sha(interruption)),
    original_compiler_returncode=0,original_complete_stage_audit=False,original_library_adopted=False,
    candidate_source_sha256=sha(O/'models/raw-six-float-output-division/model.cpp'),new_DSP_variants=0,
    required_outer_tool_timeout_ms=600000,internal_compiler_timeout_seconds=180,
    every_source_gate_runtime_guard_and_numerical_threshold_unchanged=True,
    fresh_baseline_build_and_complete_six_cacheword_metric_gate_required=True,
    no_build_import_arithmetic_PCM_load_or_render_performed=True))
for p in O.rglob('*.py'):ast.parse(p.read_text())
files={str(p):sha(p)for p in sorted(O.rglob('*'))if p.is_file()}
put('SOURCE-LOCK.json',dict(status='SOURCE_ONLY_ENVIRONMENT_CONTINUATION_SAME_GRAPH_PENDING_ROOT_REVIEW_FREEZE_GO',files=files,
    external_source_files=external,toolchain_metadata=old['toolchain_metadata'],python_runtime_metadata=old['python_runtime_metadata'],
    canonical_head_observed_read_only='e5ca2137289f1c07e018ded9d94fc9cdd44d66e1',one_candidate_only=True,
    same_candidate_not_new_variant=True,original_interruption_not_reclassified=True,old_all_five_V22_graphs_still_REJECTED=True,
    no_arithmetic_build_PCM_library_or_reference_execution=True,root_independent_review_final_source_freeze_and_stage_GOs_required=True))
put('SOURCE-PREPARATION.json',dict(status='READY_FOR_ROOT_SOURCE_REVIEW_ENVIRONMENT_ONLY_NO_EXECUTION',
    source_lock_sha256=sha(O/'SOURCE-LOCK.json'),protocol_sha256=sha(O/'PROTOCOL.json'),
    candidate_sha256=sha(O/'models/raw-six-float-output-division/model.cpp'),copied_files_byte_identical=len(copied),
    original_interruption_receipt_sha256=sha(interruption),outer_tool_timeout_ms=600000,internal_compile_timeout_seconds=180,
    no_stage_receipt_library_audio_or_final_freeze_adopted_or_created=True))
print(json.dumps(read(O/'SOURCE-PREPARATION.json')))
