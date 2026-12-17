"""One source/metadata preparation; no DSP math, PCM read, build or model import."""
from pathlib import Path
import ast,difflib,hashlib,json,subprocess
OUT=Path(__file__).resolve().parent
BASE=OUT.parent.parent
TEMPLATE=OUT.parent/'color-normalized-float-no-control-snap'
FRESH=OUT.parent/'color-left-polarity-zero-fresh-process'
V13=BASE/'refinement-v13-2026-12-16/input-floor/models/input-floor/model.cpp'
CANONICAL=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
NAME='callback-active-feedback-floor'
HEAD='e5ca2137289f1c07e018ded9d94fc9cdd44d66e1'
RAW='677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6'
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path):return json.loads(Path(path).read_text())
def write(path,text):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x')as stream:stream.write(text)
def dump(path,value):write(path,json.dumps(value,indent=2,allow_nan=False)+'\n')
def once(text,old,new):
    assert text.count(old)==1,(old[:80],text.count(old));return text.replace(old,new,1)
def diff(a,b,left,right):return ''.join(difflib.unified_diff(a.splitlines(True),b.splitlines(True),fromfile=left,tofile=right))
assert subprocess.check_output(['/usr/bin/git','-C',str(CANONICAL),'rev-parse','HEAD'],text=True).strip()==HEAD
assert sha(CANONICAL/'plugins/Fatstack/src/Fatstack.cpp')==RAW
baseline=(CANONICAL/'plugins/Fatstack/src/Fatstack.cpp').read_text();v13=V13.read_text()

# Preserve all original methods byte-for-byte and add three explicitly forced entries.
start=baseline.index('    double processMeasured(float x) {')
stop=baseline.index('\n    double process(double x)',start)
measured=baseline[start:stop]
biased_measured=measured.replace('processMeasured(float x)','processMeasuredWithFeedbackBias(float x, float feedbackBias)',1)
biased_measured=once(biased_measured,'        if(!std::isfinite(y))','        y=y+feedbackBias; // One Float add after the final FMA, before state write.\n        if(!std::isfinite(y))')
start=baseline.index('    double process(double x) {');stop=baseline.index('    // Preserve the exact identity subspace',start)
double_method=baseline[start:stop]
biased_double=double_method.replace('process(double x)','processWithFeedbackBias(double x, double feedbackBias)',1)
biased_double=once(biased_double,'        x2 = x1; x1 = x; y2 = y1; y1 = y;','        y=y+feedbackBias; // One Double add after the final FMA, before state write.\n        x2 = x1; x1 = x; y2 = y1; y1 = y;')
start=baseline.index('    double processUnityAware(double x) {');stop=baseline.index('\n};',start)
unity=baseline[start:stop]
biased_unity=unity.replace('processUnityAware(double x)','processUnityAwareWithFeedbackBias(double x, double feedbackBias)',1)
biased_unity=once(biased_unity,'        return process(x);','        // A genuine unity-coefficient tail keeps the original arithmetic, with no +0.\n        if(c.b0==1. && c.b1==c.a1 && c.b2==c.a2) return process(x);\n        return processWithFeedbackBias(x,feedbackBias);')
methods='\n    // Research hypothesis: forcing applies only at explicitly measured-rate dispatch.\n'+biased_measured+'\n'+biased_double+biased_unity+'\n'
edits=[(unity,unity+methods)]
reset='        activated = false; frameCount = 0; startupPhase = 0;\n'
edits.append((reset,reset+'        callbackFloorNegative = true;\n        activeFeedbackFrames = {};\n'))
guard='        if (context.numInputs < 1 || context.numOutputs < 1) return;\n'
v13_toggle='        const float callbackFloor = callbackFloorNegative ? -1.e-18f : 1.e-18f;\n        callbackFloorNegative = !callbackFloorNegative;\n'
assert v13_toggle in v13
edits.append((guard,guard+v13_toggle))
ingress='                a[ch][n]=std::isfinite(x)?x:0;\n'
v13_add='static_cast<float>(static_cast<float>(x)+callbackFloor)'
assert v13_add in v13
edits.append((ingress,'                a[ch][n]=std::isfinite(x)?(identifiedHpPair!=0?'+v13_add+':x):0;\n'))
stage_line='                const bool awake=idleGates[stage].begin(a[0],a[1],count);\n'
stage_program='''                // One phase per stage/stereo frame; hold through sleep, reset only with DSP.
                float feedbackBias[64]={};
                if(awake && identifiedHpPair!=0)for(int n=0;n<count;++n) {
                    feedbackBias[n]=(activeFeedbackFrames[stage]&32u)?1.e-18f:-1.e-18f;
                    ++activeFeedbackFrames[stage];
                }
'''
edits.append((stage_line,stage_line+stage_program))
dispatch='''                        ?filters[ch][stage].processMeasured(static_cast<float>(a[ch][n]))
                        :(stage==2 && identifiedHpPair)
                            ?filters[ch][stage].processUnityAware(a[ch][n])
'''
dispatch_new='''                        ?filters[ch][stage].processMeasuredWithFeedbackBias(static_cast<float>(a[ch][n]),feedbackBias[n])
                        :(stage==2 && identifiedHpPair)
                            ?filters[ch][stage].processUnityAwareWithFeedbackBias(a[ch][n],static_cast<double>(feedbackBias[n]))
'''
edits.append((dispatch,dispatch_new))
members='    bool activated = false;\n'
edits.append((members,members+'    bool callbackFloorNegative = true;\n    std::array<uint64_t,3> activeFeedbackFrames{};\n'))
candidate=baseline
for a,b in edits:candidate=once(candidate,a,b)
restored=candidate
for a,b in reversed(edits):restored=once(restored,b,a)
assert restored==baseline
for model,text in [('baseline',baseline),(NAME,candidate)]:
    write(OUT/'models'/model/'model.cpp',text)
    write(OUT/'models'/model/'bridge.cpp',(TEMPLATE/'models/baseline/bridge.cpp').read_text())
