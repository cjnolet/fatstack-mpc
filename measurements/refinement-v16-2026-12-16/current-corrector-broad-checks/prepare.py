#!/usr/bin/env python3
"""Source/metadata preparation only; no numerical, compiler or audio imports."""
from pathlib import Path
import argparse,ast,hashlib,json,shutil,sys
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent
BASE=OUT.parents[2]
V15=BASE/'measurements/refinement-v15-2026-12-16/broad-checks'
V14=BASE/'measurements/refinement-v14-2026-12-16/color-eq-lowlevel'
V16=OUT.parent
TRIAL=V16/'current-corrector-runtime'
RATIONALE=V16/'current-corrector-review'
CANONICAL=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
OLD=BASE/'measurements/refinement-v9-2026-12-15/gain-parameter-candidate/native209-build'
COMPILER=Path('/Library/Developer/CommandLineTools/usr/bin/clang++')
SDK=Path('/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk')
RAW_SHA='094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b'
NATIVE_SHA='4af1d673e8f003e7adc243eaef0119b3a8123c9a8f79d1cddf5a3a109bab02fc'
BRIDGE_SHA='cb6e63770045f65b4cbe4b551c151840b9006af7799c85cfddd9302585e734f9'
CANDIDATE_SHA='0987871d4e063ea1161576e9294b57bf117b24c75259e1dd39632805569eeb19'
TOTAL_WORDS=1310264056
COUNTS={'benchmark822':822,'color24':24,'color_eq84':84}
COHORT_FIELDS=('suite','kind','family','rate','history','block','scalar')
MEAN_ALLOWANCE=1e-9
FRESH_LOCK=V16/'fresh-validation/INPUTS-PLANS-LOCK.json'
FRESH_LOCK_SHA='4d6302bc42caa9a78fb76c0ad5e12ca1bec055db28ac193c7e9ae407cd71b9d1'
EXPECTED={'RECORDS.json':'47f914be980db26f0ff030c1abbc03daaaf5f51b9af3fa6b29b33c5c3bf36848',
 'EXPECTED-INPUTS.json':'2351e93056f10dce3e0dc9e0af3eb1f6e717a6b2e8850358f32d319252aa8a94',
 'COHORTS.json':'3258253540c53d14c866814466d61e1a811ab2f3d8a4d9e75ae69bc9b0b6e62c',
 'BASELINE-PARITY.json':'a7bfb376e2a60a44e73a6f0abbc415ef5e714d90d70076c1b81953a05dfacdb2',
 'run.py':'322a8b6f08e536cd192baf029391503d3e9c6e1094536c2129727c6344076525',
 'prepare.py':'e017d1965ef377e3aaee1750694ae6c4927e58a4e1f65390453d6a74903aa235'}

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1<<20),b''):h.update(block)
    return h.hexdigest()
def read(path):return json.loads(Path(path).read_text())
def dump(path,value):
    with Path(path).open('x') as stream:stream.write(json.dumps(value,indent=2,allow_nan=False)+'\n')
def verify(files):
    for path,digest in files.items():assert sha(path)==digest,path
def inventory(folder):return {str(p):sha(p) for p in sorted(Path(folder).rglob('*')) if p.is_file()}

def target_keys(rows):
    result = [r['key'] for r in rows if r['suite'] == 'color_eq84' and
              r['kind'] == 'low' and r['rate'] == 96000 and
              r['history'] == 'immediate' and r['color'] in (.125, .25)]
    assert len(result) == 4
    return result

