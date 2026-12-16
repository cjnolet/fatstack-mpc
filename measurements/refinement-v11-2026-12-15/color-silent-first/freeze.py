#!/usr/bin/env python3
"""Pin prepared study and existing binaries. Does not load native/host/plugin."""
import platform, sys
from pathlib import Path
sys.dont_write_bytecode=True
import numpy as np
import scipy
import prepare as p
OUT=p.OUT

def main():
    assert not (OUT/'FROZEN-BEFORE.json').exists() and not (OUT/'renders').exists()
    assert not (OUT/'ROOT-GO.json').exists()
    old=p.read(p.V10/'f0-key-identification/ARTIFACT-LOCK.json')
    binding=old['bindings'];p.verify(old['pins'])
    expected={
      binding['host']:'245ccd388752bd79bbe64f10119592878f562d112175e264897fb1668b3ab341',
      str(Path(binding['reference_bundle'])/'Contents/MacOS/SausageFattener'):'0d71d09dc70f47df0932d73c9d23a4ca288f9b08789ffede5262801e6dadc93f',
      str(Path(binding['h2_bundle'])/'Contents/MacOS/Fatstack'):'60dca9648164b7601dc1b03803ab8b590214eafc6c70cbbbcbbd2c8afd071eaa',
      binding['native_h2']:'4af1d673e8f003e7adc243eaef0119b3a8123c9a8f79d1cddf5a3a109bab02fc'}
    p.verify(expected)
    assert p.sha(p.CANONICAL/'plugins/Fatstack/src/Fatstack.cpp')==p.RAW_SHA
    assert p.sha(p.SOURCE/'model.cpp')==p.RAW_SHA
    for q in (OUT/'source-snapshot').rglob('*'):
        if not q.is_file():continue
        original=(p.V9/'gain-parameter-candidate/project/desktop/PluginProcessor.cpp'
                  if q.name=='PluginProcessor.cpp' else p.SOURCE/q.relative_to(OUT/'source-snapshot'))
        assert p.sha(q)==p.sha(original),str(q)
    oldlock=p.read(p.OLD/'frozen-before.json')
    oldhosts={q:h for q,h in oldlock['files'].items() if 'FatstackRender' in q}
    assert len(oldhosts)==1 and set(oldhosts.values())=={expected[binding['host']]}
    refbinary=str(Path(binding['reference_bundle'])/'Contents/MacOS/SausageFattener')
    assert oldlock['files'][refbinary]==expected[refbinary]
    ids=old['public_parameter_ids']
    assert ids=={'h2-arm64':['1141971201','1071112432','94842723','3165055','1652125811','1886548852'],
                 'reference':['0','1','2']}
    calls=p.read(OUT/'NATIVE-CALLS.json')['calls']
    assert len(calls)==2 and [x['case'] for x in calls]==['quarter','eighth']
    for call,(_,_,norm,_) in zip(calls,p.SCALARS):
        assert np.asarray(call['initial_float32'],np.float32).tobytes()==np.asarray([.8,0.,1.,norm],np.float32).tobytes()
        assert call['event_frames_int32']==[p.GAIN_EVENT]
        assert np.asarray(call['event_values_float32_rowmajor'],np.float32).tobytes()==np.asarray(call['initial_float32'],np.float32).tobytes()
    commands={
      'review_only_check':[str(Path(sys.executable).resolve()),'-B',str(OUT/'driver.py'),'check'],
      'native_after_root_GO':[str(Path(sys.executable).resolve()),'-B',str(OUT/'driver.py'),'native'],
      'H2_after_native_lock_and_root_GO':[str(Path(sys.executable).resolve()),'-B',str(OUT/'driver.py'),'render','--role','h2-arm64'],
      'reference_after_H2_exactparity_and_root_GO':[str(Path(sys.executable).resolve()),'-B',str(OUT/'driver.py'),'render','--role','reference']}
    host_commands={role:['/usr/bin/arch','-arm64',binding['host'],'--plugin',binding['reference_bundle' if role=='reference' else 'h2_bundle'],
      '--input',str(OUT/'input'),'--output',str(OUT/'renders'/role),
      '--plan',str(OUT/('plan-reference.json' if role=='reference' else 'plan-own.json')),
      '--sample-rate','96000','--block-size','128'] for role in ['h2-arm64','reference']}
    p.dump(OUT/'EXECUTION-COMMANDS.json',{'status':'PROPOSED_ONLY_NOT_RUN',
      'commands':commands,'underlying_actual_host_argv_for_review_only':host_commands,
      'root_GO_schema':{'frozen_before_sha256':'SHA256ofFROZEN-BEFORE.json','stages':['native','h2-arm64','reference']},
      'additional_review_prerequisites':'Independent audit and kernel/extraction declarations mustbe frozenbeforeoutput; rootownsGO/execution.',
      'native_symbol_and_arrays':str(OUT/'NATIVE-CALLS.json'),
      'source_native_bridge':str(p.SOURCE/'bridge.cpp'),
      'no_hidden_warmup':'No --warmup argument; pinnedhostdefaultzero is checkedinactualmetadata; no latencycompensation.',
      'staged_order':'Native10publication thenactualH2_10exactparityandguards thenreference10; retainalllogs/manifests/failures.'})
    prior=[p.V10/'f0-key-identification/ARTIFACT-LOCK.json',p.V10/'f0-key-identification/PROTOCOL.json',
      p.V10/'f0-key-identification/freeze.py',p.V10/'f0-key-identification/driver.py',
      p.V9/'gain-parameter-candidate/ARTIFACT-LOCK.json',
      p.V9/'gain-parameter-candidate/SOURCE-FROZEN-BEFORE-BUILD.json',
      p.V9/'gain-parameter-candidate/project/desktop/PluginProcessor.cpp',
      p.OLD/'frozen-before.json',p.OLD/'DECLARATION.json',p.OLD/'plan.json',p.OLD/'run.py',
      p.OLD/'run-serialization-corrected.py',p.OLD/'gate-results.json',
      p.OLD.parent/'PREFLIGHT.json',p.OLD.parent/'preflight-results.json',p.OLD.parent/'public-gain-search.json',
      p.OLD.parent/'float-kernel/SUPPORTED-C1.json',p.OLD.parent/'float-kernel/DECLARATION.json',
      p.OLD.parent/'float-kernel/kernel.cpp',p.OLD.parent/'float-kernel/REPORT.md',
      p.BASE/'measurements/refinement-v8-2026-12-15/high-color-silent-first/REPORT.md',
      p.BASE/'measurements/refinement-v8-2026-12-15/dense-lf/DECLARATION.json',
      p.BASE/'measurements/refinement-v11-2026-12-15/color-identification/PROPOSAL.md',
      p.CANONICAL/'plugins/Fatstack/src/Fatstack.cpp',
      p.CANONICAL/'plugins/Fatstack/src/FastApproxMath.h',
      p.CANONICAL/'plugins/Fatstack/src/FloatGainMapping.h']
    files=p.inventory(OUT)|expected
    files|={str(q):p.sha(q) for q in prior}
    files|=p.inventory(p.SOURCE)
    for key in ['reference_bundle','h2_bundle']:files|=p.inventory(binding[key])
    for case in ['quarter','eighth']:
        folder=p.OLD/'reference'/case
        for q in [folder/'manifest.json',*[folder/probe for probe in p.PROBES]]:files[str(q)]=p.sha(q)
    for q in p.OLD.joinpath('input').glob('*.wav'):files[str(q)]=p.sha(q)
    for q in [Path(sys.executable).resolve(),Path(np.__file__),Path(scipy.__file__)]:files[str(q)]=p.sha(q)
    artifact={'bindings':binding,'pins':expected,'public_parameter_ids':ids,
      'canonical_source':str(p.CANONICAL/'plugins/Fatstack/src/Fatstack.cpp'),
      'raw_source_sha256':p.RAW_SHA,'native_predictor_original_source':str(p.SOURCE),
      'native_abi':p.read(OUT/'NATIVE-CALLS.json'),'H2_Gain_mapping':p.read(OUT/'GAIN-MAPPING.json'),
      'old_cold_host_sha256_equals_current':True,'old_reference_binary_sha256_equals_current':True,
      'historical_build_provenance':str(p.V9/'gain-parameter-candidate/SOURCE-FROZEN-BEFORE-BUILD.json'),
      'environment':{'python':sys.version,'numpy':np.__version__,'scipy':scipy.__version__,'platform':platform.platform()},
      'no_new_build_no_DSP_plugin_or_host_load':True,'stale_staging_root_source_not_used':True}
    p.dump(OUT/'ARTIFACT-LOCK.json',artifact)
    files[str(OUT/'ARTIFACT-LOCK.json')]=p.sha(OUT/'ARTIFACT-LOCK.json')
    p.dump(OUT/'FROZEN-BEFORE.json',{'status':'STOP_FOR_ROOT_REVIEW_BEFORE_ANY_NATIVE_OR_ACTUAL_OUTPUT',
      'bindings':binding,'public_parameter_ids':ids,'files':files,'raw_source_sha256':p.RAW_SHA,
      'conditions_per_role':10,'native_outputs':10,'actual_outputs':20,'new_input_files':5,
      'rate':p.RATE,'block':p.BLOCK,'frames':p.FRAMES,'protocol_sha256':p.sha(OUT/'PROTOCOL.json'),
      'old_fixed_C1_vector_sha256':p.sha(p.OLD.parent/'float-kernel/SUPPORTED-C1.json'),
      'no_output_directories_at_freeze':not (OUT/'renders').exists(),
      'root_GO_required':'ROOT-GO.json binds thisfreezeSHA andallowedstages; independent audit/kernel freezesprecedeoutput.',
      'no_source_UI_Git_device_build_network_changes':True})
    print('FreezeSHA256',p.sha(OUT/'FROZEN-BEFORE.json'),'dependencies',len(files))

if __name__=='__main__':main()
