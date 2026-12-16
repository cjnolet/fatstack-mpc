#!/usr/bin/env python3
"""Freeze physical inputs/plans/math/artifacts before any DSP/host output."""
import sys,platform
from pathlib import Path
sys.dont_write_bytecode=True
import numpy as np
import scipy
import prepare as p
OUT=p.OUT
def main():
    assert not(OUT/'FROZEN-BEFORE.json').exists() and not(OUT/'ROOT-GO.json').exists() and not(OUT/'renders').exists()
    old=p.read(p.V11/'color-silent-first/ARTIFACT-LOCK.json');binding=old['bindings'];ids=old['public_parameter_ids']
    pins={binding['host']:'245ccd388752bd79bbe64f10119592878f562d112175e264897fb1668b3ab341',
      str(Path(binding['reference_bundle'])/'Contents/MacOS/SausageFattener'):'0d71d09dc70f47df0932d73c9d23a4ca288f9b08789ffede5262801e6dadc93f',
      str(Path(binding['h2_bundle'])/'Contents/MacOS/Fatstack'):'60dca9648164b7601dc1b03803ab8b590214eafc6c70cbbbcbbd2c8afd071eaa',
      binding['native_h2']:'4af1d673e8f003e7adc243eaef0119b3a8123c9a8f79d1cddf5a3a109bab02fc'}
    p.verify(pins);assert p.sha(p.CANONICAL/'plugins/Fatstack/src/Fatstack.cpp')==p.RAW_SHA
    assert len(p.records())==24
    assert ids=={'h2-arm64':['1141971201','1071112432','94842723','3165055','1652125811','1886548852'],'reference':['0','1','2']}
    for q in (OUT/'source-snapshot').rglob('*'):
        if q.is_file():assert p.sha(q)==p.sha(p.SOURCE/q.relative_to(OUT/'source-snapshot'))
    commands={'check':[str(Path(sys.executable).resolve()),'-B',str(OUT/'driver.py'),'check'],
      'native_after_audit_and_rootGO':[str(Path(sys.executable).resolve()),'-B',str(OUT/'driver.py'),'native'],
      'H2_after_native24':[str(Path(sys.executable).resolve()),'-B',str(OUT/'driver.py'),'render','--role','h2-arm64'],
      'reference_after_H2parity_rootGO_and_kerneldeclaration':[str(Path(sys.executable).resolve()),'-B',str(OUT/'driver.py'),'render','--role','reference'],
      'complete_readonly_scores':[str(Path(sys.executable).resolve()),'-B',str(OUT/'driver.py'),'analyze']}
    p.dump(OUT/'EXECUTION-COMMANDS.json',{'commands':commands,'not_executed':True,
      'root_GO_schema':{'frozen_before_sha256':'SHA256ofFROZEN-BEFORE.json','stages':['native','h2-arm64','reference']},
      'review_prerequisites':'Independentauditfreeze beforeanyDSP/hostoutput; rootreviewsseparatekernelpredeclarationbeforenewreferenceoutput. Maineligibilitydoesnotauthorizeextraction.',
      'fresh_instance':'Eachnativecallandactualinputfilestartsafreshinstance; nohiddenwarmup/latencycompensation.',
      'native_symbol':'render_schedule',
      'native_signature':'int(int,const float*inputStereo,float*outputStereo,const float*initial4,int,const int32_t*eventFrames,const float*eventValues4rowmajor,int,double)',
      'native_parameter_order':['Output','Fatness','Color','Gain'],'event_count':1})
    artifact={'bindings':binding,'pins':pins,'public_parameter_ids':ids,'raw_source_sha256':p.RAW_SHA,
      'canonical_source':str(p.CANONICAL/'plugins/Fatstack/src/Fatstack.cpp'),'native_original_source':str(p.SOURCE),
      'native_bridge_sha256':p.sha(p.SOURCE/'bridge.cpp'),'no_build_no_renderer_or_plugin_load':True,
      'environment':{'python':sys.version,'numpy':np.__version__,'scipy':scipy.__version__,'platform':platform.platform()}}
    p.dump(OUT/'ARTIFACT-LOCK.json',artifact)
    files=p.inventory(OUT)|pins
    for key in ['reference_bundle','h2_bundle']:files|=p.inventory(binding[key])
    for q in [p.CANONICAL/'plugins/Fatstack/src/Fatstack.cpp',p.CANONICAL/'plugins/Fatstack/src/FastApproxMath.h',
      p.CANONICAL/'plugins/Fatstack/src/FloatGainMapping.h',p.SOURCE/'bridge.cpp',
      p.V11/'color-silent-first/ARTIFACT-LOCK.json',p.V11/'color-silent-first/GAIN-MAPPING.json',
      p.V11/'color-silent-first-audit/RESULTS.json',p.V11/'color-silent-first-audit/REPORT.md',
      p.BASE/'measurements/refinement-v8-2026-12-15/reference-floor-identification/REPORT.md',
      p.BASE/'measurements/refinement-v8-2026-12-15/reference-floor-identification/SILENCE-FINDINGS.json',
      p.BASE/'measurements/refinement-v8-2026-12-15/reference-floor-identification/NONZERO-ASSESSMENT.json',
      p.MATH/'FROZEN-BEFORE-MATH.json',p.MATH/'instrument_math.py',p.MATH/'DECLARATION.json',
      p.MATH/'SYNTHETIC-RESULTS.json',p.MATH/'PUBLIC-GUARD-MATH.json',p.MATH/'C1-FEASIBILITY.json',
      p.MATH/'REPORT.md',p.MATH/'THIRD_PARTY_NOTICES.txt',
      Path(sys.executable).resolve(),Path(np.__file__),Path(scipy.__file__)]:files[str(q)]=p.sha(q)
    p.dump(OUT/'FROZEN-BEFORE.json',{'status':'HOLD_FOR_INDEPENDENT_AUDIT_AND_ROOT_GO_BEFORE_ANY_DSP_OR_HOST_OUTPUT',
      'bindings':binding,'public_parameter_ids':ids,'files':files,'raw_source_sha256':p.RAW_SHA,
      'conditions_per_role':24,'main_conditions':20,'negative_conditions':4,'native_outputs':24,'actual_outputs':48,
      'input_WAVs':12,'rate':p.RATE,'block':p.BLOCK,'warmup_cycles':0,
      'source_guard_math_freeze_sha256':p.sha(p.MATH/'FROZEN-BEFORE-MATH.json'),
      'protocol_sha256':p.sha(OUT/'PROTOCOL.json'),'no_output_directories_at_freeze':not(OUT/'renders').exists(),
      'oldV11_C1_eligibility_remains_false':True,'coefficient_extraction_authorized':False,
      'no_DSP_formula_production_Git_UI_device_changes':True})
    print('StudyFreezeSHA',p.sha(OUT/'FROZEN-BEFORE.json'),'dependencies',len(files))
if __name__=='__main__':main()
