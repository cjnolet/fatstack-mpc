"""Source-only transplant; executing this file performs no DSP/PCM/build work."""
from pathlib import Path
import hashlib, json, difflib, ast

OUT = Path(__file__).resolve().parent
ROOT = OUT.parent
TEMPLATE = ROOT / 'color-identity-start-current'
V16 = ROOT.parent / 'refinement-v16-2026-12-16/raw-six-runtime-candidate/raw-six/model.cpp'

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path): return json.loads(Path(path).read_text())
def dump(path, value):
    with Path(path).open('x') as f:
        json.dump(value, f, indent=2, allow_nan=False); f.write('\n')
def put(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x') as f: f.write(value)
def patch(name, a, b, aname, bname):
    put(OUT/name, ''.join(difflib.unified_diff(a.splitlines(True), b.splitlines(True), fromfile=aname, tofile=bname)))

assert sha(TEMPLATE/'models/baseline/model.cpp') == '677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6'
h2 = (TEMPLATE/'models/baseline/model.cpp').read_text()
old = V16.read_text()
function = old[old.index('// Raw six-coordinate target'):old.index('double db(double value)')]
reset = old[old.index('        colorRawCurrent ='):old.index('        for (auto& channel : filters) {', old.index('        colorRawCurrent ='))]
program = old[old.index('                if(identifiedHpPair!=0) {\n                    // One raw-six'):old.index('                for(int k=0;k<2;++k)', old.index('                if(identifiedHpPair!=0) {\n                    // One raw-six'))]
fields = old[old.index('    // Raw tuple order:'):old.index('    double sampleRate =', old.index('    // Raw tuple order:'))]
start = h2.index('                // Absolute coefficient targets follow current controls.')
end = h2.index('                for(int k=0;k<2;++k)', start)
original_program = h2[start:end]
transplanted = h2.replace('double db(double value)', function+'double db(double value)', 1)
transplanted = transplanted.replace('        colorStart = colorEnd = {};\n', '        colorStart = colorEnd = {};\n'+reset, 1)
assert transplanted.count(original_program)==1
transplanted = transplanted.replace(original_program, program, 1)
transplanted = transplanted.replace('    double sampleRate =', fields+'    double sampleRate =', 1)
before = '(colorRawTarget[i]-colorRawPrevious[i])/32.'
after = '(colorRawTarget[i]-static_cast<double>(colorRawCurrent[i]))/32.'
assert transplanted.count(before)==1
candidate = transplanted.replace(before, after, 1)
assert candidate.replace(after, before, 1)==transplanted
reverse = transplanted.replace(function, '', 1).replace(reset, '', 1).replace(program, original_program, 1).replace(fields, '', 1)
assert reverse==h2
put(OUT/'provenance/V16-previous-origin-on-H2.cpp.txt', transplanted)
put(OUT/'provenance/LICENSE', (TEMPLATE/'provenance/LICENSE').read_text())
patch('H2-TO-RAW-SIX-CURRENT.patch', h2, candidate, 'H2/model.cpp', 'raw-six-current/model.cpp')
patch('PREVIOUS-TO-CURRENT-ORIGIN.patch', transplanted, candidate, 'V16-previous-origin-on-H2.cpp', 'raw-six-current/model.cpp')
for model, source in [('baseline',h2),('raw-six-current',candidate)]:
    put(OUT/'models'/model/'model.cpp', source)
    put(OUT/'models'/model/'bridge.cpp', (TEMPLATE/'models/baseline/bridge.cpp').read_text())
for name in ['prepare.py','shared_metrics.py','RECORDS.json','DATA-PINS.json','HEAD-BINDING.json']:
    put(OUT/name, (TEMPLATE/name).read_text())
run = (TEMPLATE/'run.py').read_text().replace('identity-start-current','raw-six-current')
put(OUT/'run.py', run)
commands = read(TEMPLATE/'BUILD-COMMANDS.json')
commands['commands'] = {k.replace('identity-start-current','raw-six-current'):
    [str(v).replace(str(TEMPLATE),str(OUT)).replace('/models/identity-start-current/','/models/raw-six-current/') for v in values]
    for k,values in commands['commands'].items()}
dump(OUT/'BUILD-COMMANDS.json', commands)
protocol = read(TEMPLATE/'PROTOCOL.json')
protocol.update(status='SOURCE_ONLY_BEFORE_ANY_NEW_BUILD_RENDER_OR_COEFFICIENT_CALCULATION',
    one_graph='V16 raw-six Float current/Double targets/deltas, transplanted exactly onto H2; replace previous-target delta origin with current-Float origin. Normalization occurs after retaining six raw coordinates.',
    candidate_raw_sha256=hashlib.sha256(candidate.encode()).hexdigest(),
    unchanged='Exact V16 raw-target formula, first-raw full snapshot and zero delta, global32 emit-before-add, direct Double division to Float normalized5, raw identity seed; all H2 controls/snaps, Double Color audio/unity handling, stages/expiry/Gain/Fatness/clocks and unknown-rate fallback.',
    prior_rejection='V16 previous-origin raw-six graph failed C1/loop/safety and was never built. Both V22 no-snap and normalized5 identity-start screens failed. Those rejections remain unchanged.',
    motivation='A generic change of retained coordinates: interpolation before versus after a0 normalization does not commute in finite precision. The current-origin law has bounded target correction unlike prior previous-origin graph. No DC-ratio prediction, fitted correction or success claim.',
    measured_rate_scope='Same identifiedHpPair!=0 policy:44.1/48/96k, inherited unknown-rate absolute-Double fallback.',
    excluded_graphs=['H3 catchup','No-Color-control-snap','Normalized5 identity-start','Other precisions/initializations/clocks/targets or coefficient corrections'],
    no_expiry_or_wake_rule_added=True,
    initialization_interpretation='Raw identity is the reset seed. Global32 target/delta updates, emission and addition continue before activation. First raw activation RETAINS the inherited full raw-coefficient snapshot from current smoothed controls and delta clear; no initialization choice is changed from V16 raw-six.')
protocol['limits'][-1]='No outcome is inferred for this raw-six current-origin hypothesis before Root-reviewed execution. All prior graph rejections remain closed.'
protocol.pop('guard_closure',None)
dump(OUT/'PROTOCOL.json', protocol)
dump(OUT/'SOURCE-DIFF-AUDIT.json', {
    'status':'SOURCE_ONLY_EXACT_TRANSPLANT_AUDIT',
    'H2_sha256':sha(OUT/'models/baseline/model.cpp'), 'V16_raw_six_source':str(V16), 'V16_sha256':sha(V16),
    'candidate_sha256':sha(OUT/'models/raw-six-current/model.cpp'),
    'function_reset_program_fields_byte_exact_from_V16':True,
    'reverse_transplant_entire_H2_exact':True,
    'only_difference_from_previous_origin_transplant':{'before':before,'after':after,'occurrences':1},
    'previous_field_retained_but_no_longer_delta_operand':True,
    'same_six_records_and_strict_gates':True,
    'no_model_arithmetic_compile_PCM_or_render_execution':True})
put(OUT/'README.md', '''# Raw-six current-origin Color screen — source only

No fix or prediction is established. The V16 raw-six previous-origin graph
remains rejected for C1/loop/safety failures; it was never compiled. The V22
control-no-snap and normalized-five identity-start graphs remain rejected too.

One graph transplants V16's raw-six source onto accepted H2, then changes only
the delta operand from previous Double target to the exactly promoted current
Float coordinate. Raw tuple is b0,b1,b2,a0,a1,a2. Double targets and deltas,
global32 updates, first-raw full snapshot, emission before addition and direct
Double-division-to-Float normalized five coefficients are inherited verbatim.
H2 controls, stagnation snaps, Double audio/unity handling and fallback remain.
The retained previous-target field is unused by the new delta operation.

This tests generic interpolation before normalization. No endpoint, ratio,
setting-specific correction, target fit or opposite-tilt selection was made.
The same six known records and all strict screen gates are fixed before output:
each C25 full peak/RMS must improve >=1%; every six-case full peak/RMS must
avoid strict regression or prior exact/numeric pass loss. A rebuilt H2 must
first reproduce all six full cached buffers and original metrics exactly.

Root source review and stage GOs are required before building/rendering. No
new reference, product/Git/device action or promotion is part of this screen.
Passing this screen would require coefficient stability validation and all
established broader comparisons before considering a product correction.
''')
for name in ['prepare.py','run.py','shared_metrics.py','prepare_source.py']:
    ast.parse((OUT/name).read_text())
template_freeze=read(TEMPLATE/'SOURCE-FROZEN.json')
external=dict(template_freeze['external_source_files'])
for path in [V16, V16.parents[2]/'color-raw-six/RESULTS-REPORT.md', TEMPLATE/'SOURCE-FROZEN.json', TEMPLATE/'SCREEN-RESULTS.json', TEMPLATE/'STAGE-AUDIT-candidate.json']:
    external[str(path)]=sha(path)
files={str(p):sha(p) for p in sorted(OUT.rglob('*')) if p.is_file()}
freeze={k:v for k,v in template_freeze.items() if k in ['toolchain_metadata','python_runtime_metadata','canonical_head_observed_read_only']}
freeze.update(status='SOURCE_ONLY_ONE_RAW_SIX_CURRENT_ORIGIN_GRAPH_BEFORE_OUTPUT',files=files,external_source_files=external,
    root_source_review_and_stage_GO_required=True,one_candidate_only=True,
    no_compile_load_render_or_new_reference_execution=True,
    old_failed_graphs_not_reclassified=True)
dump(OUT/'SOURCE-FROZEN.json',freeze)
dump(OUT/'SOURCE-PREPARATION.json',{'status':'SOURCE_ONLY_FOR_INDEPENDENT_REVIEW','source_freeze_sha256':sha(OUT/'SOURCE-FROZEN.json'),
    'candidate_sha256':sha(OUT/'models/raw-six-current/model.cpp'),'protocol_sha256':sha(OUT/'PROTOCOL.json'),
    'no_model_scalar_PCM_compile_or_render_execution':True})
print(json.dumps(read(OUT/'SOURCE-PREPARATION.json')))
