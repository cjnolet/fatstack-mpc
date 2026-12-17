"""AST and synthetic path classification only; no archive/payload operation."""
from pathlib import Path
import ast
import hashlib
import json

HERE=Path(__file__).resolve().parent
OLD=HERE.parent.parent/'refinement-v20-2026-12-16/acceptance-archive-prepare/collect.py'
old=OLD.read_text();new=(HERE/'collect.py').read_text()
assert hashlib.sha256(old.encode()).hexdigest()=='58438c8e19c68c89e1f39d443713767a0b93c0265799bc12fc0f24ba10f10741'
expected=old.replace('V20','V21').replace("'.git'}","'.git', 'cache'}")
assert new==expected and new.replace(", 'cache'}","}").replace('V21','V20')==old
tree=ast.parse(new,filename=str(HERE/'collect.py'))
oldtree=ast.parse(old,filename=str(OLD))
renamed=ast.parse(new.replace(", 'cache'}","}").replace('V21','V20'))
assert ast.dump(oldtree,include_attributes=False)==ast.dump(renamed,include_attributes=False)
constants={}
for node in tree.body:
    if isinstance(node,ast.Assign)and len(node.targets)==1 and isinstance(node.targets[0],ast.Name):
        if node.targets[0].id in('TEXT_SUFFIXES','TEXT_NAMES','BUILD_PARTS','COMPRESS_AT','FORCE_GZIP_SUFFIXES'):
            constants[node.targets[0].id]=ast.literal_eval(node.value)
category=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='category')
environment={'Path':Path,**constants}
# Only this pure function sees synthetic Paths. No module body/walk/hash/main runs.
exec(compile(ast.Module(body=[category],type_ignores=[]),'<synthetic-category-only>','exec'),environment)
cases={
 'study/probe.wav':'retained_local_data_or_binary',
 'study/probe.npy':'retained_local_data_or_binary',
 'study/probe.npz':'retained_local_data_or_binary',
 'study/probe.f32le':'retained_local_other',
 'study/Fatstack.dll':'retained_local_data_or_binary',
 'study/Fatstack.vst3/Contents/MacOS/Fatstack':'retained_local_other',
 'study/assets/skin.png':'retained_local_other',
 'study/assets/font.ttf':'retained_local_other',
 'study/build/kernel.o':'retained_local_data_or_binary',
 'study/cache/generated.h':'retained_local_build_dependency',
 'study/cache/generated.txt':'retained_local_build_dependency',
 'study/cache/generated.o':'retained_local_data_or_binary',
 'study/build/compiler-generated.cpp':'retained_local_build_dependency',
 'study/build/flags.make':'portable_metadata',
 'study/build/configure.log':'portable_metadata',
 'study/record.csv':'retained_local_data_or_binary',
 'study/record.csv.gz':'retained_local_data_or_binary',
 'study/RESULTS.json':'portable_metadata',
 'study/SOURCE.patch':'portable_metadata',
 'study/SOURCE.diff':'portable_metadata',
 'study/attempt.log':'portable_metadata',
 'study/RESULTS.json.gz':'portable_precompressed_metadata',
 'study/project/measurements/old/report.json':'retained_local_inherited_snapshot_evidence',
}
checks=[]
for path,expected in cases.items():
    observed=environment['category'](Path(path));assert observed==expected,(path,observed,expected)
    checks.append({'synthetic_path':path,'category':observed,'pass':True})
catalog=json.loads((HERE/'ROOTS.json').read_text())
completed,pending=catalog['completed'],catalog['pending']
assert len(completed)==len(set(completed))and len(pending)==len(set(pending))and not(set(completed)&set(pending))
observed=sorted(p.name for p in HERE.parent.iterdir()if p.is_dir())
assert set(observed)==set(completed)|set(pending),(observed,completed,pending)
assert 'control-wake-catchup-latency-check'in pending and'control-wake-catchup-performance-execution'in pending
assert {'color-next-discriminator-review','color-next-discriminator-review-v2'}<=set(completed)
assert constants['FORCE_GZIP_SUFFIXES']=={'.patch','.diff','.log'}and constants['COMPRESS_AT']==262144
assert "carriage_return = '\\r' in logical_text"in new and'or carriage_return)'in new
assert "gzip.compress(data, compresslevel=9, mtime=0)"in new and'assert gzip.decompress(stored) == data'in new
result={'all_source_checks_pass':True,'corrected_V20_source_sha256':hashlib.sha256(old.encode()).hexdigest(),
 'V21_collector_sha256':hashlib.sha256(new.encode()).hexdigest(),
 'only_V20_to_V21_identifier_plus_cache_component_change_byte_and_AST_verified':True,
 'all_corrected_CRLF_literal_CR_trailing_blankEOF_patch_diff_log_exactbyte_gzip_logic_identical':True,
 'synthetic_classifier_checks':checks,'catalog_root_count':len(observed),'catalog_matches_all_current_V21_top_level_directories':True,
 'pending_roots':pending,'collector_module_body_main_walk_hash_and_compression_not_executed':True,
 'only_AST_extracted_pure_category_executed_on_synthetic_filenames':True,
 'no_experiment_payload_read_or_binary_hash_or_audio_collection_or_Git':True}
with(HERE/'SOURCE-CHECKS.json').open('x')as f:json.dump(result,f,indent=2);f.write('\n')
print('V21 archive source checks PASS; classification only; no collection')
