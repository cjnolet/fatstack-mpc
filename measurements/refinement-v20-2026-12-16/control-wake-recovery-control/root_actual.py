#!/usr/bin/env python3
"""Root reviewed actual VST3 containment of the single frozen H2 graph."""
from pathlib import Path
import hashlib,json,subprocess,sys,time
sys.dont_write_bytecode=True
B=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v20-2026-12-16')
A=B/'control-wake-recovery-actual-check';P=B/'control-wake-recovery-artifacts';C=B/'control-wake-recovery-artifacts-attempt2';OUT=Path(__file__).resolve().parent
PY='/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def dump(p,v):
 with Path(p).open('x')as s:json.dump(v,s,indent=2,allow_nan=False);s.write('\n')
assert sha(A/'SOURCE-LOCK.json')=='12b2c2c022b5d3fb1e23f10dcec6437bb830417cddaebce68e9565e39bd13107'
assert sha(A/'run.py')=='c8e299f1f5645f3e218a7e27981ffef6efae50f01fc3d37f998701aae61057e5'
for p,d in read(A/'SOURCE-LOCK.json')['files'].items():assert sha(p)==d
assert read(C/'RECEIPT-vst3.json')['returncode']==0 and read(C/'BUILD-COMPLETE.json')['all_inherited_compile_flags_exact']is True
bundle=C/'build-mac/FATSTACK_artefacts/Release/VST3/Fatstack.vst3'
inventory={str(p.resolve()):sha(p)for p in sorted(bundle.rglob('*'))if p.is_file()}
assert inventory==read(C/'RECEIPT-vst3.json')['artifact_files']
dump(A/'SOURCE-FROZEN.json',dict(source_lock_sha256=sha(A/'SOURCE-LOCK.json'),independent_source_review_passed=True,Root_read_complete_executor_and_preexecution_formatter_delta=True,all962_full_stereo_Floatword_equality_without_tolerance=True,actual_public_latency_metadata_required_zero=True))
dump(A/'CANDIDATE-BINDING.json',dict(bundle=str(bundle),bundle_files=inventory,exact_H2_source_sha256='677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6',plugin_version='0.2.9',build_succeeded=True,source_snapshot_sha256=sha(P/'SNAPSHOT.json'),build_receipt=dict(path=str(C/'RECEIPT-vst3.json'),sha256=sha(C/'RECEIPT-vst3.json'))))
for stage in ('known930','prefix32'):
 if stage=='prefix32':assert read(A/'RECEIPT-known930.json')['all_pass']is True
 dump(A/('ROOT-GO-'+stage+'.json'),dict(stage=stage,authorized=True,source_freeze_sha256=sha(A/'SOURCE-FROZEN.json'),candidate_binding_sha256=sha(A/'CANDIDATE-BINDING.json'),actual_candidate_only_no_reference_or_native_render=True))
 cmd=[PY,'-B',str(A/'run.py'),stage];log=OUT/('actual-'+stage+'.log');t=time.monotonic()
 print('START actual',stage,flush=True)
 with log.open('x')as stream:r=subprocess.run(cmd,cwd=A,stdout=stream,stderr=subprocess.STDOUT,timeout=7200)
 dump(OUT/('actual-'+stage+'-EXECUTION.json'),dict(command=cmd,returncode=r.returncode,elapsed_seconds=time.monotonic()-t,log_sha256=sha(log)))
 print('END actual',stage,r.returncode,flush=True);assert r.returncode==0,('Retained failure without retry',stage)
 receipt=read(A/('RECEIPT-'+stage+'.json'));assert receipt['all_pass']is True
 print(stage,receipt['records'],receipt['raw_stereo_words'],'words exact',receipt['all_reported_latencies_zero'],flush=True)
