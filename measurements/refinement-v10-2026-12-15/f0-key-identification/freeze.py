#!/usr/bin/env python3
"""Bind existing artifacts and prepared inputs/scripts; no build or DSP load."""
import pathlib,platform,sys
sys.dont_write_bytecode=True
import numpy as np
import scipy
import driver as d
OUT=d.OUT
BASE=OUT.parents[2]
V9=BASE/'measurements/refinement-v9-2026-12-15'
def main():
    assert not (OUT/'FROZEN-BEFORE.json').exists() and not (OUT/'renders').exists()
    assert not (OUT/'ROOT-GO.json').exists(),'Root approval follows the completed freeze'
    d.jobs()
    old=d.read(V9/'gain-inverse-confirmation/FROZEN-BEFORE.json')
    binding={k:old['bindings'][k] for k in ['host','reference_bundle','h2_bundle','native_h2']}
    pins={
        binding['host']:'245ccd388752bd79bbe64f10119592878f562d112175e264897fb1668b3ab341',
        str(pathlib.Path(binding['reference_bundle'])/'Contents/MacOS/SausageFattener'):'0d71d09dc70f47df0932d73c9d23a4ca288f9b08789ffede5262801e6dadc93f',
        str(pathlib.Path(binding['h2_bundle'])/'Contents/MacOS/Fatstack'):'60dca9648164b7601dc1b03803ab8b590214eafc6c70cbbbcbbd2c8afd071eaa',
        binding['native_h2']:'4af1d673e8f003e7adc243eaef0119b3a8123c9a8f79d1cddf5a3a109bab02fc'}
    d.verify(pins)
    for key in ['host','native_h2']:assert old['files'][binding[key]]==pins[binding[key]]
    source=V9/'gain-parameter-candidate/native209-build'
    for p in sorted((OUT/'source-snapshot').rglob('*')):
        if p.is_file():assert d.sha(p)==d.sha(source/p.relative_to(OUT/'source-snapshot')),str(p)
    ids={}
    for role in ['h2-arm64','reference']:
        q=V9/'gain-inverse-confirmation/renders'/role/'r48000/G4/manifest.json'
        ids[role]=[str(x['id']) for x in d.read(q)['actual_parameters']]
        pins[str(q)]=d.sha(q)
    assert ids=={'h2-arm64':['1141971201','1071112432','94842723','3165055','1652125811','1886548852'],
                'reference':['0','1','2']}
    for q in [V9/'gain-inverse-confirmation/FROZEN-BEFORE.json',
              V9/'gain-parameter-candidate/ARTIFACT-LOCK.json',
              V9/'gain-parameter-candidate/SOURCE-FROZEN-BEFORE-BUILD.json',
              V9/'gain-parameter-candidate/project/desktop/PluginProcessor.cpp']:
        pins[str(q)]=d.sha(q)
    files=d.inventory(OUT)|pins
    for key in ['reference_bundle','h2_bundle']:files|=d.inventory(binding[key])
    for q in [pathlib.Path(sys.executable).resolve(),pathlib.Path(np.__file__),pathlib.Path(scipy.__file__)]:
        files[str(q)]=d.sha(q)
    d.dump(OUT/'ARTIFACT-LOCK.json',{'bindings':binding,'pins':pins,'public_parameter_ids':ids,
      'raw_source_sha256':d.sha(OUT/'source-snapshot/model.cpp'),
      'native_predictor_original_source':str(source),
      'environment':{'python':sys.version,'numpy':np.__version__,'scipy':scipy.__version__,'platform':platform.platform()},
      'no_new_build':True,'no_plugin_or_DSP_load':True})
    files[str(OUT/'ARTIFACT-LOCK.json')]=d.sha(OUT/'ARTIFACT-LOCK.json')
    d.dump(OUT/'FROZEN-BEFORE.json',{'status':'STOP_FOR_ROOT_REVIEW_BEFORE_ANY_NATIVE_OR_ACTUAL_OUTPUT',
      'bindings':binding,'public_parameter_ids':ids,'files':files,
      'raw_source_sha256':d.sha(OUT/'source-snapshot/model.cpp'),
      'native_outputs':12,'actual_outputs':24,'new_conditions_per_role':12,
      'no_output_directories_at_freeze':not (OUT/'renders').exists(),
      'root_GO_required':'ROOT-GO.json mustbind thisfreezeSHA andcontain allowedstages native,h2-arm64,reference,analyze.',
      'protocol_sha256':d.sha(OUT/'PROTOCOL.json'),'no_product_source_UI_Git_device_build_network_changes':True})
    print('FreezeSHA256',d.sha(OUT/'FROZEN-BEFORE.json'),'dependencies',len(files))
if __name__=='__main__':main()

