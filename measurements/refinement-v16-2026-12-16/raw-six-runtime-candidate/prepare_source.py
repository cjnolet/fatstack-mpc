#!/usr/bin/env python3
"""Prepare one runtime SOURCE candidate only. Never compile/load/render/calculate DSP."""
from pathlib import Path
import difflib, hashlib, json, shutil, sys
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent
BASE=OUT.parents[2]
CANONICAL=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
OLD=BASE/'measurements/refinement-v9-2026-12-15/gain-parameter-candidate/native209-build'
SCALAR=OUT.parent/'color-raw-six'
COMPILER=Path('/Library/Developer/CommandLineTools/usr/bin/clang++')
SDK=Path('/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk')
RAW_SHA='094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b'
BRIDGE_SHA='cb6e63770045f65b4cbe4b551c151840b9006af7799c85cfddd9302585e734f9'

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1<<20),b''):h.update(block)
    return h.hexdigest()
def read(path):return json.loads(Path(path).read_text())
def dump(path,value):
    with Path(path).open('x') as stream:stream.write(json.dumps(value,indent=2,allow_nan=False)+'\n')
def replace_once(source,old,new):
    assert source.count(old)==1
    return source.replace(old,new,1)

RAW_TARGET='''// Raw six-coordinate target for the one retained-current control hypothesis.
// Tuple order matches the separately reviewed scalar RawSix program.
std::array<double,6> rawColorFilter(double rate, double frequency, double gainDb) {
    const double w = 2 * pi * std::min(frequency, rate * .45) / rate, sine = std::sin(w), cosine = std::cos(w);
    const double amplitude = std::pow(10.0, gainDb / 40);
    const double alpha = sine * std::sinh((std::log(2.0) / 2) * 1.893 * w / sine);
    const double u = alpha / amplitude;
    const double middle = -2 * cosine;
    return {std::fma(alpha, amplitude, 1.0), middle, std::fma(-alpha, amplitude, 1.0),
            1 + u, middle, 1 - u};
}
'''
RESET='''        colorRawCurrent = {1.f,0.f,0.f,1.f,0.f,0.f};
        colorRawTarget = colorRawPrevious = {1.,0.,0.,1.,0.,0.};
        colorRawDelta = {};
'''
OLD_CONTROL='''                // Absolute coefficient targets follow current controls.
                // Settled targets do not accumulate a knob-path-dependent endpoint.
                if((frameCount&31u)==0) {
                    colorStart=colorEnd;
                    colorEnd=colorFilter(sampleRate,colorFrequencyState,colorGainState);
                }
                if(newActivation && n==0)
                    colorStart=colorEnd=colorFilter(sampleRate,colorFrequencyState,colorGainState);
                p[n].eq=interpolate(colorStart,colorEnd,double(frameCount&31u)/32);
'''
NEW_CONTROL='''                if(identifiedHpPair!=0) {
                    // One raw-six control graph at the three measured rates.
                    // Double targets/previous/deltas, Float retained raw current.
                    if((frameCount&31u)==0) {
                        colorRawTarget=rawColorFilter(sampleRate,colorFrequencyState,colorGainState);
                        for(size_t i=0;i<colorRawCurrent.size();++i)
                            colorRawDelta[i]=(colorRawTarget[i]-colorRawPrevious[i])/32.;
                        colorRawPrevious=colorRawTarget;
                    }
                    if(newActivation && n==0) {
                        colorRawTarget=colorRawPrevious=rawColorFilter(sampleRate,colorFrequencyState,colorGainState);
                        for(size_t i=0;i<colorRawCurrent.size();++i)
                            colorRawCurrent[i]=static_cast<float>(colorRawTarget[i]);
                        colorRawDelta={};
                    }
                    // Emit all five normalized Float coefficients before adding
                    // delta; promotion into Coefficients is exact. Direct Double
                    // division is intentional, with no reciprocal or target normalization.
                    const double rawA0=static_cast<double>(colorRawCurrent[3]);
                    p[n].eq={static_cast<float>(static_cast<double>(colorRawCurrent[0])/rawA0),
                             static_cast<float>(static_cast<double>(colorRawCurrent[1])/rawA0),
                             static_cast<float>(static_cast<double>(colorRawCurrent[2])/rawA0),
                             static_cast<float>(static_cast<double>(colorRawCurrent[4])/rawA0),
                             static_cast<float>(static_cast<double>(colorRawCurrent[5])/rawA0)};
                    for(size_t i=0;i<colorRawCurrent.size();++i)
                        colorRawCurrent[i]=static_cast<float>(static_cast<double>(colorRawCurrent[i])+colorRawDelta[i]);
                } else {
'''+''.join('    '+line if line.strip() else line for line in OLD_CONTROL.splitlines(True))+'''                }
'''
MEMBERS='''    // Raw tuple order: b0,b1,b2,a0,a1,a2. No audio-state change.
    std::array<float,6> colorRawCurrent{1.f,0.f,0.f,1.f,0.f,0.f};
    std::array<double,6> colorRawTarget{1.,0.,0.,1.,0.,0.}, colorRawPrevious{1.,0.,0.,1.,0.,0.};
    std::array<double,6> colorRawDelta{};
'''

