"""Compact public metrics from an explicit three-file qualification whitelist.

No recursive discovery, private-analysis access, vendor artifacts, measured
coefficient tuples, input/reference PCM, or compiled payloads are included.
"""
from pathlib import Path
import hashlib,json

S=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v27-2026-12-18/hundred-agents-round3/final-port-v3')
O=Path(__file__).resolve().parent

def read(name):return json.loads((S/name).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(name,d):(O/name).write_text(json.dumps(d,indent=2,allow_nan=False)+'\n')
def score(rows,window,channel='stereo'):
 q=[x for x in rows if x['window']==window and x['channel']==channel]
 assert len(q)<=1,(window,channel)
 if not q:return None
 return {k:q[0][k] for k in ['begin','end','peak','rms','unequal_words','words']}

W=read('weak102/RESULT.json');B=read('broad141/RESULT.json')
assert W['technical_pass'] and W['source_pins_verified'] and W['conditions']==102
assert B['technical_pass'] and B['pins_reverified'] and len(B['results'])==141
weak=[];active_total=0
for r in W['results']:
 windows={name:score(r['scores'],name) for name in ['prime','transition','late']}
 assert all(q and q['unequal_words']==0 and q['peak']==0 and q['rms']==0 for q in windows.values())
 assert all(x['unequal_words']==0 for x in r['scores'] if x['window'] in ['prime','transition','late','first100ms'])
 active=sum(q['words'] for q in windows.values());active_total+=active
 weak.append({'group':r['group'],'key':r['key'],'full_stereo':score(r['scores'],'full'),
  'active_interval':{'begin':672017,'end':833553,'Float_words':active,'unequal_words':0,'both_channels_exact':True},
  'candidate_raw_sha256':r['candidate_raw_sha256'],'reference_raw_sha256':r['reference_raw_sha256']})
assert len(weak)==102 and active_total==32953344
broad=[]
for r in B['results']:
 assert r['candidate_raw_sha256']==r['conditional_raw_sha256']
 broad.append({'index':r['index'],'id':r['id'],'case_name':r['case']['name'],
  'candidate_full':score(r['scores'],'full'),'main43_full':score(r['main43_scores'],'full'),
  'candidate_full_LEFT':score(r['scores'],'full','LEFT'),'candidate_full_RIGHT':score(r['scores'],'full','RIGHT'),
  'candidate_after_one_second':score(r['scores'],'after_one_second'),
  'main43_after_one_second':score(r['main43_scores'],'after_one_second'),
  'candidate_raw_sha256':r['candidate_raw_sha256'],'reference_raw_sha256':r['reference_raw_sha256']})
fullpass=lambda rows,field:sum(r[field]['peak']<=1e-6 for r in rows)
assert fullpass(broad,'candidate_full')==70 and fullpass(broad,'main43_full')==49
lost=[r['id'] for r in broad if r['main43_full']['peak']<=1e-6<r['candidate_full']['peak']]
assert not lost
peak_raises=[r['id'] for r in broad if r['candidate_full']['peak']>r['main43_full']['peak']]
rms_raises=[r['candidate_full']['rms']-r['main43_full']['rms'] for r in broad if r['candidate_full']['rms']>r['main43_full']['rms']]
assert peak_raises==['v7/v7ref84/0878'] and len(rms_raises)==28
worst=max(broad,key=lambda r:r['candidate_full']['peak']);assert worst['id']=='v7/v7ref84/0947'
fixed=next(r for r in broad if r['id']=='benchmark/96000/F100_C25_G0')
auto=next(r for r in broad if r['id']=='v7/v7ref84/0943')
examples={}
for key,r in [('fixed_96k_F100_C25_G0',fixed),('automation_96k_combined_events',auto)]:
 examples[key]={'id':r['id'],'main43':r['main43_full'],'corrected':r['candidate_full'],
  'RMS_reduction_factor':r['main43_full']['rms']/r['candidate_full']['rms']}
fullmax=max(r['full_stereo']['peak'] for r in weak)
summary={'qualification':'Final corrected production-port v3, source-native comparisons',
 'comparison_baseline':'Fresh frozen canonical-main43 source-native render with matching physical requests',
 'full_timelines_scored':243,'weak_timelines':102,'broader_timelines':141,
 'broader_raw_hashes_equal_preceding_qualified_candidate':141,
 'weak_active':{'begin_frame_inclusive':672017,'end_frame_exclusive':833553,
 'sample_rate_Hz':96000,'contiguous_frames_per_timeline':161536,'both_channels':True,
 'exact_Float_words':active_total,'unequal_words':0,'full_timelines_word_exact':0,
 'maximum_full_timeline_peak_FS':fullmax,'startup_and_tails_retained':True},
 'broader':{'sample_rates_Hz':[44100,48000,96000],'conditions_scored':141,
 'manifest_cases_missing_audio':18,'missing_cases_not_counted_as_passes':True,
 'full_peak_error_threshold_FS':1e-6,'main43_passes':49,'corrected_passes':70,
 'previously_passing_cases_lost':lost,'full_timelines_word_exact':0,
 'RMS_improved':94,'RMS_regressed':28,'maximum_absolute_RMS_increase_FS':max(rms_raises),
 'peak_improved':76,'peak_regressed':1,'peak_regression_ids':peak_raises,
 'maximum_peak_FS':worst['candidate_full']['peak'],'maximum_peak_case':worst['id'],
 'maximum_peak_case_RMS_FS':worst['candidate_full']['rms']},
 'examples':examples,'comparisons_use_original_sample_indices':True,
 'no_fitted_latency_alignment_primary_normalization_or_DC_removal':True,
 'records_are_existing_training_and_regression_cases_not_prospective_holdouts':True,
 'sonic_identity_in_every_setting_established':False,'formal_identity_release_ready':False}
save('METRICS.json',{'summary':summary,'weak102_compact':weak,'broader141_compact':broad})
save('VALIDATION.json',{'source_audio_qualification':{'status':'PASS_WITH_DOCUMENTED_REMAINING_DIFFERENCES',
 'basis':'Whitelisted final-port-v3 public REPORT and two result files; summary independently recomputed.',
 'full_source_native_timelines':243},
 'root_handoff_validation':{
 'Gain':{'status':'PRESERVED','normalized_span_dB':72,'range_dB':[-36,36]},
 'SDK_build':{'status':'PASS','targets':['native','ARM32','ARM64'],'errors':0,'validator_warnings':0},
 'core_checks':{'status':'PASS','groups':6,'canonical_parity_samples':2293095,'maximum_parity_error':0},
 'Color_regressions':{'status':'PASS','checks_per_build':1167,'builds':['native','ASan/UBSan'],
 'both_headers_compile_standalone':True,'deliberately_faulty_mutants_rejected':6},
 'remaining_case_origin':{'status':'UPSTREAM_COLOR_INPUT_ALREADY_DIFFERS',
 'case':'v7/v7ref84/0947','matching_Color_control_and_coefficient_snapshots':7090,
 'basis':'Count-level Root runtime handoff only; private runtime fields were not read or copied by this report.'}},
 'CMake_VST3_and_actual_hosts':{'status':'PENDING','note':'Root must supply final build/host outcome before this can be marked passed.'},
 'new_MPC_install_or_restart':{'status':'NOT_PERFORMED_BY_THIS_REPORT'},
 'public_only':True,'no_vendor_binary_listings_payload_or_measured_coefficient_tuples':True})
save('EVIDENCE-SHA256.json',{'hash_algorithm':'SHA-256','public_local_check_results_only':True,
 'files':{name:sha(S/name) for name in ['REPORT.md','weak102/RESULT.json','broad141/RESULT.json']},
 'scope':'Only the three whitelisted public qualification documents were read. Production-owned source hashes may be added by Root after its final source integration; no private folder or vendor artifact is referenced.'})
print(json.dumps({'technical_pass':True,'weak_exact_active_words':active_total,'broader_passes':[49,70],
 'full_timelines':243,'weak_full_max_peak':fullmax,'examples_RMS_reduction':{k:v['RMS_reduction_factor'] for k,v in examples.items()},
 'remaining_worst_peak':worst['candidate_full']['peak']}))
