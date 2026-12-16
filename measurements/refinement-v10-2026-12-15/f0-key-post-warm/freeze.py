#!/usr/bin/env python3
"""Freeze separate narrower protocol before any new actual/reference output."""
import pathlib,sys
sys.dont_write_bytecode=True
import driver as d
OUT=d.OUT;OLD=d.OLD
def main():
    assert not (OUT/'FROZEN-BEFORE.json').exists() and not (OUT/'renders').exists()
    assert not (OUT/'ROOT-GO.json').exists()
    oldf=d.read(OLD/'FROZEN-BEFORE.json');d.verify(oldf['files'])
    olda=d.read(OLD/'ARTIFACT-LOCK.json');d.verify(olda['pins'])
    reused=d.read(OUT/'REUSED-NATIVE-CONTROLS.json');d.verify(reused['files'])
    assert d.pair_guards('native-h2')==reused['new_conditional_pair_guards']
    assert reused['old_complete_guard_pass'] is False and reused['new_conditional_pair_guards']['all_pass']
    for q in (OUT/'source-snapshot').rglob('*'):
        if q.is_file():assert d.sha(q)==d.sha(OLD/'source-snapshot'/q.relative_to(OUT/'source-snapshot'))
    d.jobs()
    files=d.inventory(OUT)|d.inventory(OLD)|oldf['files']
    for key in ['reference_bundle','h2_bundle']:files|=d.inventory(olda['bindings'][key])
    artifact={'bindings':olda['bindings'],'pins':olda['pins'],'public_parameter_ids':olda['public_parameter_ids'],
      'raw_source_sha256':olda['raw_source_sha256'],
      'native_predictor_original_source':olda['native_predictor_original_source'],
      'original_artifact_lock':str(OLD/'ARTIFACT-LOCK.json'),
      'original_artifact_lock_sha256':d.sha(OLD/'ARTIFACT-LOCK.json'),
      'reused_native_receipt_sha256':d.sha(OUT/'REUSED-NATIVE-CONTROLS.json'),
      'same_inputs_source_native_predictor_actual_bundle_host_reference':True,
      'no_new_build_or_native_load':True}
    d.dump(OUT/'ARTIFACT-LOCK.json',artifact)
    files[str(OUT/'ARTIFACT-LOCK.json')]=d.sha(OUT/'ARTIFACT-LOCK.json')
    d.dump(OUT/'FROZEN-BEFORE.json',{'status':'STOP_FOR_ROOT_REVIEW_BEFORE_ANY_ACTUAL_OUTPUT',
      'bindings':artifact['bindings'],'public_parameter_ids':artifact['public_parameter_ids'],'files':files,
      'raw_source_sha256':artifact['raw_source_sha256'],
      'native_outputs':0,'reused_native_outputs':12,'actual_outputs':24,
      'original_failed_freeze_sha256':d.sha(OLD/'FROZEN-BEFORE.json'),
      'original_native_failure_sha256':d.sha(OLD/'NATIVE-FAILURE.json'),
      'new_conditional_guard_domain_live_seconds':[.3,2.],
      'full_primary_raw_all_samples':True,'original_cold_failures_not_erased':True,
      'reuse_receipt_sha256':d.sha(OUT/'REUSED-NATIVE-CONTROLS.json'),
      'protocol_sha256':d.sha(OUT/'PROTOCOL.json'),
      'root_GO_required':'ROOT-GO.json bindsnewfreezeSHA andstages h2-arm64,reference,analyze.',
      'no_product_source_UI_Git_device_build_network_changes':True})
    print('FreezeSHA256',d.sha(OUT/'FROZEN-BEFORE.json'),'dependencies',len(files))
if __name__=='__main__':main()

