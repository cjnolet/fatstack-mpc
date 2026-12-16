#!/usr/bin/env python3
"""One normalized-current-corrector SOURCE only; never compile/load/render DSP."""
from pathlib import Path
import difflib,hashlib,json,shutil,sys
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;BASE=OUT.parents[2]
CANONICAL=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
OLD=BASE/'measurements/refinement-v9-2026-12-15/gain-parameter-candidate/native209-build'
SCALAR=BASE/'measurements/refinement-v12-2026-12-16/color-state-law'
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
def once(source,old,new):
    assert source.count(old)==1
    return source.replace(old,new,1)

RESET='''        colorCorrectorCurrent = {1.f,0.f,0.f,0.f,0.f};
        colorCorrectorTarget = {};
        colorCorrectorDelta.fill(0.);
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
                    // The one V12 Double-target-minus-Float-current program.
                    if((frameCount&31u)==0) {
                        colorCorrectorTarget=colorFilter(sampleRate,colorFrequencyState,colorGainState);
                        colorCorrectorDelta[0]=(colorCorrectorTarget.b0-static_cast<double>(colorCorrectorCurrent[0]))/32.;
                        colorCorrectorDelta[1]=(colorCorrectorTarget.b1-static_cast<double>(colorCorrectorCurrent[1]))/32.;
                        colorCorrectorDelta[2]=(colorCorrectorTarget.b2-static_cast<double>(colorCorrectorCurrent[2]))/32.;
                        colorCorrectorDelta[3]=(colorCorrectorTarget.a1-static_cast<double>(colorCorrectorCurrent[3]))/32.;
                        colorCorrectorDelta[4]=(colorCorrectorTarget.a2-static_cast<double>(colorCorrectorCurrent[4]))/32.;
                    }
                    if(newActivation && n==0) {
                        colorCorrectorTarget=colorFilter(sampleRate,colorFrequencyState,colorGainState);
                        colorCorrectorCurrent={static_cast<float>(colorCorrectorTarget.b0),
                                               static_cast<float>(colorCorrectorTarget.b1),
                                               static_cast<float>(colorCorrectorTarget.b2),
                                               static_cast<float>(colorCorrectorTarget.a1),
                                               static_cast<float>(colorCorrectorTarget.a2)};
                        colorCorrectorDelta.fill(0.);
                    }
                    // Float current is promoted exactly into the unchanged Double
                    // audio coefficients; emit every component before any add.
                    p[n].eq={colorCorrectorCurrent[0],colorCorrectorCurrent[1],colorCorrectorCurrent[2],
                             colorCorrectorCurrent[3],colorCorrectorCurrent[4]};
                    for(size_t i=0;i<colorCorrectorCurrent.size();++i)
                        colorCorrectorCurrent[i]=static_cast<float>(static_cast<double>(colorCorrectorCurrent[i])+colorCorrectorDelta[i]);
                } else {
'''+''.join('    '+line if line.strip() else line for line in OLD_CONTROL.splitlines(True))+'''                }
'''
MEMBERS='''    // Normalized tuple order: b0,b1,b2,a1,a2. Delta is all zero, not identity.
    std::array<float,5> colorCorrectorCurrent{1.f,0.f,0.f,0.f,0.f};
    Coefficients colorCorrectorTarget;
    std::array<double,5> colorCorrectorDelta{};
'''

