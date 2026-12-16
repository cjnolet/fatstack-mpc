from pathlib import Path
import hashlib,json,subprocess,sys
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
read=lambda p:json.loads(Path(p).read_text())
def verify(files):
 for path,digest in files.items():assert sha(path)==digest,path
frozen=OUT/'SOURCE-FROZEN.json';authority=OUT/'ROOT-BUILD-GO.json'
go=read(authority)
assert go['source_freeze_sha256']==sha(frozen) and go['allowed_command_keys']==['composition']
assert go['one_candidate_only'] is True and go['no_library_load_or_audio_authorized'] is True
review=Path(go['independent_source_review']['path'])
assert sha(review)==go['independent_source_review']['sha256']
source=read(frozen);verify(source['files'])
model=OUT/'composition/model.cpp';bridge=OUT/'composition/bridge.cpp';library=OUT/'composition/render.dylib'
assert sha(model)=='5f6e5d7dd17a4aa4312ee3b07ff08f7c95b5089f74f08da2455014672ef1826f'
assert not library.exists() and not (OUT/'COMPILE-composition.json').exists()
command=read(OUT/'BUILD-COMMANDS.json')['commands']['composition']
assert command[0]=='/Library/Developer/CommandLineTools/usr/bin/clang++'
assert command[-3:]==[str(bridge),'-o',str(library)]
assert all(flag in command for flag in ('-fno-fast-math','-ffp-contract=off','-fno-associative-math','-nostdinc++','-isysroot'))
assert not any(flag in command for flag in ('-ffast-math','-Ofast'))
log=OUT/'compile-composition.log'
with log.open('x') as stream:result=subprocess.run(command,cwd=OUT,stdout=stream,stderr=subprocess.STDOUT)
verify(source['files'])
receipt=dict(source_freeze_sha256=sha(frozen),build_authorization_sha256=sha(authority),
 source_file=str(model),source_sha256=sha(model),source_diff_sha256=sha(OUT/'SOURCE-DIFF.patch'),
 bridge_sha256=sha(bridge),library_file=str(library),library_sha256=sha(library) if library.exists() else None,
 command=command,command_key='composition',build_commands_sha256=sha(OUT/'BUILD-COMMANDS.json'),
 returncode=result.returncode,log_file=str(log),log_sha256=sha(log),
 compiled_before_any_load_or_render=True,all_source_toolchain_pins_unchanged=True,
 no_canonical_build_no_plugin_install_no_model_or_audio_execution=True)
with (OUT/'COMPILE-composition.json').open('x') as stream:json.dump(receipt,stream,indent=2);stream.write('\n')
print(json.dumps(dict(returncode=result.returncode,library_sha256=receipt['library_sha256'],receipt_sha256=sha(OUT/'COMPILE-composition.json'))))
assert result.returncode==0,'Build failure preserved; no automatic retry or variant.'
