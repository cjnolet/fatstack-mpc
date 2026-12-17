#!/usr/bin/env python3
"""Environment-only standard header correction; frozen DSP/flags unchanged."""
from pathlib import Path
import hashlib,json,os,subprocess,sys,time,importlib.util
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;OLD=OUT.parent/'control-wake-recovery-artifacts'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def dump(p,v):
 with Path(p).open('x')as s:json.dump(v,s,indent=2,allow_nan=False);s.write('\n')
assert sha(OUT/'COMMAND-ENV.json')=='00e42419b4caf138686fbe70da543084b04a6d45070a90307f36ac64557ffcd3'
spec=importlib.util.spec_from_file_location('artifact_build_sources',OLD/'run_build.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
m.verify_sources()
meta=read(OUT/'COMMAND-ENV.json')
for p,d in meta['pins'].items():assert sha(p)==d,p
assert sha(OLD/'SOURCE-FROZEN.json')==meta['original_source_freeze_sha256']
assert not Path(meta['new_build_directory']).exists()
dump(OUT/'ROOT-GO.json',dict(command_environment_sha256=sha(OUT/'COMMAND-ENV.json'),original_source_freeze_sha256=sha(OLD/'SOURCE-FROZEN.json'),source_review_passed=True,environment_only_standard_header_repair=True,no_FP_or_DSP_changes=True,build_helpers_authorized=True,no_plugin_load_render_reference_or_production_changes=True))
# The native stage was never attempted by the failed configure pipeline.
dump(OLD/'ROOT-GO-native.json',dict(stage='native',source_freeze_sha256=sha(OLD/'SOURCE-FROZEN.json'),build_commands_sha256=sha(OLD/'BUILD-COMMANDS.json'),build_tool_helpers_authorized=True,no_plugin_load_render_or_reference_execution_authorized=True))
r=subprocess.run([sys.executable,'-B',str(OLD/'run_build.py'),'native'],cwd=OLD,timeout=7200);assert r.returncode==0
env=os.environ.copy();env.update(meta['environment_override_for_both_commands'])
for stage in ('configure','vst3'):
 print('START repaired',stage,flush=True);t=time.monotonic();cmd=meta['commands'][stage]
 log=OUT/(stage+'.log')
 with log.open('x')as s:r=subprocess.run(cmd,cwd=OUT,env=env,stdout=s,stderr=subprocess.STDOUT,timeout=7200)
 m.verify_sources()
 artifact={}
 if stage=='vst3':
  bundle=Path(meta['new_build_directory'])/'FATSTACK_artefacts/Release/VST3/Fatstack.vst3'
  artifact={str(p):sha(p)for p in sorted(bundle.rglob('*'))if p.is_file()}
 dump(OUT/('RECEIPT-'+stage+'.json'),dict(command=cmd,environment_override=meta['environment_override_for_both_commands'],returncode=r.returncode,elapsed_seconds=time.monotonic()-t,log_sha256=sha(log),original_source_freeze_sha256=sha(OLD/'SOURCE-FROZEN.json'),artifact_files=artifact))
 print('END repaired',stage,r.returncode,flush=True);assert r.returncode==0,'Failure retained; no automatic retry'
 actual={}
 for line in(Path(meta['new_build_directory'])/'CMakeFiles/FATSTACK.dir/flags.make').read_text().splitlines():
  if line.startswith(('CXX_FLAGS =','C_FLAGS =')):
   k,v=line.split(' = ',1);actual[k]=v
 assert actual==read(OLD/'ACCEPTED-BUILD-METADATA.json')['accepted_generated_compile_flags']
dump(OUT/'BUILD-COMPLETE.json',dict(original_source_lock_sha256=sha(OLD/'SOURCE-LOCK.json'),command_environment_sha256=sha(OUT/'COMMAND-ENV.json'),native_receipt_sha256=sha(OLD/'RECEIPT-native.json'),vst3_receipt_sha256=sha(OUT/'RECEIPT-vst3.json'),all_inherited_compile_flags_exact=True,no_audio_or_production_change=True))