def main():
    assert not (OUT/'SOURCE-PREPARATION.json').exists()
    assert not any(OUT.rglob('*.dylib')) and not (OUT/'renders').exists()
    raw=CANONICAL/'plugins/Fatstack/src/Fatstack.cpp'
    assert sha(raw)==sha(OLD/'model.cpp')==RAW_SHA
    assert sha(OLD/'bridge.cpp')==BRIDGE_SHA
    source=raw.read_text();candidate=source
    anchor='double db(double value) { return std::pow(10.0, value / 20); }\n'
    candidate=replace_once(candidate,anchor,RAW_TARGET+anchor)
    anchor_reset='        colorStart = colorEnd = {};\n'
    candidate=replace_once(candidate,anchor_reset,anchor_reset+RESET)
    candidate=replace_once(candidate,OLD_CONTROL,NEW_CONTROL)
    anchor_member='    Coefficients highpassInitial, colorStart, colorEnd;\n'
    candidate=replace_once(candidate,anchor_member,anchor_member+MEMBERS)
    restored=candidate.replace(RAW_TARGET,'',1).replace(RESET,'',1).replace(NEW_CONTROL,OLD_CONTROL,1).replace(MEMBERS,'',1)
    assert restored==source,'Changes escaped the four declared Color-control edits.'
    shared=OUT/'source209';shared.mkdir()
    copies=[]
    for name in ['FastApproxMath.h','FloatGainMapping.h','LICENSE']:
        shutil.copy2(OLD/name,shared/name);copies.append((OLD/name,shared/name))
    shutil.copytree(OLD/'framework',shared/'framework')
    copies.extend((OLD/'framework'/q.relative_to(shared/'framework'),q)
        for q in sorted((shared/'framework').rglob('*')) if q.is_file())
    commands={}
    for name,text in [('canonical209',source),('raw-six',candidate)]:
        folder=OUT/name;folder.mkdir();(folder/'model.cpp').write_text(text)
        shutil.copy2(OLD/'bridge.cpp',folder/'bridge.cpp');copies.append((OLD/'bridge.cpp',folder/'bridge.cpp'))
        commands[name]=[str(COMPILER),'-std=c++17','-O3','-fno-fast-math','-ffp-contract=off',
            '-fno-associative-math','-dynamiclib','-nostdinc++','-isysroot',str(SDK),
            '-isystem',str(SDK/'usr/include/c++/v1'),'-I',str(shared),'-I',str(shared/'framework'),
            str(folder/'bridge.cpp'),'-o',str(folder/'render.dylib')]
    assert sha(OUT/'canonical209/model.cpp')==RAW_SHA
    for original,destination in copies:assert sha(original)==sha(destination)
    (OUT/'SOURCE-DIFF.patch').write_text(''.join(difflib.unified_diff(source.splitlines(True),candidate.splitlines(True),
        fromfile='canonical209/model.cpp',tofile='raw-six/model.cpp')))
    dump(OUT/'BUILD-COMMANDS.json',dict(commands=commands,no_build_executed=True,
        compiler_and_sysroot_from_accepted_CLT_recipe=True,
        eligibility_and_root_preoutput_source_freeze_required_before_build=True))
    snapshot=OUT/'scalar-contract';snapshot.mkdir()
    scalar_files=['scalar.py','PROPOSAL-IMPLEMENTATION.md','EXECUTION-DECLARATION.json','DECLARATION.json',
                  'FROZEN-BEFORE-CONTROLS.json']
    for name in scalar_files:
        shutil.copy2(SCALAR/name,snapshot/name);copies.append((SCALAR/name,snapshot/name))
    pins={str(q):sha(q) for q in sorted(OUT.rglob('*')) if q.is_file()}
    for original,_ in copies:pins[str(original)]=sha(original)
    for path in [raw,OLD/'model.cpp',COMPILER,SDK/'usr/include/c++/v1/cmath',SDK/'usr/include/math.h',
                 CANONICAL/'LICENSE']:
        pins[str(path)]=sha(path)
    runtime=read(BASE/'measurements/refinement-v15-2026-12-16/closeout/RUNTIME-BASELINE.json')
    assert len(runtime['unchanged_runtime_files'])==57
    for row in runtime['unchanged_runtime_files']:
        path=CANONICAL/row['path'];assert sha(path)==row['sha256'];pins[str(path)]=sha(path)
    dump(OUT/'SOURCE-PREPARATION.json',dict(status='SOURCE_ONLY_CONDITIONAL_ON_SCALAR_ELIGIBILITY_NOT_BUILT',
        canonical_raw_source_sha256=RAW_SHA,candidate_source_sha256=sha(OUT/'raw-six/model.cpp'),
        candidate_count=1,declared_Color_control_edit_blocks=4,
        exact_reverse_projection_recovers_entire_canonical_source=True,
        all57production_runtime_files_unchanged=True,
        scalar_snapshot_is_preparation_context_not_final_scalar_eligibility_receipt=True,
        scalar_source_freeze_sha256=sha(SCALAR/'FROZEN-BEFORE-CONTROLS.json'),
        no_build_compiler_load_model_or_audio_execution=True,
        no_runtime_UI_Git_index_device_version_or_parameter_change=True,
        copies=[dict(original=str(a),destination=str(b),sha256=sha(b)) for a,b in copies],files=pins))
    print('Prepared exactly one raw-six runtime SOURCE candidate; no compiler/model/plugin executed.')

if __name__=='__main__':main()