write(OUT/'SOURCE-DIFF.patch',diff(baseline,candidate,'H2.cpp',NAME+'.cpp'))
write(OUT/'REVERSE-TO-H2.patch',diff(candidate,baseline,NAME+'.cpp','H2.cpp'))

# Metadata-only selection: six C0 fresh-process records plus the unchanged six controls.
fresh_records=read(FRESH/'RECORDS.json')['records']
primary=read(FRESH/'PRIMARY-SCORES.json');scores={row['key']:row for row in primary['rows']}
inputs={row['path']:row['sha256']for row in read(FRESH/'INPUT-MANIFEST.json')['inputs']}
native_receipt=read(FRESH/'RECEIPT-native.json');reference_receipt=read(FRESH/'RECEIPT-reference.json')
assert native_receipt['all_pass']is True and reference_receipt['all_pass']is True
assert read(FRESH/'RECEIPT-actual.json')['all18_native_words_exact']is True
records=[];data_pins={}
for original in fresh_records:
    if original['color_case']!='c000':continue
    cache=original['outputs']['native'];reference=original['outputs']['reference']
    row=dict(key='fresh-polarity/'+original['key'],suite='polarity_fresh_C0',source_record_key=original['key'],rate=original['rate'],block=original['block'],
        frames=original['frames'],input=original['input'],reference=reference,reference_sha256=reference_receipt['files'][reference],
        initial=[0.800000011920929,0.,0.,.5],events=[],prefix=0,
        declared_windows=dict(conditioning=[0,192000],broadband=[192000,384000],tail=[384000,480037]),
        latency=dict(reported_latency_samples=0,latency_compensation=False,source_records=str(FRESH/'RECORDS.json'),source_receipt=str(FRESH/'RECEIPT-reference.json')))
    records.append(dict(record=row,accepted_H2_score=scores[original['key']]['native_reference'],
        accepted_H2_cache=dict(path=cache,sha256=native_receipt['files'][cache],raw_audio_hash_to_be_derived_only_during_fresh_baseline=True),
        C0_target=True,score_schema='fresh_polarity_complete'))
    data_pins.update({row['input']:inputs[row['input']],reference:row['reference_sha256'],cache:native_receipt['files'][cache]})
