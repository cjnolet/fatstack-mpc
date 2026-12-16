#!/usr/bin/env python3
"""Prepare narrower identification metadata; never create/rerender any audio."""
import ast,json,shutil,sys
from pathlib import Path
sys.dont_write_bytecode=True
import driver as d
OUT=d.OUT;OLD=d.OLD
def main():
    assert not (OUT/'JOBS.json').exists() and not (OUT/'renders').exists()
    assert not (OUT/'ROOT-GO.json').exists()
    assert d.sha(OLD/'FROZEN-BEFORE.json')=='28fa04338b192e344f2c12b110f6c2234a6a4fa27bc58268ed57dafff0848d2c'
    assert d.sha(OLD/'NATIVE-PREDICTIONS-FROZEN.json')=='8e23ea5c9a276cb7efbfb715d68f0f140ca3bf4a97c1207cebba5439a985e5d7'
    assert d.sha(OLD/'NATIVE-FAILURE.json')=='aeb2c47cd4d188731ef6f8cdd44f7041f92b1f7d55d85e775f67cdcb596c7dc4'
    original=d.read(OLD/'FROZEN-BEFORE.json');d.verify(original['files'])
    old_lock=d.read(OLD/'NATIVE-PREDICTIONS-FROZEN.json');d.verify(old_lock['files'])
    failed=[r['job'] for r in old_lock['pair_guards']['rows'] if not r['all_pass']]
    assert failed==['r44100-G0','r44100-G36']
    js=d.read(OLD/'JOBS.json')
    js['native_outputs']=0;js['reused_native_outputs']=12
    d.dump(OUT/'JOBS.json',js)
    protocol=d.read(OLD/'PROTOCOL.json')
    protocol['status']='PREPARED_FOR_ROOT_REVIEW_NO_NEW_NATIVE_OR_ACTUAL_OUTPUT'
    protocol['purpose']='Separate narrower live.3..2s linked pulse/release identification. Reused known native controls; new reference identification, not independent candidate validation.'
    protocol['history']['host_warmup_cycles']=0
    protocol['primary']='ALL complete original-position float32 stereo samples remain primary, includingprefix,coldstartup,pulse,releaseandtail. No alignment,normalization,trim,omittedcase or correction.'
    protocol['guards']={
      'conditional_window_live_seconds':[.3,2.],
      'low_conditional_stereo_peak_below_fs':.4,
      'strong_conditional_left_peak_below_fs':.8,
      'low_left_denominator_above_fs':1e-6,
      'denominator_window_live_seconds':[.3,2.],
      'input_left_activity_above_idle_multiple':1.25,
      'idle_threshold_fs':float.fromhex('0x1.4f8bp-17'),
      'settled_scaling_windows_live_seconds':[[.3,.4],[1.75,2.]],
      'power2_relation':'Literal float32 strongRight==32*lowRight inthese fixedwindows only.',
      'left_relation':'Literal strongLeft==lowLeft inthese fixedwindows only.',
      'complete_peaks':'Reportunconditionally forallroles includingknown44.1coldclipping; notanewlatequerygate.',
      'strong_right_limit':'Maycompress/clip; neverinverse its saturatedaudio.'}
    protocol['guard_interpretation']='Only live.3..2s iseligibleforconditionalqueryheadroom/denominator/scalingchecks. This narrowedknown-native domainwaschosenafterseeingtheoriginalnativecoldguardfailure. It doesnot establishwhole-fileuncompressedlowaudio or erasecoldhistory. No constantHPmagnitudeassumption. Referenceguardfailure retainsallfullrawmetrics andinvalidatesconditionalqueries.'
    protocol['prior_failed_study']={
      'root':str(OLD),'freeze_sha256':d.sha(OLD/'FROZEN-BEFORE.json'),
      'native_lock_sha256':d.sha(OLD/'NATIVE-PREDICTIONS-FROZEN.json'),
      'failure_sha256':d.sha(OLD/'NATIVE-FAILURE.json'),'failed_pairs':failed,
      'original_complete_peak_guard_below_fs':.4,
      'result':'Originaltwelve-conditionnativeinstrumentREMAINSFAILED; zeroactual/referenceoutputs.',
      'closed_study_untouched':True}
    protocol['stop_rules']=[
      'Noactualpluginload beforeROOT-GO bindsnewfreezeSHA andstage.',
      'Verifyall12oldnativehashes/rawhashes/source/artifactidentity andnewlateguards; nevernewnativeoutput.',
      'ActualARMH2mustmatchall12reusednativecompletefloat32recordings exactly before reference.',
      'ActualH2lateguardfailure stopsbeforereference andretainsallrawoutputs.',
      'Reference lateguardfailure retainsallrawoutputs/metrics andmarksconditionalqueriesinvalid; neverrelaxorre-render.']
    protocol['stages']=['prepareseparateprotocolandknown-native-reusemetadata','freezeallsource/artifacts/inputs/latecriteria',
      'rootreviewandGO','actualARMH2_12_exactoldnativeparity','reference12','rawandlateguarddescriptiveanalysis']
    protocol['conditional_gain_identification']['scope']='Descriptiveeffectivequiet-leftscalargain boundsONLY atfixedlive.3..2s queries underlatepairchecks. Intermediatefloatrounding andcoldhistorylimitthisprecisionmodel; noexactRorfit.'
    protocol['conditional_gain_identification']['inverse_law']='Anyall-floatR/gain-lawinverseorfitrequiresaseparatenewfrozenanalysisafteridentification. Noinverseorfitinthisstudy.'
    protocol['limits']='Fresh referenceidentification usingreusedpreviouslyviewedprivateH2controls/inputs; narrowerpost-warmconditionaldomainselectedaftercoldnativefailure. Fullrawprimarystillallsamples. Noindependentcandidatevalidation,whole-fileuncompressedclaim,whole-pluginidentity,newnativeaudio,sourcechange/build/Git/device/network.'
    d.dump(OUT/'PROTOCOL.json',protocol)
    shutil.copytree(OLD/'source-snapshot',OUT/'source-snapshot')
    for r in d.records():d.load(Path(r['input'])/r['probe'],r)
    guards=d.pair_guards('native-h2')
    assert guards['all_pass']
    for q in OUT.glob('*.py'):ast.parse(q.read_text(),filename=str(q))
    artifact=d.read(OLD/'ARTIFACT-LOCK.json')
    receipt={'status':'REUSED_IDENTIFICATION_PRIVATE_NATIVE_CONTROLS_NOT_NEW_PREDICTIONS',
      'old_study':str(OLD),'old_freeze_sha256':d.sha(OLD/'FROZEN-BEFORE.json'),
      'old_native_lock_sha256':d.sha(OLD/'NATIVE-PREDICTIONS-FROZEN.json'),
      'old_failure_sha256':d.sha(OLD/'NATIVE-FAILURE.json'),
      'old_complete_guard_pass':False,'old_failed_pairs':failed,
      'old_original_pair_guards':old_lock['pair_guards'],
      'records':old_lock['records'],'files':old_lock['files'],
      'raw_source_sha256':artifact['raw_source_sha256'],
      'native_predictor':artifact['bindings']['native_h2'],
      'native_predictor_sha256':d.sha(artifact['bindings']['native_h2']),
      'input_files':d.read(OLD/'INPUTS.json')['files'],
      'old_jobs_sha256':d.sha(OLD/'JOBS.json'),
      'new_conditional_pair_guards':guards,
      'selection_status':'Lateconditionaldomainselectedonknownnativefailure; notunseenvalidation.',
      'no_new_input_or_native_output':True,'no_actual_or_reference_output_yet':True}
    d.dump(OUT/'REUSED-NATIVE-CONTROLS.json',receipt)
    d.dump(OUT/'PREPARATION-REPORT.json',{'status':'PREPARED_NO_NEW_AUDIO',
      'input_count_reused':12,'native_count_reused':12,'new_input_outputs':0,'new_native_outputs':0,
      'original_failed_pairs_preserved':failed,'all_new_conditional_native_guards_pass':True,
      'old_87frozen_dependencies_and12nativehashes_verified':True,'scripts_AST_parse':True,
      'old_study_current_inventory':d.inventory(OLD),'new_actual_output_absent':not(OUT/'renders').exists()})
    print('Preparedreuseof12inputs/12nativecontrols; allnewlateguardspass. Originalcoldinstrumentremainsfailed; nonewaudio.')
if __name__=='__main__':main()

