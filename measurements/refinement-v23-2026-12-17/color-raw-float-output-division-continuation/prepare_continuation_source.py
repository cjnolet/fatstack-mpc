#!/usr/bin/env python3
"""Environment-only continuation preparation; no source imports or DSP execution."""
from pathlib import Path
import ast,hashlib,json,subprocess
O=Path(__file__).resolve().parent
R=O.parent/'color-raw-float-output-division'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def put(n,v):
    with(O/n).open('x')as f:json.dump(v,f,indent=2);f.write('\n')
copied=[]
for name in ['prepare.py','run.py','shared_metrics.py','RECORDS.json','DATA-PINS.json','PROTOCOL.json','HEAD-BINDING.json',
             'PRIOR-REVIEW.md','PRIOR-TEXT-PINS.json','SOURCE-DIFF-AUDIT.json','RAW-DOT-OUTPUT-DIVISION.patch']:
    target=O/name
    with target.open('xb')as f:f.write((R/name).read_bytes())
    assert target.read_bytes()==(R/name).read_bytes();copied.append(name)
for model in ['baseline','raw-six-float-output-division']:
    (O/'models'/model).mkdir(parents=True,exist_ok=True)
    for name in ['model.cpp','bridge.cpp']:
        relative=Path('models')/model/name
        with(O/relative).open('xb')as f:f.write((R/relative).read_bytes())
        assert (O/relative).read_bytes()==(R/relative).read_bytes();copied.append(str(relative))
assert sha(O/'models/raw-six-float-output-division/model.cpp')=='02347bd1a9c59c7af3aee00a203053046438df430d85b4f550468f5da761327c'
commands=read(R/'BUILD-COMMANDS.json')
commands['commands']={k:[s.replace(str(R),str(O))for s in v]for k,v in commands['commands'].items()}
put('BUILD-COMMANDS.json',commands)
for name in ['prepare.py','run.py','shared_metrics.py']:ast.parse((O/name).read_text())
binding=read(O/'HEAD-BINDING.json')
assert subprocess.check_output(['/usr/bin/git','-C',binding['canonical'],'rev-parse','HEAD'],text=True).strip()==binding['canonical_head_observed_read_only']=='e5ca2137289f1c07e018ded9d94fc9cdd44d66e1'
for path,h in binding['canonical_files'].items():assert sha(path)==h,path
for path,mode in binding['canonical_file_modes'].items():assert Path(path).stat().st_mode&0o7777==mode,path
put('EXECUTION-BUDGET.json',dict(scope='All four future outer tool invocations in this continuation',
    outer_tool_timeout_ms=600000,stages=['build-baseline','baseline','build-candidate','candidate'],
    internal_compile_subprocess_timeout_seconds=180,internal_compile_timeout_and_all_executor_bytes_unchanged=True,
    no_source_check_reshaping_or_guard_weakening=True,root_must_use_declared_outer_budget=True))
put('BYTE-IDENTITY.json',dict(status='ENVIRONMENT_ONLY_SOURCE_CONTINUATION',
    origin=str(R),files={name:dict(old_sha256=sha(R/name),new_sha256=sha(O/name),byte_exact=True)for name in copied},
    build_commands_only_rebase_own_packet_paths=True,all_flags_and_stage_gates_unchanged=True,
    old_interrupted_library_not_adopted=True,fresh_baseline_build_and_full_cache_metric_gate_required=True,
    no_prepared_import_arithmetic_PCM_library_build_or_render_execution=True))
print(json.dumps(dict(copied_byte_identical_files=len(copied),outer_budget_ms=600000,no_execution=True)))