assert len(records)==6
old_records=read(TEMPLATE/'RECORDS.json')['records']
assert len(old_records)==6
for item in old_records:
    # Original scores/classification retained; this new screen uses no C25 improvement gate.
    item=dict(item,C0_target=False,score_schema='historical_H2');records.append(item)
data_pins.update(read(TEMPLATE/'DATA-PINS.json')['files'])
dump(OUT/'RECORDS.json',dict(status='TWELVE_FIXED_KNOWN_RECORDS_SOURCE_METADATA_ONLY',fresh_source_records=dict(path=str(FRESH/'RECORDS.json'),sha256=sha(FRESH/'RECORDS.json')),
    fresh_source_scores=dict(path=str(FRESH/'PRIMARY-SCORES.json'),sha256=sha(FRESH/'PRIMARY-SCORES.json')),historical_source_records=dict(path=str(TEMPLATE/'RECORDS.json'),sha256=sha(TEMPLATE/'RECORDS.json')),
    fresh_C0_accuracy_targets=6,historical_C25_C100_nonregression_controls=6,records=records))
dump(OUT/'DATA-PINS.json',dict(files=data_pins,no_PCM_read_during_preparation=True))

# Keep the original metric implementations and each record's original score schema.
write(OUT/'shared_metrics.py',(TEMPLATE/'shared_metrics.py').read_text())
experiment=(FRESH/'experiment.py').read_text();tree=ast.parse(experiment)
fresh_functions=[]
for name in ['windows','metric','comparisons']:
    node=next(node for node in tree.body if isinstance(node,ast.FunctionDef)and node.name==name)
    fresh_functions.append(ast.get_source_segment(experiment,node))
fresh_source='"""Original fresh-polarity metric functions; no producer imports."""\n'
fresh_source+='class FixedTiming:\n    ONSET=192000\n    END=384000\n    FRAMES=480037\np=FixedTiming()\n\n'+'\n\n'.join(fresh_functions)+'\n'
write(OUT/'fresh_metrics.py',fresh_source)
write(OUT/'HEAD-BINDING.json',(TEMPLATE/'HEAD-BINDING.json').read_text())
prepare=(TEMPLATE/'prepare.py').read_text()
prepare=prepare.replace("parity['records']==6 and len(parity['rows'])==6","parity['records']==12 and len(parity['rows'])==12")
prepare=prepare.replace('all_six_','all_twelve_')
prepare=once(prepare,"            assert row['raw_audio_sha256']==old['accepted_H2_cache']['raw_audio_sha256']\n",
'''            assert row['raw_audio_sha256']==row['cache_raw_audio_sha256']
            if 'raw_audio_sha256'in old['accepted_H2_cache']:
                assert row['raw_audio_sha256']==old['accepted_H2_cache']['raw_audio_sha256']
''')
write(OUT/'prepare.py',prepare)
runner=(TEMPLATE/'run.py').read_text().replace('normalized-float-no-control-snap',NAME)
runner=runner.replace('C25_target','C0_target').replace('C25_full_','C0_full_').replace('all_six_','all_twelve_').replace('records=6','records=12')
runner=once(runner,"def numeric_pass(metric):\n",'''def full_metric(score):
    if 'all'in score:return score['all']
    value=score['complete']
    return dict(peak_FS=value['max_FS'],rms_FS=value['RMS_FS'],reference_rms_FS=value['reference_RMS_FS'],
        bitwise_exact=value['byte_exact'],peak_pass=value['max_FS']<=1e-6)
def numeric_pass(metric):
''')
runner=once(runner,'        import shared_metrics as m\n','        import shared_metrics as m\n        import fresh_metrics as fresh\n')
runner=once(runner,"            actual=m.score(result,reference,row);old=item['accepted_H2_score']\n",
"            actual=fresh.comparisons(result,reference)if item['score_schema']=='fresh_polarity_complete'else m.score(result,reference,row);old=item['accepted_H2_score']\n")
runner=once(runner,"sha256=p.sha(output),raw_audio_sha256=m.rawsha(result),before=old,after=actual,","sha256=p.sha(output),raw_audio_sha256=m.rawsha(result),cache_raw_audio_sha256=m.rawsha(cache),before=old,after=actual,")
runner=once(runner,"                previous=old['all'];new=actual['all']\n","                previous=full_metric(old);new=full_metric(actual)\n")
write(OUT/'run.py',runner)
write(OUT/'EXECUTOR-ADAPTATION.patch',diff((TEMPLATE/'prepare.py').read_text(),prepare,'old/prepare.py','new/prepare.py')+diff((TEMPLATE/'run.py').read_text(),runner,'old/run.py','new/run.py'))
build=read(TEMPLATE/'BUILD-COMMANDS.json');build['commands']={model:[part.replace(str(TEMPLATE),str(OUT)).replace('normalized-float-no-control-snap',NAME)for part in command]for model,command in [('baseline',build['commands']['baseline']),(NAME,build['commands']['normalized-float-no-control-snap'])]}
dump(OUT/'BUILD-COMMANDS.json',build)
dump(OUT/'EXECUTION-BUDGET.json',dict(outer_tool_timeout_ms=600000,internal_compile_subprocess_timeout_seconds=180,stages=['build-baseline','baseline','build-candidate','candidate'],one_attempt_per_stage=True))

