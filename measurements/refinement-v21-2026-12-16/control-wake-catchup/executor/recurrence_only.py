"""Root-gated recurrence-only build/run; no audio/plugin/reference execution."""
from pathlib import Path
import argparse
import hashlib
import importlib.metadata
import json
import platform
import struct
import subprocess
import sys

sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent


def read(path):return json.loads(Path(path).read_text())
def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(1<<20),b''):h.update(block)
    return h.hexdigest()
def dump(path,value):
    with Path(path).open('x') as f:f.write(json.dumps(value,indent=2,allow_nan=False)+'\n')
def verify(files):
    for path,digest in files.items():assert sha(path)==digest,path


def check():
    frozen=read(OUT/'RECURRENCE-SOURCE-FROZEN.json');verify(frozen['files'])
    binding=read(OUT/'HEAD-BINDING.json')
    actual=subprocess.check_output(['/usr/bin/git','-C',binding['canonical'],'rev-parse','HEAD'],text=True).strip()
    assert actual==binding['canonical_head']=='74a41459e2fe61e1b23364b6e621b45af96271ea'
    verify(binding['canonical_files'])
    p=read(binding['python_runtime']['path']);assert sha(binding['python_runtime']['path'])==binding['python_runtime']['sha256']
    verify(p['files'])
    identity={'executable':str(Path(sys.executable).resolve()),'version':sys.version,'machine':platform.machine(),
        'pointer_bits':struct.calcsize('P')*8,'numpy_version':importlib.metadata.version('numpy'),
        'scipy_version':importlib.metadata.version('scipy')}
    assert identity==p['identity'] and not sys.flags.optimize
    for folder,expected in p['package_file_sets'].items():
        current=sorted(str(q.resolve())for q in Path(folder).rglob('*')if q.is_file()and'__pycache__'not in q.parts and q.suffix!='.pyc')
        assert current==expected,folder
    tools=read(binding['toolchain']['path']);assert sha(binding['toolchain']['path'])==binding['toolchain']['sha256'];verify(tools['files'])
    return {'canonical_head':actual,'runtime_manifest_sha256':binding['python_runtime']['sha256'],
        'identity':identity,'canonical_file_count':len(binding['canonical_files']),
        'toolchain_manifest_sha256':binding['toolchain']['sha256'],'source_freeze_sha256':sha(OUT/'RECURRENCE-SOURCE-FROZEN.json')}


def authorize(stage):
    a=read(OUT/('ROOT-GO-recurrence-'+stage+'.json'))
    assert a['authorized']is True and a['stage']=='recurrence-'+stage
    assert a['source_freeze_sha256']==sha(OUT/'RECURRENCE-SOURCE-FROZEN.json')
    assert a['canonical_head']==read(OUT/'HEAD-BINDING.json')['canonical_head']
    if stage=='run':
        build=read(OUT/'RECURRENCE-BUILD.json')
        assert a['build_receipt_sha256']==sha(OUT/'RECURRENCE-BUILD.json')
        assert build['all_pass']is True and sha(build['binary'])==build['binary_sha256']
    return a


def main(stage):
    auth=authorize(stage);before=check();error=None;code=None;after=None;post_error=None
    commands=read(OUT/'RECURRENCE-BUILD-COMMAND.json');binary=Path(commands['output'])
    log=OUT/('RECURRENCE-'+stage.upper()+'.raw.log')
    try:
        assert not log.exists()
        if stage=='build':assert not binary.exists()
        command=commands['command']if stage=='build'else[str(binary)]
        with log.open('x')as f:code=subprocess.run(command,stdout=f,stderr=subprocess.STDOUT,timeout=600).returncode
        assert code==0,('recurrence-'+stage,code)
        if stage=='run':
            result=read(log)
            assert result['all_exact_finite']is True and result['audio_or_reference_processed']is False
            assert result['realtime_budget_gate']is None and result['performance_observation_only_research']is True
    except BaseException as caught:error=repr(caught)
    finally:
        try:after=check();assert before==after
        except BaseException as caught:post_error=repr(caught)
        value={'stage':'recurrence-'+stage,'Root_GO_sha256':sha(OUT/('ROOT-GO-recurrence-'+stage+'.json')),
            'source_freeze_sha256':sha(OUT/'RECURRENCE-SOURCE-FROZEN.json'),
            'before':before,'after':after,'returncode':code,'error':error,'post_error':post_error,
            'raw_log':str(log),'raw_log_sha256':sha(log)if log.exists()else None,
            'binary':str(binary),'binary_sha256':sha(binary)if binary.exists()else None,
            'all_pass':code==0 and error is None and post_error is None,
            'no_audio_or_reference_process':True,'no_realtime_budget_or_promotion_claim':True,
            'all_failed_output_and_partial_binary_preserved_no_retry':True}
        dump(OUT/('RECURRENCE-'+stage.upper()+'.json'),value)
    assert value['all_pass'],value


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=('build','run'))
    main(parser.parse_args().stage)
