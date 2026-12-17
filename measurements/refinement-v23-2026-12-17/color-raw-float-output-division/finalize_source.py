#!/usr/bin/env python3
"""Hash/AST metadata preparation only; no DSP, PCM, import or compiler action."""
from pathlib import Path
import ast,hashlib,json
O=Path(__file__).resolve().parent
M=O.parent.parent;R=M/'refinement-v22-2026-12-16'/'color-raw-six-double-normalization'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def put(n,v):
    with(O/n).open('x')as f:json.dump(v,f,indent=2);f.write('\n')
base=M.parent
prior=[
 M/'refinement-v6-2026-12-15/color-isolation/float-kernel/SUPPORTED-C1.json',
 M/'refinement-v6-2026-12-15/color-isolation/float-kernel/REPORT.md',
 M/'refinement-v6-2026-12-15/color-isolation/float-kernel/kernel.cpp',
 M/'refinement-v12-2026-12-16/color25-kernel/REPORT.md',
 M/'refinement-v12-2026-12-16/color25-kernel/kernel.cpp',
 M/'refinement-v15-2026-12-16/exact-color-tdf2/REPORT.md',
 M/'refinement-v15-2026-12-16/exact-color-tdf2/PROTOCOL.json',
 M/'refinement-v16-2026-12-16/color-raw-six/RESULTS-REPORT.md',
 M/'refinement-v16-2026-12-16/color-raw-six/DECLARATION.json',
 M/'refinement-v20-2026-12-16/static-realization-prior-review/REVIEW.md',
 M/'sample-accuracy-2026-12-14/color-schedule/results-realizations.json',
 M/'sample-accuracy-2026-12-14/linear/color-reconstructed-realizations.json',
 M/'sample-accuracy-2026-12-15/linear-v3/provenance.json',
 M/'sample-accuracy-2026-12-15/linear-v3/helper-coefficient-search.cpp',
 M/'sample-accuracy-2026-12-15/linear-v3/helper-activation.cpp',
 M/'sample-accuracy-2026-12-15/linear-v3/helper-schedule16.cpp',
 base/'tools/research_sample_color_schedule.py',base/'tools/research_sample_linear.py',base/'tools/research_sample_linear_v3.py']
# Locate the admitted historical wrapper by its already identified filename.
wrapper=M/'sample-accuracy-2026-12-14/experiment_sources/color_reconstructed_realizations.py'
if not wrapper.exists():wrapper=M/'sample-accuracy-2026-12-14/linear/experiment_sources/color_reconstructed_realizations.py'
assert wrapper.exists();prior.append(wrapper)
priorpins={str(p.resolve()):sha(p)for p in prior}
put('PRIOR-TEXT-PINS.json',dict(scope='Explicit admitted source/report metadata only; no PCM or reserved sources.',files=priorpins,
    older_families_peer_reviewer='/root/v12_storage_verify/h3_mpc_performance_contract',not_universal_repository_absence_claim=True,no_new_DSP_calculation=True))
old=read(R/'SOURCE-FROZEN.json');external=dict(old['external_source_files']);external.update(priorpins)
for p in [R/'models/raw-six-double-normalization/model.cpp',R/'SOURCE-FROZEN.json',R/'SCREEN-RESULTS.json',R/'STAGE-AUDIT-candidate.json',
 M/'refinement-v22-2026-12-16/color-raw-six-spectrum-diagnostic/ROOT-COMPLETE.json',
 M/'refinement-v22-2026-12-16/additive84diag-review/REVIEW.json']:
    external[str(p.resolve())]=sha(p)
for folder in ['color-control-stagnation-audio-screen','color-identity-start-current','color-raw-six-current','color-raw-six-identity-start']:
    p=M/'refinement-v22-2026-12-16'/folder/'SCREEN-RESULTS.json';external[str(p.resolve())]=sha(p)
for p,h in external.items():assert sha(p)==h,p
for p in O.rglob('*.py'):ast.parse(p.read_text())
assert sha(O/'models/baseline/model.cpp')=='677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6'
assert (O/'RECORDS.json').read_bytes()==(R/'RECORDS.json').read_bytes()
assert (O/'DATA-PINS.json').read_bytes()==(R/'DATA-PINS.json').read_bytes()
assert (O/'shared_metrics.py').read_bytes()==(R/'shared_metrics.py').read_bytes()
assert not any(O.rglob('*.dylib'))and not(O/'SOURCE-FROZEN.json').exists()
files={str(p.resolve()):sha(p)for p in sorted(O.rglob('*'))if p.is_file()}
lock=dict(status='SOURCE_ONLY_ONE_NEW_FLOAT_RAW6_OUTPUT_DIVISION_BEFORE_ROOT_REVIEW_FREEZE_GO',files=files,external_source_files=external,
    toolchain_metadata=old['toolchain_metadata'],python_runtime_metadata=old['python_runtime_metadata'],
    canonical_head_observed_read_only='e5ca2137289f1c07e018ded9d94fc9cdd44d66e1',one_candidate_only=True,
    old_all_five_V22_graphs_still_REJECTED=True,no_arithmetic_build_PCM_library_or_reference_execution=True,
    root_independent_review_final_source_freeze_and_stage_GOs_required=True)
put('SOURCE-LOCK.json',lock)
put('SOURCE-PREPARATION.json',dict(status='READY_FOR_ROOT_INDEPENDENT_SOURCE_REVIEW_NO_EXECUTION',source_lock_sha256=sha(O/'SOURCE-LOCK.json'),protocol_sha256=sha(O/'PROTOCOL.json'),
    candidate_sha256=sha(O/'models/raw-six-float-output-division/model.cpp'),all_Python_AST_parse_without_import=True,
    exact_inherited_records_data_pins_metrics=True,current_e5_all58_runtime_hashes_modes_bound=True,baseline_H2_source_exact=True,
    no_arithmetic_build_PCM_load_or_reference_execution=True,no_final_freeze_or_GO_created=True))
print(json.dumps(read(O/'SOURCE-PREPARATION.json')))
