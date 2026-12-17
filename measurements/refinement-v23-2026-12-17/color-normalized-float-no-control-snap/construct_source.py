"""One-time source/metadata construction only; no model, audio or library execution."""
from pathlib import Path
import ast,difflib,hashlib,json,subprocess
OUT=Path(__file__).resolve().parent
BASE=OUT.parent.parent
TEMPLATE=OUT.parent/'color-raw-float-output-division-continuation'
CANONICAL=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
V18=BASE/'refinement-v18-2026-12-16/coefficient-audio-composition/composition/model.cpp'
NAME='normalized-float-no-control-snap'
HEAD='e5ca2137289f1c07e018ded9d94fc9cdd44d66e1'
RAW='677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,s):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x')as f:f.write(s)
def dump(p,v):write(p,json.dumps(v,indent=2,allow_nan=False)+'\n')
def read(p):return json.loads(Path(p).read_text())
def patch(a,b,old,new):return ''.join(difflib.unified_diff(a.splitlines(True),b.splitlines(True),fromfile=old,tofile=new))
def replace_once(s,a,b):
    assert s.count(a)==1,(a[:90],s.count(a));return s.replace(a,b,1)

assert subprocess.check_output(['/usr/bin/git','-C',str(CANONICAL),'rev-parse','HEAD'],text=True).strip()==HEAD
baseline=(CANONICAL/'plugins/Fatstack/src/Fatstack.cpp').read_text()
assert sha(CANONICAL/'plugins/Fatstack/src/Fatstack.cpp')==RAW
v18=V18.read_text()
assert sha(V18)=='5f6e5d7dd17a4aa4312ee3b07ff08f7c95b5089f74f08da2455014672ef1826f'
start='                // Absolute coefficient targets follow current controls.\n'
end='                for(int k=0;k<2;++k) {\n'
old_program=baseline[baseline.index(start):baseline.index(end,baseline.index(start))]
new_start='                if(identifiedHpPair!=0) {\n'
new_program=v18[v18.index(new_start):v18.index(end,v18.index(new_start))]
reset='        colorStart = colorEnd = {};\n'
reset_new=reset+'        colorCorrectorCurrent = {1.f,0.f,0.f,0.f,0.f};\n        colorCorrectorTarget = {};\n        colorCorrectorDelta.fill(0.);\n'
member='    Coefficients highpassInitial, colorStart, colorEnd;\n'
member_end='    double sampleRate = '
member_new=v18[v18.index(member):v18.index(member_end,v18.index(member))]
audio='        return process(x);\n'
audio_new='        return processMeasured(static_cast<float>(x));\n'
edits=[(audio,audio_new),(reset,reset_new),(old_program,new_program),(member,member_new)]
composition=baseline
for a,b in edits:composition=replace_once(composition,a,b)
snaps=[]
for state,target in [('colorFrequencyState','targetFrequency'),('colorGainState','targetColorGain')]:
    a=f'                {state}=smoothFloat({state},static_cast<float>({target}),controlDecay);\n'
    b=f'                {state}=std::fma(controlDecay,{state}-static_cast<float>({target}),static_cast<float>({target}));\n'
    snaps.append((a,b))
candidate=composition
for a,b in snaps:candidate=replace_once(candidate,a,b)
restored=candidate
for a,b in reversed(snaps+[]):restored=replace_once(restored,b,a)
assert restored==composition
for a,b in reversed(edits):restored=replace_once(restored,b,a)
assert restored==baseline
for model,text in [('baseline',baseline),(NAME,candidate)]:
    write(OUT/'models'/model/'model.cpp',text)
    write(OUT/'models'/model/'bridge.cpp',(TEMPLATE/'models/baseline/bridge.cpp').read_text())
write(OUT/'provenance/v18-snap-color-on-H2.cpp',composition)
write(OUT/'H2-TO-V18-COLOR.patch',patch(baseline,composition,'H2.cpp','v18-snap-color-on-H2.cpp'))
write(OUT/'V18-COLOR-TO-NO-SNAP.patch',patch(composition,candidate,'v18-snap-color-on-H2.cpp',NAME+'.cpp'))
write(OUT/'CANDIDATE-TO-H2.patch',patch(candidate,baseline,NAME+'.cpp','H2.cpp'))

for name in ['prepare.py','shared_metrics.py','RECORDS.json','DATA-PINS.json','HEAD-BINDING.json']:
    write(OUT/name,(TEMPLATE/name).read_text())
