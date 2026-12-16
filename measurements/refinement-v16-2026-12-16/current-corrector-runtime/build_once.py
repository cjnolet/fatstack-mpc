#!/usr/bin/env python3
"""Root-gated single native compile only. Never import/load/render DSP or plugins."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,subprocess,sys
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1<<20),b''):h.update(block)
    return h.hexdigest()
def read(path):return json.loads(Path(path).read_text())
def verify(files):
    for path,digest in files.items():assert sha(path)==digest,path
def dump(path,value):
    with Path(path).open('x') as stream:stream.write(json.dumps(value,indent=2,allow_nan=False)+'\n')

def main():
    assert len(sys.argv)==1,'No command/source/output overrides are accepted.'
    freeze_path=OUT/'SOURCE-FROZEN.json';frozen=read(freeze_path);verify(frozen['files'])
    go_path=OUT/'ROOT-BUILD-GO.json';go_hash=sha(go_path);go=read(go_path)
    assert go['source_freeze_sha256']==sha(freeze_path)
    assert go['allow_one_candidate_compile'] is True and go['candidate_name']=='current-corrector'
    safety=Path(frozen['safety_eligibility_file'])
    assert sha(safety)==go['safety_eligibility_sha256']==frozen['safety_eligibility_sha256']
    eligibility=read(safety)
    assert eligibility['status']=='SAFETY_EQUIVALENCE_PASS_FOR_ROOT_NATIVE_BUILD_REVIEW_ONLY'
    assert eligibility['all11_old_objects_exact'] is True
    assert eligibility['nonfinite_or_unsafe_evaluated_or_skipped_frames']==0
    assert eligibility['cpp_source_order_review_passed'] is True
    command=read(OUT/'BUILD-COMMANDS.json')['commands']['current-corrector']
    assert command==frozen['build_command']
    source=OUT/'current-corrector/model.cpp';bridge=OUT/'current-corrector/bridge.cpp'
    library=OUT/'current-corrector/render.dylib';receipt=OUT/'COMPILE-current-corrector.json'
    assert sha(source)==frozen['candidate_source_sha256']
    assert str(bridge)==command[-3] and command[-2]=='-o' and command[-1]==str(library)
    assert not library.exists() and not receipt.exists()
    assert not (OUT.parent/'current-corrector-broad-checks/OUTPUTS-FROZEN.json').exists()
    assert not (OUT.parent/'current-corrector-broad-checks/renders/candidate').exists()
    assert not (OUT.parent/'fresh-validation/renders').exists()
    log=OUT/'compile-current-corrector.log';started=datetime.now(timezone.utc).isoformat()
    with log.open('x') as stream:result=subprocess.run(command,stdout=stream,stderr=subprocess.STDOUT)
    verify(frozen['files']);assert sha(go_path)==go_hash
    value=dict(source_file=str(source),source_sha256=sha(source),source_diff_sha256=sha(OUT/'SOURCE-DIFF.patch'),
        source_freeze_sha256=sha(freeze_path),bridge_sha256=sha(bridge),
        library_file=str(library),library_sha256=sha(library) if library.exists() else None,
        command=command,returncode=result.returncode,compiled_before_any_load_or_render=True,
        no_library_model_or_plugin_loaded_by_this_script=True,candidate_count=1,
        root_build_go_sha256=go_hash,safety_eligibility_sha256=sha(safety),
        log_file=str(log),log_sha256=sha(log),started_UTC=started,finished_UTC=datetime.now(timezone.utc).isoformat(),
        all_source_pins_unchanged_after_compile=True,no_production_installation_or_Git_mutation=True)
    dump(receipt,value)
    assert result.returncode==0 and library.exists(),'Compile failure retained; no retry or library load.'
    print('Compiled exactly one candidate; source/library receipt saved. No load or render.')

if __name__=='__main__':main()
