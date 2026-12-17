"""One separately declared normalization-boundary successor; source work only."""
from pathlib import Path
import hashlib, json, difflib, ast

OUT=Path(__file__).resolve().parent
OLD=OUT.with_name('color-raw-six-current')
MODEL='raw-six-double-normalization'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def put(p,text):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x')as f:f.write(text)
def dump(p,value):put(p,json.dumps(value,indent=2,allow_nan=False)+'\n')
assert read(OLD/'SCREEN-RESULTS.json')['all_fixed_screen_gates_pass']is False
assert sha(OLD/'models/raw-six-current/model.cpp')=='a39313a58670363bc7308fe8f03b5d821c50f8fc3d0397fe64415bba72ac06e4'
before=(OLD/'models/raw-six-current/model.cpp').read_text()
candidate=before
edits=[]
for i in (0,1,2,4,5):
    original=f'static_cast<float>(static_cast<double>(colorRawCurrent[{i}])/rawA0)'
    replacement=f'(static_cast<double>(colorRawCurrent[{i}])/rawA0)'
    assert candidate.count(original)==1
    candidate=candidate.replace(original,replacement,1);edits.append((original,replacement))
comment_before='// Emit all five normalized Float coefficients before adding\n                    // delta; promotion into Coefficients is exact. Direct Double'
comment_after='// Emit all five normalized Double coefficients before adding\n                    // delta; retain the full quotient in Coefficients. Direct Double'
assert candidate.count(comment_before)==1
candidate=candidate.replace(comment_before,comment_after,1)
reverse=candidate
for original,replacement in edits:
    assert reverse.count(replacement)==1
    reverse=reverse.replace(replacement,original,1)
assert reverse.replace(comment_after,comment_before,1)==before
for model,source in [('baseline',(OLD/'models/baseline/model.cpp').read_text()),(MODEL,candidate)]:
    put(OUT/'models'/model/'model.cpp',source)
    put(OUT/'models'/model/'bridge.cpp',(OLD/'models/baseline/bridge.cpp').read_text())
for name in ('prepare.py','shared_metrics.py','RECORDS.json','DATA-PINS.json','HEAD-BINDING.json'):
    put(OUT/name,(OLD/name).read_text())
put(OUT/'run.py',(OLD/'run.py').read_text().replace('raw-six-current',MODEL))
for name,a,b in [('NORMALIZATION-BOUNDARY.patch',before,candidate),('H2-TO-DOUBLE-NORMALIZATION.patch',(OLD/'models/baseline/model.cpp').read_text(),candidate)]:
    put(OUT/name,''.join(difflib.unified_diff(a.splitlines(True),b.splitlines(True),fromfile='prior/model.cpp',tofile=MODEL+'/model.cpp')))
commands=read(OLD/'BUILD-COMMANDS.json')
commands['commands']={k.replace('raw-six-current',MODEL):[v.replace(str(OLD),str(OUT)).replace('/models/raw-six-current/','/models/'+MODEL+'/') for v in values]for k,values in commands['commands'].items()}
dump(OUT/'BUILD-COMMANDS.json',commands)
protocol=read(OLD/'PROTOCOL.json')
protocol.update(status='SOURCE_ONLY_SEPARATE_KNOWN_DATA_SUCCESSOR_BEFORE_OUTPUT',
    one_graph='Retain the rejected raw-six current-origin source exactly, removing only its five final Float casts after per-sample Double normalization. The Double quotients feed the unchanged Double Color audio kernel.',
    candidate_raw_sha256=sha(OUT/'models'/MODEL/'model.cpp'),
    unchanged='Raw-six Float current, canonical Double targets/current-origin deltas, global32 updates, first-raw full snapshot/clear, raw target/control math, Float control snaps, all H2 audio/stages/expiry/parameters and unknown-rate fallback.',
    prior_rejection='The previous Float-normalized raw-six current-origin graph failed its strict six-record screen: all3C25 improve substantially; all3C100 RMS regress. Its failure is final and unchanged. This is a separately authorized source successor, not a retry or relaxed threshold.',
    motivation='Known-data engineering test of one generic precision boundary: V16 post-normalization Float casts were inherited from a Float-coefficient interface, while H2 Color audio receives Double coefficients. Remove only that extra rounding boundary, with no endpoint/table/curve fit or setting branch.',
    excluded_graphs=['H3','Control-snap changes','Raw-six previous-origin delta','Initialization/clock/target changes','Any other arithmetic or setting-specific correction'])