protocol=dict(status='SOURCE_ONLY_ONE_CALLBACK_PLUS_ACTIVE_FEEDBACK_FORCING_HYPOTHESIS',baseline_raw_sha256=RAW,candidate_raw_sha256=hashlib.sha256(candidate.encode()).hexdigest(),canonical_checkpoint=HEAD,
    one_candidate=NAME,literal='Exactly1.e-18f(word0x219392ef), not selected/fitted from V23 amplitudes',measured_rate_scope='identifiedHpPair!=0 (existing44.1/48/96k neighborhoods); unknown rates execute original ingress/kernels with no forcing/no+0',
    callback_ingress='ExactV13validcalltoggle/reset/finiteFloataddition, now measured-rate-gated: firstvalidcallnegative/sharedstereo; actualoutercalls/event-noopsplits count;64chunks share sign;prepare/reset restoresphase;validzero-framecallcounting remains unvalidated.',
    internal_feedback='Each of HP1/HP2/Color has its own uint64 active-framecounter, reset0 by DSPreset; advances once per awake measured-rate stereoframe, holdsasleep; negativeB for phases0..31,positiveB for32..63. No stagewake rephase.',
    HP='Existing Float MUL+4explicitFloatFMAs, then one Float add of signedB before finiteguard/statewrite. Original helper retained; forced dispatch only at measured rates.',
    Color='Canonical DoubleDFI/FMA order then one Double add of promotedFloat signedB beforestatewrite ONLY if coefficients are not exactunity (b0==1,b1==a1,b2==a2). Original exactunity+equalhistory shortcut retained. Unitycoefficients with a real unequal-history tail call original Double process with no+0. Color counter stilladvances whenawakeunity.',
    unchanged='All target/coefficient math, control smoothing/snaps, global32clock/firstactivation, parameters/programs/stateIDs/UI/version, HPtarget ramps, Gain/knee/compressor/limiter/Output and gates remain H2; no clipping/safety correction or waveform injection.',
    records='Six complete fresh-process C0 (all3probes×2repeats) accuracytargets plus originalsixC25/C100 nonregressioncontrols; fixed before candidate output.',
    baseline_gate='Freshlybuild acceptedH2 and render all12 complete stereo records; allcachewords and every original full/channel/window score dictionary must match exactly before candidate build/load/render. FreshC0 rawcachehash derived during this baseline only; declaredWAVhash pinnedbeforestage.',
    score_schemas='FreshC0 preserves original freshpolarity complete/perchannel/conditioning/broadband/tail dictionaries; oldsix preserve unchanged historical dictionaries. No metric replacement or output-dependent window.',
    screen_gates=dict(each_of_six_C0_complete_peak_at_least_one_percent_improved='candidate_peak<=.99*H2_peak',each_of_six_C0_complete_RMS_at_least_one_percent_improved='candidate_RMS<=.99*H2_RMS',all12_strict_full_peak_nonregression=True,all12_strict_full_RMS_nonregression=True,no_old_exact_numeric_or_peak_pass_loss=True),
    numeric_pass='peak<=1e-6FS AND(RMS==0 OR referenceRMS>0 AND RMS/referenceRMS<=1e-5)',
    primary='All original stereo samples/levels/host-order/windows/tails, no alignment/delay/gainfit/normalization/trimming/floortracecorrection.',
    old_failures='V13ingressalone remainsREJECTED. Every oldstrictsixC25improvement screen and allfailedoutcomes remainunchanged. This newmissingforcingcomponent screen does notclaim largeC25fix orrelax/relabel anoldscreengate.',
    execution_order=['Rootsource review+freeze after clock/guard evidence review','RootGO build-baseline','RootGO baseline','exact12baselinegate','RootGO build-candidate','RootGO candidate','all12fixedscreen;failureendsgraph'],
    freeze_contract=dict(source_frozen_required=['source_lock_sha256','independent_review.path','independent_review.sha256'],review_required=['all_required_source_controls_pass=true','source_lock_sha256','protocol_sha256'],each_stage_GO_binds=['authorized=true','stage','source_freeze_sha256','source_lock_sha256','protocol_sha256','stage-specific compile/parity pins']),
    pending_clock_guard='Rootmustreview currentcolor-zero-clock-guard results before anyrun. This32activeframe plus callbackforcing law is a public-inspired hypothesis; clock/guard results may falsify it. Sourceprep/noveltydoesnot authorizeexecution.',
    limits=['V23zero/even amplitudes do not identify private source/placement/precision; no fittedtrace oramplitude.','Stage-local32activeclockand samebiasplacement are unresolvedassumptions, notprivateproof.','V13validzero-framephasepolicy,reset/programstate/lifecycleandunknownactivephase remain unvalidatedagainstreference.','All12are nowknownselectiondata, notfreshvalidation oridentity proof.','Anyfailedgate stopsgraph; noamplitude/phase/placement/target/precision/order/guardretuning.','Passing requires fullbroad/rates/state/longtails/latency/actualartifactparity and separatelydeclared validation beforepromotion.','No production/Git/pluginbuild/install/deviceaction authorized.'])
