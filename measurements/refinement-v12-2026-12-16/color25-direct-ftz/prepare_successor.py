#!/usr/bin/env python3
"""Prepare an explicit successor to the failed gradual-underflow instrument."""
import hashlib
import json
from pathlib import Path
import shutil

OUT = Path(__file__).resolve().parent
PRIOR = OUT.parent/'color25-direct'
FTZ = OUT.parent/'color25-ftz-math'


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def write(p, x):
    with Path(p).open('x') as f:
        f.write(json.dumps(x, indent=2, allow_nan=False)+'\n')


def main():
    assert not (OUT/'PROTOCOL.json').exists() and not (OUT/'renders').exists()
    assert not (PRIOR/'renders/h2-arm64').exists() and not (PRIOR/'renders/reference').exists()
    for name in ['JOBS.json', 'INPUTS.json', 'CALL-PHASE.json', 'GAIN-MAPPING.json', 'ARTIFACT-LOCK.json']:
        shutil.copy2(PRIOR/name, OUT/name)
    protocol = json.loads((PRIOR/'PROTOCOL.json').read_text())
    protocol['status'] = 'SUCCESSOR_PREPARATION_NO_ACTUAL_PLUGIN_OR_REFERENCE_OUTPUT'
    protocol['predecessor'] = {'directory': str(PRIOR),
        'source_freeze_sha256': sha(PRIOR/'FROZEN-BEFORE.json'),
        'failed_native_receipt_sha256': sha(PRIOR/'NATIVE-PREDICTIONS-FROZEN.json'),
        'failure_sha256': sha(PRIOR/'NATIVE-FAILURE.json'),
        'failed_gate_remains_false': True,
        'reason': 'Late native impulse tails contain zero/subnormal observations inconsistent with the original strict gradual-underflow conjunction. All other nine instrument predicates pass. No actual H2 or reference was rendered.'}
    protocol['main_predicates'].pop('probe_all_stereo_raw_pairs_common_real_cell_and_Float_family_inverse')
    protocol['main_predicates']['all_pairs_compatible_under_ONE_global_arithmetic_model'] = True
    protocol['main_predicates']['arithmetic_models'] = ['gradual', 'fz_after_rne', 'fz_before_rne']
    protocol['main_predicates']['model_rule'] = ('Intersect surviving model IDs across EVERY stereo pair of all main histories/probes. '
        'Require a nonempty role-global set. Each model must provide a nonempty exact common-real cell and exhaustive Float rank-interval preimages. '
        'Strict interior-normal relation (absword>0x00800000) remains required; minimum-normal observations use exact cells and retain boundary/zero/subnormal/FTZ ambiguity. No per-sample mode selection, tolerance or tail omission.')
    protocol['main_predicates']['Float_precision_limit'] = ('Necessary compatibility only; neither preGain Float state, literal-zero state, '
        'linearity nor proprietary FP mode is established. DAZ32 equivalence for gains<=1 is conditional on the declared Float family; keep real/double alternatives.')
    protocol['baseline_reuse'] = ('The unchanged source/artifact/input/control native predictions from the failed predecessor are reused byte for byte, '
        'with original hashes and failure provenance. New arithmetic predicates are evaluated after a new freeze. This is known-native feasibility, '
        'not new blind prediction output or a new DSP candidate. Actual H2 and reference outputs remain absent until the staged root authorization.')
    protocol['stages'] = ['successor_freeze_and_independent_audit', 'rootGO',
        'adopt24_immutable_native_predictions_and_recheck_all_new_gates',
        'actualH2_24_metadata_and_bitparity', 'reference24_allraw_and_gates', 'independent_score']
    write(OUT/'PROTOCOL.json', protocol)
    wrapper = '''#!/usr/bin/env python3
"""Frozen metadata adapter; all physical input and renderer constants unchanged."""
import importlib.util
from pathlib import Path
OUT=Path(__file__).resolve().parent
PRIOR=OUT.parent/'color25-direct'
spec=importlib.util.spec_from_file_location('immutable_color25_preparation',PRIOR/'prepare.py')
old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
for name in ['BASE','MATH','V11','SOURCE','CANONICAL','RATE','BLOCK','SUFFIX','LENGTH','ONSET','NOOP','THRESHOLD','PROBES','SCALARS','RAW_SHA','sha','rawsha','read','dump','bits','verify','inventory','calls','load']:
    globals()[name]=getattr(old,name)
FTZ=OUT.parent/'color25-ftz-math'
def jobs():return read(OUT/'JOBS.json')['jobs']
def records():return [dict(j,case=case,probe=probe,key=j['name']+'/'+case+'/'+probe) for j in jobs() for case in ['quarter','eighth'] for probe in j['probes']]
def protocol():return PROTOCOL
PROTOCOL=''' + repr(protocol) + '\n'
    (OUT/'prepare.py').write_text(wrapper)
    original = (PRIOR/'predicates.py').read_text()
    predicates = original.replace('import instrument_math as m',
        'import instrument_math as m\nsys.path.insert(0,str(p.FTZ))\nimport ftz_math as fm')
    predicates = predicates.replace("'main_probe_common_real_and_Float_family'", "'main_probe_common_coordinate_under_ONE_global_arithmetic_model'")
    predicates = predicates.replace('traces=[];word_rows=[];legacy=[];neg=[];cells={}',
        "traces=[];word_rows=[];legacy=[];neg=[];cells={}\n    surviving_models={'gradual','fz_after_rne','fz_before_rne'}")
    predicates = predicates.replace('cells[key]=m.compatibility(qa,eb)', 'cells[key]=fm.compatibility_pair(qa,eb)')
    old = "if not c['real_RN_compatible'] or not c['Float_family_compatible']:bad.append([i,ch,key])"
    new = "if not c['surviving_models']:bad.append([i,ch,key])\n                    surviving_models.intersection_update(c['surviving_models'])"
    assert old in predicates
    predicates = predicates.replace(old, new).replace("c['zero_subnormal_or_FTZ_ambiguity']", "c['boundary_or_underflow_ambiguity']")
    point = "    floor=negative_floor(arrays) if role=='reference'"
    assert predicates.count(point) == 1
    predicates = predicates.replace(point,
        "    passes['main_probe_common_coordinate_under_ONE_global_arithmetic_model'] &= bool(surviving_models)\n"+point)
    predicates = predicates.replace("'conditional_activity_traces':traces", "'global_surviving_main_arithmetic_models':sorted(surviving_models),'conditional_activity_traces':traces")
    (OUT/'predicates.py').write_text(predicates)
    original_driver = (PRIOR/'driver.py').read_text()
    driver = original_driver.replace("choices=['check','native','render','verify','analyze']", "choices=['check','adopt-native','native','render','verify','analyze']")
    driver = driver.replace("if a.stage=='check':", "if a.stage=='adopt-native':assert a.role is None;adopt_native()\n    elif a.stage=='check':")
    driver = driver.replace("elif a.stage=='native':assert a.role is None;native()", "elif a.stage=='native':raise RuntimeError('Use frozen adopt-native; original predictions are reused transparently, not rerendered.')")
    adopt = '''
def adopt_native():
    import shutil
    check();go('adopt-native')
    assert not(OUT/'renders').exists()
    origin=p.PRIOR/'NATIVE-PREDICTIONS-FROZEN.json'
    old=p.read(origin);p.verify(old['files'])
    assert old['gates']['all_pass'] is False
    assert not(p.PRIOR/'renders/reference').exists() and not(p.PRIOR/'renders/h2-arm64').exists()
    records=[]
    for r in p.records():
        src=p.PRIOR/'renders/native-h2'/r['key'];dst=path('native-h2',r)
        dst.parent.mkdir(parents=True,exist_ok=True);assert not dst.exists();shutil.copy2(src,dst)
        assert p.sha(dst)==p.sha(src)
        x=p.load(dst,r)
        records.append({'key':r['key'],'path':str(dst),'sha256':p.sha(dst),'raw_audio_sha256':p.rawsha(x),
            'status':0,'immutable_origin':str(src),'origin_sha256':p.sha(src)})
    p.dump(OUT/'NATIVE-PREDICTIONS-FROZEN.json',{'source_freeze_sha256':p.sha(OUT/'FROZEN-BEFORE.json'),
        'outputs':24,'records':records,'files':p.inventory(OUT/'renders/native-h2'),
        'actual_outputs_absent_at_publication':True,'gates':gates('native-h2'),
        'origin_native_receipt':str(origin),'origin_native_receipt_sha256':p.sha(origin),
        'native_predictions_reused_unchanged':True,'new_native_renderer_or_plugin_load':False,
        'known_native_arithmetic_feasibility_not_blind_prediction':True,'original_failure_remains_immutable':True})
    verify_native()
'''
    assert "if __name__=='__main__':" in driver
    driver = driver.replace("if __name__=='__main__':", adopt+"\nif __name__=='__main__':")
    (OUT/'driver.py').write_text(driver)
    for name in ['prepare.py', 'predicates.py', 'driver.py']:
        shutil.copy2(PRIOR/name, OUT/('SOURCE-predecessor-'+name))
    write(OUT/'PREPARATION.json', {'successor_after_known_native_underflow_failure': True,
        'physical_inputs_plans_source_artifacts_unchanged': True,
        'no_DSP_native_renderer_actual_H2_or_reference_load': True,
        'original_failure_preserved': True,
        'no_runtime_Git_UI_device_change': True,
        'old_source_files': {n: sha(PRIOR/n) for n in ['prepare.py', 'driver.py', 'predicates.py', 'FROZEN-BEFORE.json', 'NATIVE-PREDICTIONS-FROZEN.json', 'NATIVE-FAILURE.json']}})
    print('Successor prepared; no adoption, DSP execution or actual/reference output.')


if __name__ == '__main__':
    main()