def main():
    assert not (OUT/'SOURCE-PREPARATION.json').exists() and not list(OUT.rglob('*.dylib'))
    assert not (OUT/'renders').exists()
    raw=CANONICAL/'plugins/Fatstack/src/Fatstack.cpp'
    assert sha(raw)==sha(OLD/'model.cpp')==RAW_SHA and sha(OLD/'bridge.cpp')==BRIDGE_SHA
    source=raw.read_text();candidate=source
    reset_anchor='        colorStart = colorEnd = {};\n'
    member_anchor='    Coefficients highpassInitial, colorStart, colorEnd;\n'
    candidate=once(candidate,reset_anchor,reset_anchor+RESET)
    candidate=once(candidate,OLD_CONTROL,NEW_CONTROL)
    candidate=once(candidate,member_anchor,member_anchor+MEMBERS)
    restored=candidate.replace(RESET,'',1).replace(NEW_CONTROL,OLD_CONTROL,1).replace(MEMBERS,'',1)
    assert restored==source
    assert 'std::array<double,5> colorCorrectorDelta{};' in candidate
    assert candidate.count('colorCorrectorDelta.fill(0.);')==2
    shared=OUT/'source209';shared.mkdir();copies=[]
    for name in ['FastApproxMath.h','FloatGainMapping.h','LICENSE']:
        shutil.copy2(OLD/name,shared/name);copies.append((OLD/name,shared/name))
    shutil.copytree(OLD/'framework',shared/'framework')
    copies.extend((OLD/'framework'/q.relative_to(shared/'framework'),q)
        for q in sorted((shared/'framework').rglob('*')) if q.is_file())
    commands={}
    for name,text in [('canonical209',source),('current-corrector',candidate)]:
        folder=OUT/name;folder.mkdir();(folder/'model.cpp').write_text(text)
        shutil.copy2(OLD/'bridge.cpp',folder/'bridge.cpp');copies.append((OLD/'bridge.cpp',folder/'bridge.cpp'))
        commands[name]=[str(COMPILER),'-std=c++17','-O3','-fno-fast-math','-ffp-contract=off',
            '-fno-associative-math','-dynamiclib','-nostdinc++','-isysroot',str(SDK),
            '-isystem',str(SDK/'usr/include/c++/v1'),'-I',str(shared),'-I',str(shared/'framework'),
            str(folder/'bridge.cpp'),'-o',str(folder/'render.dylib')]
    assert sha(OUT/'canonical209/model.cpp')==RAW_SHA
    (OUT/'SOURCE-DIFF.patch').write_text(''.join(difflib.unified_diff(source.splitlines(True),candidate.splitlines(True),
        fromfile='canonical209/model.cpp',tofile='current-corrector/model.cpp')))
    dump(OUT/'BUILD-COMMANDS.json',dict(commands=commands,no_build_executed=True,
        compiler_and_sysroot_from_accepted_CLT_recipe=True,root_preoutput_freeze_and_GO_required=True))
    snapshot=OUT/'scalar-contract';snapshot.mkdir()
    for name in ['finite_controls.py','PROPOSAL.md','DECLARATION.json','FROZEN-BEFORE-CONTROLS.json','REPORT.md','CONTROL-RESULTS.json']:
        shutil.copy2(SCALAR/name,snapshot/name);copies.append((SCALAR/name,snapshot/name))
    for a,b in copies:assert sha(a)==sha(b)
    pins={str(q):sha(q) for q in sorted(OUT.rglob('*')) if q.is_file()}
    for a,_ in copies:pins[str(a)]=sha(a)
    for q in [raw,OLD/'model.cpp',COMPILER,SDK/'usr/include/c++/v1/cmath',SDK/'usr/include/math.h',CANONICAL/'LICENSE']:
        pins[str(q)]=sha(q)
    runtime=read(BASE/'measurements/refinement-v15-2026-12-16/closeout/RUNTIME-BASELINE.json')
    assert len(runtime['unchanged_runtime_files'])==57
    for row in runtime['unchanged_runtime_files']:
        path=CANONICAL/row['path'];assert sha(path)==row['sha256'];pins[str(path)]=sha(path)
    dump(OUT/'SOURCE-PREPARATION.json',dict(status='ONE_SOURCE_ONLY_CURRENT_CORRECTOR_NOT_BUILT',
        canonical_raw_source_sha256=RAW_SHA,candidate_source_sha256=sha(OUT/'current-corrector/model.cpp'),candidate_count=1,
        declared_Color_control_edit_blocks=3,exact_reverse_projection_recovers_entire_canonical_source=True,
        delta_type='std::array<double,5>',delta_reset_and_first_snap='fill(0.)',delta_member_initializer_all_positive_zero=True,
        scalar_graph='V12 CoefficientProgram double_target_minus_float_current',
        unused_scalar_previous_target_diagnostic_not_consumed_by_runtime_arithmetic=True,
        source_context_does_not_waive_old_exact_failures_or_prove_sonic_improvement=True,
        all57production_runtime_files_unchanged=True,no_build_compiler_load_model_or_audio_execution=True,
        no_runtime_UI_Git_index_device_version_or_parameter_change=True,
        copies=[dict(original=str(a),destination=str(b),sha256=sha(b)) for a,b in copies],files=pins))
    print('Prepared one normalized-current-corrector SOURCE; no compiler/model/plugin executed.')

if __name__=='__main__':main()