dump(OUT/'PROTOCOL.json',protocol)
write(OUT/'README.md','''# One callback-ingress plus active-feedback forcing composition

SOURCE ONLY; no execution authority. Root must review this packet and the pending clock/guard experiment before any freeze/GO/build. One fixed literal1.e-18f, one ingress clock, one coherent per-stage active32 feedback law; no target or precision/order grid. See PROTOCOL.json for exact operations and limits.

All original H2 methods remain byte-for-byte present. Three added helper entries express biased HP, biased Double Color and unity-aware Color dispatch; the original unity-coefficient tail and unknown-rate arithmetic have no additional +0. The V13 ingress toggle/add/reset is transplanted verbatim inside the existing measured-rate scope. Stage counters advance per awake stereo frame, hold through sleep, reset with DSP, and do not retune by setting/history.

Twelve known records are selected before output. The six fresh C0 records use their original complete/channel/conditioning/broadband/tail metrics. The historical six use their original metrics. A freshlybuilt H2 must reproduce every cache word and original dictionary across all12 before candidate construction at runtime. Each C0 complete peak and RMS must improve at least1%; every12 complete peak/RMS must strictly avoid regression, with no old exact/numeric/peak-pass loss. This missing-forcing screen does not claim a large C25 correction or reinterpret prior six-record failures.

Root creates the source freeze/review and four stage GOs. Use declared virtualenv Python -B; internal compiler timeout180s, outertool600000ms. Baseline/candidate outputs, every failure and final audits are retained; one attempt/stage. No raw waveform was opened or computed in preparation, and no freeze/GO/receipt/library/audio was adopted as this candidate's execution. All old scientific failures remain rejected. Passing still requires full broader/rates/state/long-tail/latency/actual parity and independent validation before promotion.
''')
dump(OUT/'SOURCE-DIFF-AUDIT.json',dict(baseline_sha256=RAW,candidate_sha256=hashlib.sha256(candidate.encode()).hexdigest(),inverse_complete_H2_exact=True,
    all_original_Biquad_methods_present_byte_exact=all(method in candidate for method in [measured,double_method,unity]),
    V13toggle_and_finite_add_source_exact=True,measured_rate_scope_added_as_Root_confirmed=True,
    unity_coefficients_no_Color_bias_and_no_extra_zero_add=True,unknown_rates_original_arithmetic_no_forcing=True,
    counters_shared_stereo_once_per_awake_frame=True,counter_zero_reset_hold_asleep_and_unity_Color_advance=True,
    records_count=12,C0_accuracy_targets=6,old_six_scores_retained=True,original_fresh_metric_functions_source_exact=True,
    no_DSP_math_PCM_array_build_library_reference_or_production_execution=True))