runner=(TEMPLATE/'run.py').read_text()
assert runner.count('raw-six-float-output-division')==2
write(OUT/'run.py',runner.replace('raw-six-float-output-division',NAME))
build=read(TEMPLATE/'BUILD-COMMANDS.json')
commands={}
for model in ['baseline',NAME]:
    source_model='baseline'if model=='baseline'else'raw-six-float-output-division'
    commands[model]=[x.replace(str(TEMPLATE),str(OUT)).replace('raw-six-float-output-division',NAME)for x in build['commands'][source_model]]
build['commands']=commands
dump(OUT/'BUILD-COMMANDS.json',build)
dump(OUT/'EXECUTION-BUDGET.json',dict(scope='Each of the four fresh Root-gated stages in this packet',outer_tool_timeout_ms=600000,
    stages=['build-baseline','baseline','build-candidate','candidate'],internal_compile_subprocess_timeout_seconds=180,
    executor_unchanged_except_two_candidate_model_names=True,root_must_use_declared_outer_budget=True))

protocol=read(TEMPLATE/'PROTOCOL.json')
for k in ['origin_raw_sha256','prior_rejection','motivation','excluded_graphs','initialization_interpretation','graph','after_screen_only_if_passes']:
    protocol.pop(k,None)
protocol.update(status='SOURCE_ONLY_ONE_NORMALIZED5_FLOAT_COLOR_CURRENT_AUDIO_NO_COLOR_CONTROL_STAGNATION_SNAP',
    one_graph='V18 Color-only normalized-five Float current with retained canonical Double RBJ targets and current-origin Double deltas; existing Float MUL plus four explicit Float FMA audio; remove target-on-stagnation only from Color frequency/gain smoothers.',
    candidate_raw_sha256=hashlib.sha256(candidate.encode()).hexdigest(),
    unchanged='Complete accepted H2 except four V18 Color-only source blocks and the two Color control calls. Retain canonical target calculator, global32 clock, first raw activation snapshot/delta clear, exact-unity shortcut before cast, measured-rate scope and unknown-rate Double fallback; retain H2 Gain/compressor own-wake behavior, all other controls, stages, gates, reset/setters and parameters.',
    prior_rejection='All executed V3/V4/V6/V8/V15/V18/V22/V23 failures remain rejected. Bounded source audit found no executed Color-control-no-snap AND Float-current/audio composition. This independently declared composition is not a retry or waiver of a frozen rejected graph.',
    rationale='The conditional isolated V6 C1 fixed-coefficient kernel supports investigating Float DFI audio, but does not select a target calculator. Retain the canonical target calculator/model as in V18, without claiming it is a known reference target law. V18 Float current/audio retained control snaps; V22 no-control-snap retained Double coefficient/audio. Their combination is an untested compositional hypothesis.',
    graph=['At identifiedHpPair!=0, canonical Double colorFilter targets every global32 boundary; each delta=(Double target-Double(Float current))/32.',
           'At first raw activation snapshot all five target components to Float current and clear all Double deltas.',
           'Emit all five Float currents before update; update each by Float(Double(current)+Double delta).',
           'Exact unity/equal-history shortcut before any Float cast; otherwise existing processMeasured Float MUL and four explicit Float FMAs with unchanged histories and finite reset.',
           'Only Color frequency/gain controls use existing Float FMA expression without target-on-stagnation replacement. smoothFloat helper and every other caller remain unchanged.',
           'Unknown rates retain H2 absolute Double coefficient interpolation and Double audio kernel; the Color-only no-snap controls apply consistently at all rates.'],
    initialization_interpretation='Normalized identity seed; global32 target/delta updates and emission continue before activation. First raw activation retains the V18 full current snapshot and delta clear. No new wake or expiry rule.',
    excluded_graphs=['Any second candidate or precision/order/target grid','Any target calculator alternative or fitted coefficient/table','Any Gain/knee/makeup/threshold snap change','Any stage expiry/wake change','Any new reference capture, data fit or reserved-data evaluation'],
    after_screen_only_if_passes='Separate protocol/review/Root GO required for public C1 immediate/delayed/no-loop/one-loop/four-loop anchors and broader history regression. This screen alone cannot authorize promotion or establish identity.')
dump(OUT/'PROTOCOL.json',protocol)

