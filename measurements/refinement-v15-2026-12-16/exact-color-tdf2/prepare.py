#!/usr/bin/env python3
"""Source/hash preparation only; never imports model math or decodes audio."""
from pathlib import Path
import ast,difflib,hashlib,json,shutil,sys
OUT=Path(__file__).resolve().parent
BASE=OUT.parents[2]
V12=BASE/'measurements/refinement-v12-2026-12-16'
OLD=V12/'color25-kernel'
DATA=V12/'color25-direct-ftz'
CANONICAL=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
SDKPY=BASE.parent/'mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python'
SDK=Path('/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk')
def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1<<20),b''):h.update(block)
    return h.hexdigest()
def read(path):return json.loads(Path(path).read_text())
def dump(path,value):
    with Path(path).open('x') as stream:stream.write(json.dumps(value,indent=2,allow_nan=False)+'\n')
def freeze():
    assert not (OUT/'EXECUTOR-FROZEN-BEFORE.json').exists()
    assert not (OUT/'executor-build-sysroot').exists() and not (OUT/'executor-synthetic').exists()
    for path in OUT.rglob('*.py'):ast.parse(path.read_text(),filename=str(path))
    shutil.copy2(CANONICAL/'LICENSE',OUT/'LICENSE')
    originals={name:OLD/name for name in ['family_math.py','kernel.cpp','native_kernel.py','executor.py']}
    originals['arithmetic/instrument_math.py']=V12/'color25-instrument/instrument_math.py'
    originals['arithmetic/ftz_math.py']=V12/'color25-ftz-math/ftz_math.py'
    assert (OUT/'arithmetic/instrument_math.py').read_bytes()==originals['arithmetic/instrument_math.py'].read_bytes()
    oldtext=originals['arithmetic/ftz_math.py'].read_text()
    rebound=oldtext.replace("Path(__file__).resolve().parent.parent/'color25-instrument'","Path(__file__).resolve().parent")
    assert (OUT/'arithmetic/ftz_math.py').read_text()==rebound
    patches=[];copies={}
    for name,original in originals.items():
        current=OUT/name
        copies[name]=dict(original_path=str(original),original_sha256=sha(original),new_sha256=sha(current))
        patches.extend(difflib.unified_diff(original.read_text().splitlines(True),current.read_text().splitlines(True),
            fromfile='V12/'+name,tofile='V15/'+name))
    (OUT/'SOURCE-DIFFS.patch').write_text(''.join(patches))
    dump(OUT/'SOURCE-COPY-PROVENANCE.json',dict(copies=copies,
        exact_float_math_body_unchanged=True,scalar_math_change_only_local_import_path=True,
        new_graph_bounds_state_and_control_changes_separate=True,no_old_source_or_output_changed=True))
    dump(OUT/'PREPARATION.json',dict(status='SOURCE_ONLY_NO_OWNED_BUILD_MATH_OR_ACTUAL_EXTRACTION',
        single_graph='FloatTDF2/fourFMAs/oneFloatproduct/no_bias',source_AST_parse=True,
        prior_nonfused_TDF2_and_V12_DFI_failures_retained=True,
        actual_existing_V12_outputs_known_not_new_blind_data=True,
        generic_full_stable_triangle_and_finite_Float_inverse_caps_fixed=True,
        both_complete_synthetic_truth_families_required_before_actual_GO=True,
        literal_positive_zero_state_and_full_measured_history_state_distinct=True,
        all_output_writers_absent_before_freeze=True,no_runtime_Git_UI_device_or_new_reference=True))
    files={str(p):sha(p) for p in sorted(OUT.rglob('*')) if p.is_file()}
    dependencies=[*originals.values(),
        CANONICAL/'plugins/Fatstack/src/Fatstack.cpp',CANONICAL/'docs/REFERENCE-MATCHING-POLICY.md',
        CANONICAL/'tools/research_sample_color_schedule.py',CANONICAL/'tools/research_sample_linear.py',
        CANONICAL/'measurements/sample-accuracy-2026-12-14/color-schedule/README.md',
        V12/'color25-kernel/EXECUTOR-FROZEN-BEFORE.json',
        V12/'color25-kernel/FINAL-RECEIPT.json',V12/'color25-kernel-review/FINAL-RECEIPT.json',
        V12/'color25-kernel/ROOT-DATA-GO.json',
        V12/'color25-ftz-audit/REFERENCE-AUDIT-SUMMARY.json',V12/'color25-ftz-audit/FINAL-RECEIPT.json',
        Path('/Library/Developer/CommandLineTools/usr/bin/clang++'),SDKPY.resolve(),
        SDK/'usr/include/c++/v1/cmath',SDK/'usr/include/c++/v1/cfenv',
        SDK/'usr/include/c++/v1/cstdint',SDK/'usr/include/c++/v1/cstring',
        SDK/'usr/include/c++/v1/limits',SDK/'usr/include/math.h',SDK/'usr/include/fenv.h']
    for name in ['JOBS.json','FROZEN-BEFORE.json','ARTIFACT-LOCK.json','PROTOCOL.json','INPUTS.json']:
        dependencies.append(DATA/name)
    for path in dependencies:files[str(path)]=sha(path)
    physical=read(DATA/'FROZEN-BEFORE.json')['files']
    for row in read(DATA/'INPUTS.json')['files']:
        path=row['file'];assert sha(path)==row['sha256']==physical[path]
        files[path]=row['sha256']
    source_go=read(V12/'color25-kernel/ROOT-DATA-GO.json')
    assert len(source_go['reference_WAV_sha256'])==24
    for path,digest in source_go['reference_WAV_sha256'].items():
        assert sha(path)==digest,path
        files[path]=digest
    summary=read(V12/'color25-ftz-audit/REFERENCE-AUDIT-SUMMARY.json')
    assert set(summary['role_global_models']['reference'])=={'gradual','fz_after_rne','fz_before_rne'}
    dump(OUT/'EXECUTOR-FROZEN-BEFORE.json',dict(status='FROZEN_BEFORE_FIRST_BUILD_MATH_OR_ACTUAL_IDENTIFICATION',
        files=files,scope='ONE exactFloatTDF2graph/independent5coefficients/noforcing/noformula/noULPbox',
        physical_freeze_sha256=sha(DATA/'FROZEN-BEFORE.json'),
        all24_existing_reference_files_pinned_without_decoding=True,
        all3_global_scalar_models_required=True,root_GO_required_before_build_or_math=True,
        synthetic_COMPLETE_both_truth_families_required=True,
        actual_extraction_separate_GO_and_score_entire_early_lock_pin_required=True,
        full_raw_zero_prefix_prime_event_and_tail_failures_remain_failures=True,
        no_existing_V12_or_V14_source_output_runtime_Git_UI_device_changed=True))
    print(sha(OUT/'EXECUTOR-FROZEN-BEFORE.json'),flush=True)
if __name__=='__main__':
    assert len(sys.argv)==2 and sys.argv[1]=='freeze'
    freeze()