for path in OUT.rglob('*.py'):ast.parse(path.read_text(),filename=str(path))
binding=read(OUT/'HEAD-BINDING.json');assert len(binding['canonical_files'])==len(binding['canonical_file_modes'])==58
for path,h in binding['canonical_files'].items():assert sha(path)==h and Path(path).stat().st_mode&0o7777==binding['canonical_file_modes'][path],path
template_lock=read(TEMPLATE/'SOURCE-LOCK.json')
external={path:h for path,h in template_lock['external_source_files'].items()if '/source209/'in path}
for path in [V13,CANONICAL/'plugins/Fatstack/src/Fatstack.cpp',CANONICAL/'LICENSE',TEMPLATE/'prepare.py',TEMPLATE/'run.py',TEMPLATE/'shared_metrics.py',FRESH/'experiment.py',FRESH/'RECORDS.json',FRESH/'PRIMARY-SCORES.json',FRESH/'INPUT-MANIFEST.json',FRESH/'SOURCE-FROZEN.json',FRESH/'RECEIPT-native.json',FRESH/'RECEIPT-actual.json',FRESH/'RECEIPT-reference.json',FRESH/'PROTOCOL.json',Path(build['source_compile_receipt']['path']),OUT.parent/'prior-forcing-review/REPORT.md',OUT.parent/'color-zero-clock-guard/PROTOCOL.json',OUT.parent/'color-zero-clock-guard/SOURCE-LOCK.json']:
    external[str(path)]=sha(path)
for key in ['toolchain_metadata','python_runtime_metadata']:
    meta=template_lock[key];assert sha(meta['path'])==meta['sha256'];external[meta['path']]=meta['sha256']
for path,h in external.items():assert sha(path)==h,path
dump(OUT/'SOURCE-LOCK.json',dict(status='SOURCE_ONLY_ONE_INTERNAL_FORCING_COMPOSITION_PENDING_ROOT_REVIEW_CLOCK_EVIDENCE_FREEZE_GO',files={str(path):sha(path)for path in sorted(OUT.rglob('*'))if path.is_file()},external_source_files=external,
    toolchain_metadata=template_lock['toolchain_metadata'],python_runtime_metadata=template_lock['python_runtime_metadata'],canonical_head_observed_read_only=HEAD,
    one_candidate_only=True,old_failures_and_gates_unchanged=True,no_model_math_PCM_build_library_reference_execution=True))
dump(OUT/'SOURCE-PREPARATION.json',dict(status='READY_FOR_ROOT_SOURCE_REVIEW_NO_EXECUTION',source_lock_sha256=sha(OUT/'SOURCE-LOCK.json'),protocol_sha256=sha(OUT/'PROTOCOL.json'),candidate_sha256=sha(OUT/'models'/NAME/'model.cpp'),
    protected_source_hashes_and_modes_checked=58,baseline_H2_bytes_exact=True,complete_inverse_source_exact=True,records=12,source_selection_no_PCM_read=True,clock_guard_results_pending_Root_review=True,
    no_source_freeze_GO_compile_receipt_library_or_audio_created=True))
print(json.dumps(read(OUT/'SOURCE-PREPARATION.json'),indent=2))