prior_rel=[
'sample-accuracy-2026-12-15/linear-v3/helper-coefficient-search.cpp',
'sample-accuracy-2026-12-15/linear-v3/helper-activation.cpp',
'sample-accuracy-2026-12-15/linear-v3/provenance.json',
'refinement-v4-2026-12-15/color/target-variants.cpp',
'refinement-v4-2026-12-15/color/target-variant-results.json',
'refinement-v4-2026-12-15/color/provenance.json',
'refinement-v6-2026-12-15/color-state-whole-path/paired_hp_float_color_state.cpp',
'refinement-v6-2026-12-15/color-ramp-whole-path/paired_hp_colour_ramp.cpp',
'refinement-v6-2026-12-15/color-target-delta-whole-path/paired_hp_colour_target_delta.cpp',
'refinement-v6-2026-12-15/color-isolation/float-kernel/REPORT.md',
'refinement-v6-2026-12-15/color-isolation/float-kernel/SUPPORTED-C1.json',
'refinement-v6-2026-12-15/color-isolation/float-kernel/kernel.cpp',
'refinement-v8-2026-12-15/color-target-float-state/H2.cpp',
'refinement-v8-2026-12-15/color-target-float-state/REPORT.md',
'refinement-v15-2026-12-16/exact-color-tdf2/REPORT.md',
'refinement-v18-2026-12-16/coefficient-audio-composition/composition/model.cpp',
'refinement-v18-2026-12-16/coefficient-audio-broad-checks/REPORT.md',
'refinement-v22-2026-12-16/color-control-stagnation-audio-screen/SCREEN-RESULTS.json',
'refinement-v22-2026-12-16/color-control-stagnation-audio-screen/PROTOCOL.json',
'refinement-v23-2026-12-17/color-raw-float-output-division-continuation/SCREEN-RESULTS.json']
prior={str(BASE/x):sha(BASE/x)for x in prior_rel}
dump(OUT/'PRIOR-TEXT-PINS.json',dict(scope='Source/report bytes only; no per-bin/coefficient inference or numerical data reduction',files=prior))
write(OUT/'PRIOR-REVIEW.md','''# Bounded composition audit

No inspected executed composition both removes the target-on-stagnation snap from Color frequency/gain and uses Float coefficient-current/audio processing. This is bounded noncoverage, not proof of novelty everywhere or evidence of improvement.

V3/V4 coefficient accumulation experiments retain the Color control snap, including comments about "without endpoint snapping" that concern coefficient accumulation. V6 Float-current/audio wholegraphs likewise call snapping smoothFloat for frequency/gain. V8 H2 retains that snap and absolute Double interpolation. V15's Float nonunity fallback changes audio only. V18 is the closest coherent source: Float normalized-five current, Double targets/current-origin deltas, Float audio, but both Color snaps retained. V22's no-control-snap graph retains Double coefficient/audio processing and failed all six peak/RMS comparisons. The V23 raw-six Float-dot/output-division graph retains Color snaps and is rejected. All old rejections remain rejected.

The isolated V6 C1 fixed-coefficient kernel's six exact excited windows are conditional audio-kernel evidence, explicitly not a target-generation law or zero-history match. It cannot select between canonical Double targets and V6's separate Float-trig/fastapprox target calculator. This packet retains the canonical target calculator/model through the V18 subgraph; it does not claim that calculator is the reference's law.

The only new executable candidate is the V18 Color subgraph on complete accepted H2, followed by removal of the two Color control snaps. The snap-on-H2 intermediate is uncompiled provenance only and has no bridge or build command. No precision/order/target grid, model fit, new reference, broad or reserved data access occurred during preparation. Named source/report pins are in PRIOR-TEXT-PINS.json.
''')
write(OUT/'README.md',f'''# One normalized-five Float Color composition without Color control snaps

Source-only packet, pending independent Root review, source freeze and four fresh stage GOs. One executable candidate: `{NAME}`. Accepted H2 source is copied byte-for-byte; the provenance intermediate is never built.

The candidate transplants only V18 Color current/audio/reset/member code onto H2, then removes the target-on-stagnation fallback only for Color frequency/gain. The canonical Double target calculator/model is retained. H2 Gain/compressor own-wake code and every other stage/control remain unchanged. Exact-unity handling, first activation snapshot and unknown-rate fallback are retained. This compositional hypothesis has no result yet.

The unchanged six known-record gates require each C25 full peak/RMS to improve at least 1%, all six full peak/RMS to avoid strict regression, and no old exact/numeric/peak pass loss. A fresh H2 build and complete six-record word/cache plus original-metric parity must succeed before any candidate build/load/render. Full stereo, original levels, all windows and tails are retained. No alignment, fitted gain, trimming or normalization.

Root creates SOURCE-FROZEN.json with source_lock_sha256 and independent_review path/SHA. Each GO binds source_freeze_sha256, source_lock_sha256 and protocol_sha256. Render GOs additionally bind their COMPILE receipt; candidate stages bind fresh BASELINE-PARITY. `prepare.py`, `shared_metrics.py`, fixed records/data and the runner (except model naming) are inherited unchanged from the current e5ca-bound executor. Compiler timeout 180 s; each outer invocation uses 600000 ms. Use the declared virtualenv Python with `-B`; never resolved Homebrew Python.

No numerical model or data code was executed by preparation. No old freeze, GO, result, build receipt, library or rendered output is adopted as this graph's evidence. All previous failures remain rejected. Root owns execution, promotion, commits, push, product and device changes.
''')