protocol['limits'][-1]='This follow-up was selected after the prior known-data failure. It is not blinded validation. All original strict six gates remain; old failures remain rejected, and failure ends this source without automatic alternatives.'
dump(OUT/'PROTOCOL.json',protocol)
dump(OUT/'SOURCE-DIFF-AUDIT.json',{'status':'SOURCE_ONLY_EXACT_FIVE_CAST_REMOVAL','old_graph_stays_REJECTED':True,'old_source_sha256':sha(OLD/'models/raw-six-current/model.cpp'),'candidate_sha256':sha(OUT/'models'/MODEL/'model.cpp'),'edits':[{'before':a,'after':b}for a,b in edits],'comment_clarification':{'before':comment_before,'after':comment_after},'inverse_entire_old_source_exact':True,'only_five_executable_casts_and_one_comment_clarification_changed':True,'same_six_records_strict_gates_and_guards':True,'no_scalar_PCM_compile_or_render_execution':True})
put(OUT/'README.md','''# Double normalization boundary — source-only successor

The preceding Float-normalized raw-six graph is REJECTED: all three Color25
conditions improve, but all three Color100 RMS errors regress under the fixed
strict screen. That failure is never relabeled or retried.

This separately declared known-data follow-up removes only five Float casts
after raw-six per-sample Double division. Those Double quotients now reach the
unchanged Double audio coefficients. Raw Float current, Double targets/deltas,
first activation, controls, clocks, all other audio and fallback are exact.
No target/endpoint/rate/setting correction or coefficient ratio is fitted.

The same six known records and every strict gate remain. Rebuilt H2 must
reproduce all full cached words and metrics before this candidate is built.
Independent source review and Root GOs precede all new execution. A passing
screen still requires stability and full broader validation; no product change
or sonic identity follows from this source preparation.
''')
for n in ('prepare.py','run.py','shared_metrics.py','prepare_source.py'):ast.parse((OUT/n).read_text())
f=read(OLD/'SOURCE-FROZEN.json')
external=dict(f['external_source_files'])
for n in ('SOURCE-FROZEN.json','PROTOCOL.json','SCREEN-RESULTS.json','STAGE-AUDIT-candidate.json','models/raw-six-current/model.cpp'):
    external[str(OLD/n)]=sha(OLD/n)
f={k:v for k,v in f.items()if k in ('toolchain_metadata','python_runtime_metadata','canonical_head_observed_read_only')}
f.update(status='SOURCE_ONLY_FIVE_CAST_NORMALIZATION_BOUNDARY_SUCCESSOR',files={str(p):sha(p)for p in sorted(OUT.rglob('*'))if p.is_file()},external_source_files=external,root_source_review_and_stage_GO_required=True,one_candidate_only=True,no_compile_load_render_or_new_reference_execution=True,old_failed_graph_not_reclassified=True)
dump(OUT/'SOURCE-FROZEN.json',f)
dump(OUT/'SOURCE-PREPARATION.json',{'status':'SOURCE_ONLY_FOR_INDEPENDENT_REVIEW','source_freeze_sha256':sha(OUT/'SOURCE-FROZEN.json'),'candidate_sha256':sha(OUT/'models'/MODEL/'model.cpp'),'protocol_sha256':sha(OUT/'PROTOCOL.json'),'no_model_scalar_PCM_compile_or_render_execution':True})
print(json.dumps(read(OUT/'SOURCE-PREPARATION.json')))
