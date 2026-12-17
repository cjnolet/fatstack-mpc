#!/usr/bin/env python3
"""Root-gated strict owned-core compile only; no library load or audio."""
import argparse,subprocess,sys
sys.dont_write_bytecode=True
import common as c

def main(key):
 assert key in('canonical209','instrumented')
 a=c.read(c.OUT/'ROOT-BUILD-GO.json');assert key in a['allowed_command_keys']
 assert a['source_freeze_sha256']==c.sha(c.OUT/'SOURCE-FROZEN.json')and a['no_library_load_or_audio_authorized']is True
 f=c.source_check();command=c.read(c.OUT/'BUILD-COMMANDS.json')['commands'][key]
 assert command[0]=='/Library/Developer/CommandLineTools/usr/bin/clang++'
 assert all(x in command for x in('-fno-fast-math','-ffp-contract=off','-fno-associative-math','-nostdinc++','-isysroot'))
 assert not any(x in command for x in('-ffast-math','-Ofast'))
 source=c.OUT/key/'model.cpp';bridge=c.OUT/key/'bridge.cpp';library=c.OUT/key/'render.dylib';log=c.OUT/('compile-'+key+'.log')
 assert command[-3:]==[str(bridge),'-o',str(library)]and not library.exists()
 assert not(c.OUT/('COMPILE-'+key+'.json')).exists()
 with log.open('x')as stream:result=subprocess.run(command,cwd=c.OUT,stdout=stream,stderr=subprocess.STDOUT)
 c.source_check()
 c.dump(c.OUT/('COMPILE-'+key+'.json'),dict(source_freeze_sha256=c.sha(c.OUT/'SOURCE-FROZEN.json'),
  build_GO_sha256=c.sha(c.OUT/'ROOT-BUILD-GO.json'),model_key=key,returncode=result.returncode,command=command,
  source_file=str(source),source_sha256=c.sha(source),bridge_file=str(bridge),bridge_sha256=c.sha(bridge),
  library_file=str(library),library_sha256=c.sha(library)if library.exists()else None,
  log_file=str(log),log_sha256=c.sha(log),compiled_before_any_load_or_audio=True))
 print(key,result.returncode,flush=True);assert result.returncode==0,'Compile failure retained; no automatic retry or altered source.'
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('key',choices=('canonical209','instrumented'));main(p.parse_args().key)
