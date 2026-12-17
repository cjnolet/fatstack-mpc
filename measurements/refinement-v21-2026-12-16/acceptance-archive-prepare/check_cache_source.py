"""Only the requested exact-cache-component source/classification checks."""
from pathlib import Path
import ast
import hashlib
import json

OUT=Path(__file__).resolve().parent
prior=OUT/'superseded-before-cache-exclusion'
before=(prior/'collect.py').read_text();after=(OUT/'collect.py').read_text()
old="BUILD_PARTS = {'build', 'build-mac', 'CMakeFiles', '_deps', '__pycache__', '.git'}"
new=old[:-1]+", 'cache'}"
assert before.count(old)==1 and after==before.replace(old,new)
assert after.replace(new,old)==before
assert ast.dump(ast.parse(after.replace(new,old)),include_attributes=False)==ast.dump(ast.parse(before),include_attributes=False)
tree=ast.parse(after);environment={'Path':Path}
for node in tree.body:
    if isinstance(node,ast.Assign)and len(node.targets)==1 and isinstance(node.targets[0],ast.Name):
        if node.targets[0].id in('TEXT_SUFFIXES','TEXT_NAMES','BUILD_PARTS'):
            environment[node.targets[0].id]=ast.literal_eval(node.value)
category=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='category')
exec(compile(ast.Module(body=[category],type_ignores=[]),'<cache-classification-only>','exec'),environment)
cases={
    'study/cache/generated.h':'retained_local_build_dependency',
    'study/cache/generated.txt':'retained_local_build_dependency',
    'study/cache/generated.o':'retained_local_data_or_binary',
}
checks=[]
for path,expected in cases.items():
    observed=environment['category'](Path(path));assert observed==expected and not observed.startswith('portable_')
    checks.append({'synthetic_path':path,'category':observed,'excluded_from_copy':True})
historical=json.loads((prior/'SOURCE-CHECKS.json').read_text())
assert all('cache'not in Path(r['synthetic_path']).parts for r in historical['synthetic_classifier_checks'])
assert (OUT/'ROOTS.json').read_bytes()==(prior/'ROOTS.json').read_bytes()
ast.parse((OUT/'check_source.py').read_text())
result={
    'all_requested_source_checks_pass':True,
    'only_collector_change_exact_cache_directory_component_added_to_BUILD_PARTS':True,
    'byte_inverse_and_AST_normalized_equality_to_preserved_collector':True,
    'CRLF_literal_CR_trailing_blankEOF_patch_diff_log_gzip_and_all_other_logic_unchanged':True,
    'new_synthetic_cache_classification_checks':checks,
    'old20_synthetic_cases_not_rerun_and_unaffected_no_cache_component':True,
    'earlier_catalog_byte_preserved':True,
    'collector_sha256':hashlib.sha256(after.encode()).hexdigest(),
    'previous_collector_sha256':hashlib.sha256(before.encode()).hexdigest(),
    'no_collector_module_main_walk_payload_hash_copy_compression_audio_timing_or_DSP_tests':True,
}
with(OUT/'CACHE-SOURCE-CHECKS.json').open('x')as f:json.dump(result,f,indent=2);f.write('\n')
print('requested cache classification/source checks PASS; no collection or DSP tests')
