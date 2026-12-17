from pathlib import Path
import hashlib,json,sys
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path):return json.loads(Path(path).read_text())
def dump(path,value):
    with Path(path).open('x')as stream:json.dump(value,stream,indent=2,allow_nan=False);stream.write('\n')
def sha256_buffer(value):return hashlib.sha256(value.tobytes()).hexdigest()
def verify(files):
    for path,digest in files.items():assert sha(path)==digest,path

def source_check():
    frozen=read(OUT/'SOURCE-FROZEN.json')
    verify(frozen['files']);verify(frozen['external_source_files'])
    binding=read(OUT/'HEAD-BINDING.json');verify(binding['canonical_files'])
    verify(read(frozen['toolchain_metadata']['path'])['files'])
    runtime=read(frozen['python_runtime_metadata']['path'])
    verify(runtime['files'])
    assert Path(sys.executable).resolve()==Path(runtime['identity']['executable']).resolve()
    return frozen

def go(stage):
    frozen=source_check();receipt=read(OUT/('ROOT-GO-'+stage+'.json'))
    assert receipt['authorized']is True and receipt['stage']==stage
    assert receipt['source_freeze_sha256']==sha(OUT/'SOURCE-FROZEN.json')
    if stage in ('build-candidate','candidate'):
        parity=read(OUT/'BASELINE-PARITY.json')
        assert parity['all_six_full_words_exact_H2_cache']is True
        assert parity['all_six_original_scores_exact']is True
        assert receipt['baseline_parity_sha256']==sha(OUT/'BASELINE-PARITY.json')
        verify(parity['outputs'])
    return frozen,receipt
