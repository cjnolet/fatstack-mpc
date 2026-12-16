#!/usr/bin/env python3
"""Future Root-gated strict compile only. Never loads a library or processes audio."""
import argparse,subprocess,sys
sys.dont_write_bytecode=True
import prepare as p

def build(key):
 assert key in p.MODEL_KEYS
 go=p.read(p.OUT/'ROOT-BUILD-GO.json')
 assert go['source_freeze_sha256']==p.sha(p.OUT/'SOURCE-FROZEN.json')
 assert key in go['allowed_command_keys'] and go['one_physical_graph_only'] is True
 assert go['no_library_load_or_audio_authorized'] is True
 frozen=p.check_source_freeze()
 commands=p.read(p.OUT/'BUILD-COMMANDS.json');command=commands['commands'][key]
 model=p.OUT/key/'model.cpp';bridge=p.OUT/key/'bridge.cpp';library=p.OUT/key/'render.dylib'
 assert command[0]=='/Library/Developer/CommandLineTools/usr/bin/clang++'
 assert command[-3:]==[str(bridge),'-o',str(library)]
 assert all(flag in command for flag in ('-fno-fast-math','-ffp-contract=off','-fno-associative-math','-nostdinc++','-isysroot'))
 assert not any(flag in command for flag in ('-ffast-math','-Ofast'))
 assert p.sha(bridge)==p.BRIDGE_SHA
 assert not library.exists() and not (p.OUT/('COMPILE-'+key+'.json')).exists()
 log=p.OUT/('compile-'+key+'.log')
 with log.open('x') as stream:result=subprocess.run(command,cwd=p.OUT,stdout=stream,stderr=subprocess.STDOUT)
 p.check_source_freeze()
 receipt=dict(source_freeze_sha256=p.sha(p.OUT/'SOURCE-FROZEN.json'),build_GO_sha256=p.sha(p.OUT/'ROOT-BUILD-GO.json'),
  model_key=key,source_file=str(model),source_sha256=p.sha(model),bridge_file=str(bridge),bridge_sha256=p.sha(bridge),
  library_file=str(library),library_sha256=p.sha(library) if library.exists() else None,command=command,
  build_commands_sha256=p.sha(p.OUT/'BUILD-COMMANDS.json'),returncode=result.returncode,
  log_file=str(log),log_sha256=p.sha(log),compiled_before_any_load_or_render=True,all_source_runtime_toolchain_pins_unchanged=True)
 p.dump(p.OUT/('COMPILE-'+key+'.json'),receipt)
 print(result.returncode,receipt['library_sha256'],flush=True)
 assert result.returncode==0,'Failure retained. No automatic retry, source change or alternate graph.'

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('model',choices=p.MODEL_KEYS);args=parser.parse_args();build(args.model)