def prepare():
    assert not (OUT/'RECORDS.json').exists() and not (OUT/'renders').exists()
    for name,digest in EXPECTED.items():assert sha(V15/name)==digest,name
    assert sha(CANONICAL/'plugins/Fatstack/src/Fatstack.cpp')==RAW_SHA
    assert sha(OLD/'render.dylib')==NATIVE_SHA and sha(OLD/'bridge.cpp')==BRIDGE_SHA
    assert sha(TRIAL/'current-corrector/model.cpp')==CANDIDATE_SHA
    assert sha(RATIONALE/'SOURCE-RECEIPT.json')=='636e1fe7f87ca7b23b36eee55203c266341bd29818c3d01f92540409f906d8cc'
    for name in ('RECORDS.json','EXPECTED-INPUTS.json','COHORTS.json'):
        shutil.copy2(V15/name,OUT/name);assert sha(OUT/name)==EXPECTED[name]
    rows=read(OUT/'RECORDS.json')['records'];assert len(rows)==930
    inherited=read(OUT/'EXPECTED-INPUTS.json')['files'];selected={}
    for row in rows:
        for path in [row['input'],row['golden'],row['reference'],*row['manifests'].values()]:
            selected[path]=inherited[path]
    selected[str(V14/'FREQUENCIES.json')]=sha(V14/'FREQUENCIES.json')
    dump(OUT/'DATA-PINS.json',dict(files=selected,
        policy='Relevant immutable930 input/golden/reference/manifest pins only. Old live-document hashes are historical, not falsely asserted unchanged.',
        expected_inputs_exact_copy_sha256=EXPECTED['EXPECTED-INPUTS.json']))
    oldsource=(V15/'run.py').read_text();tree=ast.parse(oldsource)
    names=('api','load','render','rawsha','metric','windows','score','save','response','aggregates')
    snippets={n.name:ast.get_source_segment(oldsource,n) for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names}
    assert set(snippets)==set(names)
    header='"""Unchanged pure V15 native API/metric/response helpers; new gates live in run.py."""\nimport ctypes,math\nimport numpy as np\nfrom scipy.io import wavfile\nimport prepare as p\n\n'
    (OUT/'shared_metrics.py').write_text(header+'\n\n'.join(snippets[name] for name in names)+'\n')
    oldprepare=(V15/'prepare.py').read_text();ptree=ast.parse(oldprepare)
    metadata_names=('target_keys','latency_metadata')
    metadata={n.name:ast.get_source_segment(oldprepare,n) for n in ptree.body if isinstance(n,ast.FunctionDef) and n.name in metadata_names}
    assert set(metadata)==set(metadata_names)
    # These resolver functions are copied into a separate source module without
    # changing their bodies; globals are this metadata-only module's primitives.
    (OUT/'metadata_resolver.py').write_text('"""Unchanged V15 metadata resolvers."""\nfrom pathlib import Path\nfrom prepare import sha,read\n\n'+'\n\n'.join(metadata[name] for name in metadata_names)+'\n')
    dump(OUT/'SHARED-SOURCE-PROVENANCE.json',dict(V15_run_sha256=EXPECTED['run.py'],
        V15_prepare_sha256=EXPECTED['prepare.py'],functions={name:hashlib.sha256(text.encode()).hexdigest() for name,text in (snippets|metadata).items()},
        exact_function_bodies_unchanged=True,no_module_import_or_numerical_execution=True))
    shutil.copy2(CANONICAL/'LICENSE',OUT/'LICENSE')
    local=V16/'color-time-history'
    dump(OUT/'KNOWN-BASELINE.json',dict(file=str(V15/'BASELINE-PARITY.json'),sha256=EXPECTED['BASELINE-PARITY.json'],
        canonical_raw_sha256=RAW_SHA,accepted_native_sha256=NATIVE_SHA,bridge_sha256=BRIDGE_SHA,
        adoption='All930 known baseline metrics and exact prior actualH2/native proof are adopted by hash. No newbaseline render, libraryload, audio decode or1.3Bword baseline rescore is required.',
        known_local8_companion=dict(records_file=str(local/'RECORDS.json'),records_sha256=sha(local/'RECORDS.json'),
            freeze_file=str(local/'FROZEN-BEFORE.json'),freeze_sha256=sha(local/'FROZEN-BEFORE.json'),
            old_RESULTS_file=str(local/'analysis/RESULTS.json'),old_RESULTS_sha256=sha(local/'analysis/RESULTS.json'),
            required_before_any_promotion=True,known_data_not_fresh_validation=True)))
    for path in OUT.glob('*.py'):ast.parse(path.read_text(),filename=str(path))
    print('Prepared unchanged930metadata/known-baseline links and exact helper bodies; no numerical imports, outputs or compilation.')

def freeze():
    assert not (OUT/'FROZEN-BEFORE.json').exists() and not (OUT/'renders').exists()
    assert read(OUT/'PROTOCOL.json')['review_complete_before_freeze'] is True
    source_freeze=TRIAL/'SOURCE-FROZEN.json';source=read(source_freeze);verify(source['files'])
    assert sha(TRIAL/'current-corrector/model.cpp')==CANDIDATE_SHA
    assert sha(FRESH_LOCK)==FRESH_LOCK_SHA
    fresh=read(FRESH_LOCK);verify(fresh['files']);verify(fresh['context_pins'])
    assert fresh['candidate_audio_held_by_Root_during_preparation'] is True
    assert fresh['no_output_measurement_or_evaluation'] is True
    verify(read(OUT/'DATA-PINS.json')['files'])
    files=inventory(OUT)
    for path in [V15/name for name in EXPECTED]:files[str(path)]=sha(path)
    for path in [CANONICAL/'plugins/Fatstack/src/Fatstack.cpp',OLD/'render.dylib',OLD/'bridge.cpp',
            source_freeze,FRESH_LOCK,RATIONALE/'SOURCE-RECEIPT.json',RATIONALE/'RATIONALE.md',RATIONALE/'PRIOR-INVENTORY.json',
            RATIONALE/'KNOWN-SCALAR-EVIDENCE.json']:
        files[str(path)]=sha(path)
    dump(OUT/'FROZEN-BEFORE.json',dict(files=files,records=930,raw_stereo_words=TOTAL_WORDS,
        data_pin_file=str(OUT/'DATA-PINS.json'),data_pin_sha256=sha(OUT/'DATA-PINS.json'),
        candidate_source_freeze_file=str(source_freeze),candidate_source_freeze_sha256=sha(source_freeze),
        fresh_input_plan_lock_file=str(FRESH_LOCK),fresh_input_plan_lock_sha256=FRESH_LOCK_SHA,
        all_original_data_and_fresh_source_input_hashes_verified_before_freeze=True,
        canonical_raw_sha256=RAW_SHA,candidate_source_sha256=CANDIDATE_SHA,
        no_candidate_library_load_audio_or_new_numerical_output_by_this_harness=True,
        candidate_build_owned_by_separately_gated_runtime_source_work=True,
        root_GO_required_before_every_runner_stage=True))
    print(sha(OUT/'FROZEN-BEFORE.json'))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=('prepare','freeze'));args=parser.parse_args()
    globals()[args.stage]()