dump(OUT/'SOURCE-DIFF-AUDIT.json',dict(baseline_sha256=RAW,candidate_sha256=hashlib.sha256(candidate.encode()).hexdigest(),
    intermediate_sha256=hashlib.sha256(composition.encode()).hexdigest(),v18_source_sha256=sha(V18),
    source_transplant_exact_v18_blocks=['processUnityAware nonunity fallback','reset normalized-five current/target/delta','identified-rate global32 current-origin coefficient program with existing unknown-rate fallback','three Color current/target/delta members'],
    snap_removal_exactly_two_Color_calls=True,smoothFloat_helper_unchanged=True,
    inverse_two_calls_reconstruct_intermediate_exactly=True,inverse_all_four_Color_blocks_reconstruct_H2_exactly=True,
    complete_H2_nonColor_source_preserved=True,provenance_intermediate_uncompiled_no_bridge_no_build_command=True,
    no_numeric_model_audio_build_or_reference_execution=True))
for path in OUT.rglob('*.py'):ast.parse(path.read_text(),filename=str(path))
binding=read(OUT/'HEAD-BINDING.json')
assert len(binding['canonical_files'])==len(binding['canonical_file_modes'])==58
for path,digest in binding['canonical_files'].items():
    assert sha(path)==digest,path
    assert Path(path).stat().st_mode&0o7777==binding['canonical_file_modes'][path],path
template_lock=read(TEMPLATE/'SOURCE-LOCK.json')
external={p:h for p,h in template_lock['external_source_files'].items()if '/source209/'in p}
external.update(prior)
for relative in ['RECORDS.json','EXPECTED-INPUTS.json','TOOLCHAIN-PINS.json']:
    path=BASE/'refinement-v19-2026-12-16/sleep-target-snap'/relative;external[str(path)]=sha(path)
for path in [Path(build['source_compile_receipt']['path']),CANONICAL/'plugins/Fatstack/src/Fatstack.cpp',CANONICAL/'LICENSE',TEMPLATE/'prepare.py',TEMPLATE/'run.py',TEMPLATE/'shared_metrics.py']:
    external[str(path)]=sha(path)
for key in ['toolchain_metadata','python_runtime_metadata']:
    meta=template_lock[key];external[meta['path']]=meta['sha256'];assert sha(meta['path'])==meta['sha256']
for path,digest in external.items():assert sha(path)==digest,path
lock=dict(status='SOURCE_ONLY_ONE_NEW_COMPOSITION_PENDING_ROOT_REVIEW_FREEZE_GO',files={str(p):sha(p)for p in sorted(OUT.rglob('*'))if p.is_file()},
    external_source_files=external,toolchain_metadata=template_lock['toolchain_metadata'],python_runtime_metadata=template_lock['python_runtime_metadata'],
    canonical_head_observed_read_only=HEAD,one_candidate_only=True,all_old_rejected_graphs_remain_rejected=True,
    no_arithmetic_build_PCM_library_or_reference_execution=True,root_independent_review_final_source_freeze_and_stage_GOs_required=True)
dump(OUT/'SOURCE-LOCK.json',lock)
dump(OUT/'SOURCE-PREPARATION.json',dict(status='READY_FOR_ROOT_SOURCE_REVIEW_NO_EXECUTION',source_lock_sha256=sha(OUT/'SOURCE-LOCK.json'),
    protocol_sha256=sha(OUT/'PROTOCOL.json'),candidate_sha256=sha(OUT/'models'/NAME/'model.cpp'),protected_source_hashes_and_modes_checked=58,
    baseline_bytes_exact_H2=True,runner_only_two_model_names_changed=True,prepare_and_shared_metrics_byte_identical=True,
    outer_tool_timeout_ms=600000,internal_compile_timeout_seconds=180,no_source_freeze_GO_receipt_library_or_audio_created=True))
print(json.dumps(read(OUT/'SOURCE-PREPARATION.json'),indent=2))
