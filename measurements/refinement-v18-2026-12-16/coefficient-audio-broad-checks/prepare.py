#!/usr/bin/env python3
"""Metadata/source helpers only; no compiler, numerical, WAV or DSP imports."""
from pathlib import Path
import argparse,hashlib,json,sys
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent
BASE=OUT.parents[2]
V15=BASE/'measurements/refinement-v15-2026-12-16/broad-checks'
V14=BASE/'measurements/refinement-v14-2026-12-16/color-eq-lowlevel'
V18=OUT.parent
TRIAL=V18/'coefficient-audio-composition'
CANONICAL=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
OLD=BASE/'measurements/refinement-v9-2026-12-15/gain-parameter-candidate/native209-build'
COMPILER=Path('/Library/Developer/CommandLineTools/usr/bin/clang++')
SDK=Path('/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk')
RAW_SHA='094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b'
NATIVE_SHA='4af1d673e8f003e7adc243eaef0119b3a8123c9a8f79d1cddf5a3a109bab02fc'
BRIDGE_SHA='cb6e63770045f65b4cbe4b551c151840b9006af7799c85cfddd9302585e734f9'
TOTAL_WORDS=1310264056
COUNTS={'benchmark822':822,'color24':24,'color_eq84':84}
COHORT_FIELDS=('suite','kind','family','rate','history','block','scalar')
MEAN_ALLOWANCE=1e-9
EXPECTED={'RECORDS.json': '47f914be980db26f0ff030c1abbc03daaaf5f51b9af3fa6b29b33c5c3bf36848', 'EXPECTED-INPUTS.json': '2351e93056f10dce3e0dc9e0af3eb1f6e717a6b2e8850358f32d319252aa8a94', 'COHORTS.json': '3258253540c53d14c866814466d61e1a811ab2f3d8a4d9e75ae69bc9b0b6e62c', 'BASELINE-PARITY.json': 'a7bfb376e2a60a44e73a6f0abbc415ef5e714d90d70076c1b81953a05dfacdb2', 'V16_run.py': 'dcd0f98ad64777cc6509932658d32aba6c99e16a672ed3e395ea0a9576b21c4e'}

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

def candidate_binding():
    binding=read(OUT/'CANDIDATE-BINDING.json')
    assert binding['status']=='ROOT_FROZEN_ONE_COMPOSITION_CANDIDATE', 'Candidate binding is deliberately unresolved until Root source freeze.'
    assert binding['candidate_count']==1 and binding['canonical_base_sha256']==RAW_SHA
    assert binding['source_file']==str(TRIAL/'composition/model.cpp')
    assert binding['source_freeze_file']==str(TRIAL/'SOURCE-FROZEN.json')
    assert binding['source_diff_file']==str(TRIAL/'SOURCE-DIFF.patch')
    assert binding['build_commands_file']==str(TRIAL/'BUILD-COMMANDS.json')
    assert binding['command_key']=='composition'
    assert binding['expected_library_file']==str(TRIAL/'composition/render.dylib')
    assert binding['expected_build_receipt_file']==str(TRIAL/'COMPILE-composition.json')
    for key in ('source','source_freeze','source_diff','build_commands'):
        digest=binding[key+'_sha256']
        assert isinstance(digest,str) and len(digest)==64
        assert sha(binding[key+'_file'])==digest
    source=read(binding['source_freeze_file']);verify(source['files'])
    assert source['files'][binding['source_file']]==binding['source_sha256']
    assert source['files'][binding['source_diff_file']]==binding['source_diff_sha256']
    assert source['files'][binding['build_commands_file']]==binding['build_commands_sha256']
    assert source['files'][str(TRIAL/'composition/bridge.cpp')]==BRIDGE_SHA
    return binding

def freeze():
    assert not (OUT/'FROZEN-BEFORE.json').exists() and not (OUT/'renders').exists()
    assert not (OUT/'ROOT-GO.json').exists(), 'Never reuse an old GO.'
    assert read(OUT/'PROTOCOL.json')['review_complete_before_freeze'] is True
    binding=candidate_binding()
    for name in ('RECORDS.json','EXPECTED-INPUTS.json','COHORTS.json'):
        assert sha(OUT/name)==EXPECTED[name]
    assert sha(CANONICAL/'plugins/Fatstack/src/Fatstack.cpp')==RAW_SHA
    assert sha(OLD/'render.dylib')==NATIVE_SHA and sha(OLD/'bridge.cpp')==BRIDGE_SHA
    assert sha(V15/'BASELINE-PARITY.json')==EXPECTED['BASELINE-PARITY.json']
    verify(read(OUT/'DATA-PINS.json')['files'])
    files=inventory(OUT)
    for path in [CANONICAL/'plugins/Fatstack/src/Fatstack.cpp',OLD/'render.dylib',OLD/'bridge.cpp',V15/'BASELINE-PARITY.json',*map(Path,[binding[k+'_file']for k in ('source','source_freeze','source_diff','build_commands')])]:files[str(path)]=sha(path)
    dump(OUT/'FROZEN-BEFORE.json',dict(files=files,records=930,raw_stereo_words=TOTAL_WORDS,
        data_pin_file=str(OUT/'DATA-PINS.json'),data_pin_sha256=sha(OUT/'DATA-PINS.json'),
        candidate_source_freeze_file=binding['source_freeze_file'],candidate_source_freeze_sha256=binding['source_freeze_sha256'],
        candidate_binding_sha256=sha(OUT/'CANDIDATE-BINDING.json'),canonical_raw_sha256=RAW_SHA,candidate_source_sha256=binding['source_sha256'],
        all_known930_original_source_data_and_manifest_hashes_verified_before_freeze=True,
        fresh72_offgrid32_C067_unread_and_external_to_this_harness=True,
        no_candidate_library_load_audio_or_new_numerical_output_by_this_harness=True,
        candidate_build_owned_by_separately_gated_runtime_source_work=True,root_GO_required_before_every_runner_stage=True))
    print(sha(OUT/'FROZEN-BEFORE.json'))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=('freeze',));args=parser.parse_args()
    freeze()
