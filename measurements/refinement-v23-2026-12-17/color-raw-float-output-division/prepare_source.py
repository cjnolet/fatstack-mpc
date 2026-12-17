#!/usr/bin/env python3
"""Source-only exact transformation; no imports of DSP or numerical packages."""
from pathlib import Path
import ast,difflib,hashlib,json,shutil,stat,subprocess
O=Path(__file__).resolve().parent
R=O.parent.parent/'refinement-v22-2026-12-16'/'color-raw-six-double-normalization'
NAME='raw-six-float-output-division'
HEAD='e5ca2137289f1c07e018ded9d94fc9cdd44d66e1'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def put(n,v):
    with(O/n).open('x')as f:json.dump(v,f,indent=2);f.write('\n')
def write(n,v):
    p=O/n;p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x')as f:f.write(v)
source=R/'models'/'raw-six-double-normalization'/'model.cpp'
assert sha(source)=='94eb111a6960ca1afb90c47f7e271d45614cc55ead4426f21a67e9dfe5fce812'
original=source.read_text();candidate=original
method='''
    // Raw-six Color audio: one Float MUL, four Float FMAs, one Float divide.
    // Test exact unity before any Float cast; unequal histories keep their tail.
    double processRawFloatUnityAware(double x, const std::array<float,6>& raw) {
        if(raw[0]==raw[3] && raw[1]==raw[4] && raw[2]==raw[5] && x1==y1 && x2==y2) {
            x2=y2=x1;x1=y1=x;
            return x;
        }
        const float input=static_cast<float>(x);
        float t=raw[0]*input;
        t=std::fma(raw[1],static_cast<float>(x1),t);
        t=std::fma(raw[2],static_cast<float>(x2),t);
        t=std::fma(-raw[4],static_cast<float>(y1),t);
        t=std::fma(-raw[5],static_cast<float>(y2),t);
        const float y=t/raw[3];
        x2=x1;x1=input;y2=y1;y1=y;
        return y;
    }
'''
old_emission='''                    // Emit all five normalized Double coefficients before adding
                    // delta; retain the full quotient in Coefficients. Direct Double
                    // division is intentional, with no reciprocal or target normalization.
                    const double rawA0=static_cast<double>(colorRawCurrent[3]);
                    p[n].eq={(static_cast<double>(colorRawCurrent[0])/rawA0),
                             (static_cast<double>(colorRawCurrent[1])/rawA0),
                             (static_cast<double>(colorRawCurrent[2])/rawA0),
                             (static_cast<double>(colorRawCurrent[4])/rawA0),
                             (static_cast<double>(colorRawCurrent[5])/rawA0)};
'''
edits=[
    ('        return process(x);\n    }\n};\n','        return process(x);\n    }\n'+method+'};\n'),
    ('            Coefficients hp[2],eq;\n','            Coefficients hp[2],eq;\n            std::array<float,6> rawEq;\n'),
    (old_emission,'                    // Snapshot all six raw Float coefficients before adding delta.\n                    p[n].rawEq=colorRawCurrent;\n'),
    ('                    filters[ch][stage].c=stage<2?p[n].hp[stage]:p[n].eq;\n','                    if(stage<2 || !identifiedHpPair)\n                        filters[ch][stage].c=stage<2?p[n].hp[stage]:p[n].eq;\n'),
    ('?filters[ch][stage].processUnityAware(a[ch][n])\n','?filters[ch][stage].processRawFloatUnityAware(a[ch][n],p[n].rawEq)\n'),
    ('    // Raw tuple order: b0,b1,b2,a0,a1,a2. No audio-state change.\n','    // Raw tuple order: b0,b1,b2,a0,a1,a2; retained control law is unchanged.\n')]
for before,after in edits:
    assert candidate.count(before)==1,before;candidate=candidate.replace(before,after,1)
recovered=candidate
for before,after in reversed(edits):
    assert recovered.count(after)==1;recovered=recovered.replace(after,before,1)
assert recovered==original
write('models/'+NAME+'/model.cpp',candidate)
for model in ['baseline',NAME]:
    dst=O/'models'/model;dst.mkdir(parents=True,exist_ok=True)
    with(dst/'bridge.cpp').open('xb')as f:f.write((R/'models'/'baseline'/'bridge.cpp').read_bytes())
with(O/'models'/'baseline'/'model.cpp').open('xb')as f:f.write((R/'models'/'baseline'/'model.cpp').read_bytes())
for name in ['shared_metrics.py','RECORDS.json','DATA-PINS.json']:
    with(O/name).open('xb')as f:f.write((R/name).read_bytes())
write('RAW-DOT-OUTPUT-DIVISION.patch',''.join(difflib.unified_diff(original.splitlines(True),candidate.splitlines(True),fromfile='94eb111a/model.cpp',tofile=NAME+'/model.cpp')))
binding=read(R/'HEAD-BINDING.json');canonical=Path(binding['canonical'])
assert subprocess.check_output(['/usr/bin/git','-C',str(canonical),'rev-parse','HEAD'],text=True).strip()==HEAD
for path,h in binding['canonical_files'].items():assert sha(path)==h,path
binding['canonical_head_observed_read_only']=HEAD
binding['previous_path_inventory']=dict(path=str(R/'HEAD-BINDING.json'),sha256=sha(R/'HEAD-BINDING.json'))
binding['canonical_file_modes']={p:stat.S_IMODE(Path(p).stat().st_mode)for p in binding['canonical_files']}
binding['fresh_e5_head_and_all58_bytes_modes_bound']=True
put('HEAD-BINDING.json',binding)
commands=read(R/'BUILD-COMMANDS.json')
commands['commands']={('baseline'if k=='baseline'else NAME):[s.replace(str(R),str(O)).replace('raw-six-double-normalization',NAME)for s in v]for k,v in commands['commands'].items()}
put('BUILD-COMMANDS.json',commands)
put('SOURCE-DIFF-AUDIT.json',dict(status='SOURCE_ONLY_EXACTLY_ONE_NEW_RAW_DOT_FLOAT_DIVISION_ARCHITECTURE',origin=dict(path=str(source),sha256=sha(source)),candidate_sha256=sha(O/'models'/NAME/'model.cpp'),
    inverse_entire94eb_source_exact=True,edits=[dict(before=a,after=b)for a,b in edits],unchanged_old_failures=True,no_model_arithmetic_PCM_compile_or_library_execution=True))
print(json.dumps(dict(candidate_sha256=sha(O/'models'/NAME/'model.cpp'),head=HEAD,protected_files=len(binding['canonical_files']),no_execution=True)))
