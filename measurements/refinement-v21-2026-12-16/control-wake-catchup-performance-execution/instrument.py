"""SOURCE WRITER ONLY: exact independent witness copies, no compiler/runtime."""
from pathlib import Path
import difflib
import hashlib
import json

OUT=Path(__file__).resolve().parent
REPLAY="""float smoothFloatSteps(float seed, float target, float decay, uint64_t steps) {
    static_assert(sizeof(float)==4, "Exact control replay requires 32-bit float words.");
    float state=seed;
    for(uint64_t n=0;n<steps;++n) {
        state=smoothFloat(state,target,decay);
        // The exact target word is absorbing; do not skip the first step.
        if(std::memcmp(&state,&target,4)==0) break;
    }
    return state;
}
"""
INSTRUMENTED=REPLAY.replace(
    "uint64_t steps)","uint64_t steps,uint32_t perfStage,uint32_t perfKind,uint64_t perfExpiry)").replace(
    "    float state=seed;","    uint64_t perfExecuted=0;\n    float state=seed;").replace(
    "        state=smoothFloat(state,target,decay);","        state=smoothFloat(state,target,decay);\n        ++perfExecuted;").replace(
    "    return state;","    fatstackPerf::replay(perfStage,perfKind,steps,perfExpiry,perfExecuted,seed,target,state);\n    return state;")


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def save(p,obj):
    with Path(p).open("x") as f:f.write(json.dumps(obj,indent=2)+"\n")


def source(model,text):
    changes=[]
    def change(before,after):
        nonlocal text
        assert text.count(before)==1,(model,before)
        text=text.replace(before,after);changes.append((before,after))
    change('#include <limits>\n','#include <limits>\n#include "Witness.h"\n')
    if model=="H3":
        change(REPLAY,INSTRUMENTED)
        for old,stage,kind in [
            ('smoothFloatSteps(0.f,static_cast<float>(targetInputGain),controlDecay,gainQuiet)',3,1),
            ('smoothFloatSteps(1.f,targetMakeupDb,controlDecay,compQuiet)',4,2),
            ('smoothFloatSteps(1.f,targetThreshold,controlDecay,compQuiet)',4,3)]:
            change(old,old[:-1]+f',{stage},{kind},static_cast<uint64_t>(sampleRate))')
        for name,stage in [('gain',3),('comp',4)]:
            original=f'            const bool {name}Awake=idleGates[{stage}].begin(a[0],a[1],count);\n'
            change(original,original+f'            if({name}WasAsleep && {name}Awake) fatstackPerf::wake({stage},{name}Quiet,static_cast<uint64_t>(sampleRate));\n')
    else:
        for name,stage in [('gain',3),('comp',4)]:
            original=f'            const bool {name}Expired=!idleGates[{stage}].awake && idleGates[{stage}].quiet>=static_cast<uint64_t>(sampleRate);\n'
            change(original,f'            const bool perf_{name}_asleep=!idleGates[{stage}].awake;\n            const uint64_t perf_{name}_quiet=idleGates[{stage}].quiet;\n'+original)
            original=f'            const bool {name}Awake=idleGates[{stage}].begin(a[0],a[1],count);\n'
            change(original,original+f'            if(perf_{name}_asleep && {name}Awake) fatstackPerf::wake({stage},perf_{name}_quiet,static_cast<uint64_t>(sampleRate));\n')
    return text,changes


def main():
    binding=read(OUT/'BINDINGS.json')
    freeze=read(binding['post_sync']['path'])
    assert sha(binding['post_sync']['path'])==binding['post_sync']['sha256']
    for path,h in freeze['files'].items():assert sha(path)==h,path
    target=OUT/'witness';target.mkdir(exist_ok=False)
    checks=[]
    for model in ('H2','H3'):
        for profile in ('raw','wrapper'):
            folder=Path(binding['plugins'][model][profile]['source']).parent
            dest=target/model/profile/'src';dest.mkdir(parents=True,exist_ok=False)
            transformed_file='Fatstack.cpp' if profile=='raw' else 'FatstackCore.h'
            original=(folder/transformed_file).read_text()
            instrumented,changes=source(model,original)
            reverse=instrumented
            for before,after in reversed(changes):
                assert reverse.count(after)==1
                reverse=reverse.replace(after,before)
            assert reverse==original
            for p in sorted(folder.iterdir()):
                if p.is_file() and p.suffix in ('.h','.cpp'):
                    with (dest/p.name).open('xb') as f:f.write(instrumented.encode() if p.name==transformed_file else p.read_bytes())
            with (dest/'Witness.h').open('xb') as f:f.write((OUT/'Witness.h').read_bytes())
            patch=''.join(difflib.unified_diff(original.splitlines(True),instrumented.splitlines(True),fromfile=str(folder/transformed_file),tofile=str(dest/transformed_file)))
            with (target/(model+'-'+profile+'.patch')).open('x') as f:f.write(patch)
            checks.append({'model':model,'profile':profile,'source':str(folder/transformed_file),'source_sha256':sha(folder/transformed_file),'witness':str(dest/transformed_file),'witness_sha256':sha(dest/transformed_file),'replacement_count':len(changes),'complete_reverse_recovers_source':True,'no_arithmetic_or_branch_expression_replaced':True})
    for path,h in freeze['files'].items():assert sha(path)==h,path
    files={str(p):sha(p) for p in sorted(target.rglob('*')) if p.is_file()}
    save(OUT/'WITNESS-SOURCE.json',{'checks':checks,'files':files,'post_sync_sha256':binding['post_sync']['sha256'],'source_only_no_compile_or_runtime':True,'fixed_rows_no_allocation_inside_witness_callback':True})


if __name__=='__main__':main()
