#!/usr/bin/env python3
"""Own-artifact state migration test; never edits/rebuilds a plugin project."""
from pathlib import Path
import hashlib,json,re,shlex,struct,subprocess,time

HERE=Path(__file__).resolve().parent
PROJECT=HERE.parents[2]
V8=PROJECT/'measurements/refinement-v8-2026-12-15'
OLD=V8/'unity-candidate/project'
NEW=HERE.parent/'gain-range-candidate/project'
UI=V8/'ui20-integration/project/mpc-skin'
SDK=PROJECT.parent/'mpc-plugin-builder-sdk'
JUCE=PROJECT.parent/'JUCE'
BUNDLE=Path('build-mac/FATSTACK_artefacts/Release/VST3/Fatstack.vst3')
NATIVE=Path('plugins/Fatstack/build/native/fatstack.dylib')

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(name,value):(HERE/name).write_text(json.dumps(value,indent=2)+'\n')
def f32(x):return struct.unpack('<f',struct.pack('<f',x))[0]
def bits(x):return struct.unpack('<I',struct.pack('<f',x))[0]
def number(w):return struct.unpack('<f',struct.pack('<I',w))[0]
def run(args,name):
    with (HERE/(name+'.log')).open('w') as f:
        p=subprocess.run(list(map(str,args)),cwd=HERE,stdout=f,stderr=subprocess.STDOUT)
    if p.returncode:raise RuntimeError(f'{name} failed: see log')

def plan(span):
    rows=[]
    for gain in [-span/2,-23.7,-18,-13.175999641418457,-12.3,-.001,-.00021,-.0002,-.0001,0,.0001,.0002,.00021,.001,3.171,13.17,18,23.7,span/2]:
        rows.append({'name':f'plain_{len(rows):02d}','normalized':f32(f32(f32(gain)+span/2)/span),'requested_plain':gain})
    for anchor in [0,.5,1]:
        w=bits(anchor)
        for step in [-2,-1,0,1,2]:
            if w+step<0:continue
            n=number(w+step)
            if 0<=n<=1:rows.append({'name':f'norm_{len(rows):02d}','normalized':n,'normalized_word':w+step})
    for n in [.071,.113,.271,.317,.337,.583,.617,.687,.863,.9082025289535522,.911]:
        rows.append({'name':f'offgrid_{len(rows):02d}','normalized':f32(n)})
    return rows

def main():
    write('plan-old.json',plan(48));write('plan-new.json',plan(72))
    flags={}
    # The frozen candidate only built plugin modules; reuse the existing
    # standalone host's public JUCE module objects read-only.
    oldbuild=PROJECT/'build-mac'
    flagbuild=OLD/'build-mac'
    for line in (flagbuild/'CMakeFiles/FatstackRender.dir/flags.make').read_text().splitlines():
        if ' = ' in line:
            a,b=line.split(' = ',1);flags[a]=shlex.split(b)
    link=shlex.split((flagbuild/'CMakeFiles/FatstackRender.dir/link.txt').read_text())
    objects=[oldbuild/p for p in link if p.endswith('.o') and not p.endswith('/OfflineRender.cpp.o')]
    pinned=[HERE/'state_host.cpp',HERE/'run.py',HERE/'plan-old.json',HERE/'plan-new.json',SDK/'framework/mpc_plugin.h',SDK/'framework/mpc_vst2_abi.h',JUCE/'modules/juce_audio_processors_headless/utilities/juce_AudioParameterFloat.cpp',JUCE/'modules/juce_audio_processors_headless/utilities/juce_AudioParameterFloat.h']
    for root in [OLD,NEW]:pinned += [root/NATIVE,root/BUNDLE/'Contents/MacOS/Fatstack',root/'plugins/Fatstack/src/Fatstack.cpp',root/'desktop/PluginProcessor.cpp',root/BUNDLE/'Contents/Resources/moduleinfo.json']
    pinned += [UI/NATIVE]+objects
    missing=[str(p) for p in pinned if not p.is_file()]
    if missing:raise RuntimeError(f'Missing frozen inputs: {missing}')
    frozen={str(p):sha(p) for p in pinned}
    write('FROZEN-BEFORE.json',{'time_ns':time.time_ns(),'scope':'Only owned FATSTACK artifacts; no audio processing or reference plugin access. No candidate build, reconfiguration, installation or source changes.','primary_state_tolerance_db':2e-5,'required':'Same UID/CIDs and parameter IDs; all7factoryGain0; v1/v2SDK and desktop XML restore within2e-5dB, exact differences retained. Near0 SDK tolerance exceptions retained as limitations.','files':frozen})
    sysroot='/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk'
    compile_args=['/usr/bin/c++',*flags['CXX_DEFINES'],*flags['CXX_INCLUDES'],*flags['CXX_FLAGS'],'-isysroot',sysroot,'-isystem',sysroot+'/usr/include/c++/v1','-I'+str(SDK/'framework'),'-c',HERE/'state_host.cpp','-o',HERE/'state_host.o']
    run(compile_args,'compile')
    original_output=link.index('-o')
    before=[x for x in link[1:original_output] if not x.endswith('.o')]
    run(['/usr/bin/c++',*before,HERE/'state_host.o',*objects,'-o',HERE/'state_host',*link[original_output+2:]],'link')
    host=HERE/'state_host'
    for label,old in [('raw208',OLD/NATIVE),('ui20',UI/NATIVE),('new209-own',NEW/NATIVE)]:
        run([host,'sdk',old,NEW/NATIVE,HERE/('plan-new.json' if label=='new209-own' else 'plan-old.json'),HERE/(label+'-sdk.json')],label+'-sdk')
    for label,root,pl in [('raw208',OLD,'plan-old.json'),('new209-own',NEW,'plan-new.json')]:
        d=HERE/(label+'-states');d.mkdir(exist_ok=True)
        run([host,'desktop-save',root/BUNDLE,HERE/pl,d,HERE/(label+'-desktop-saved.json')],label+'-desktop-save')
        run([host,'desktop-load',NEW/BUNDLE,HERE/pl,d,HERE/(label+'-desktop-recalled.json')],label+'-desktop-load')
    reports={p.name:json.loads(p.read_text()) for p in HERE.glob('*-sdk.json')}
    reports.update({p.name:json.loads(p.read_text()) for p in HERE.glob('*-desktop-recalled.json')})
    rows=[]
    for name,r in reports.items():
        cases=r['cases'];factory=r['factory_programs']
        rows.append({'report':name,'cases':len(cases),'maximum_plain_delta_db':max(abs(c['plain_delta']) for c in cases),'exact_plain_recalls':sum(c['plain_delta']==0 for c in cases),'all_within_declared_tolerance':all(abs(c['plain_delta'])<=2e-5 for c in cases),'factory_gain_zero':all(c['gain_plain']==0 and c['gain_normalized']==.5 for c in factory)})
    old_desktop=json.loads((HERE/'raw208-desktop-saved.json').read_text());new_desktop=json.loads((HERE/'raw208-desktop-recalled.json').read_text())
    cid=lambda root:re.findall(r'"CID"\s*:\s*"([A-F0-9]+)"',(root/BUNDLE/'Contents/Resources/moduleinfo.json').read_text())
    gates={'all_plain_recalls_within_2e_minus5_db':all(r['all_within_declared_tolerance'] for r in rows),'all_factory_gain_exact_zero':all(r['factory_gain_zero'] for r in rows),'all_sdk_UIDs_stable':all(r['old_uid']==r['new_uid'] for n,r in reports.items() if n.endswith('-sdk.json')),'desktop_parameter_ids_names_stable':old_desktop['parameters']==new_desktop['parameters'],'desktop_description_UID_stable':old_desktop['unique_id']==new_desktop['unique_id'],'VST3_component_controller_CIDs_stable':cid(OLD)==cid(NEW),'all_frozen_inputs_unchanged':all(sha(Path(p))==h for p,h in frozen.items())}
    write('RESULTS.json',{'gates':gates,'summary':rows,'old_CIDs':cid(OLD),'new_CIDs':cid(NEW),'limitations':['State/UI compatibility only; no audio and no reference interaction.','Float range remapping may change low bits of recalled dB values. SDK v2 near0 tolerance may retain old norm.','External normalized automation rescales after range expansion. Old/new recall is not sample-identical session compatibility.'],'host_sha256':sha(host)})
    print(json.dumps({'gates':gates,'summary':rows},indent=2))
    if not all(gates.values()):raise RuntimeError('Declared gate failed; inspect full results')

if __name__=='__main__':main()
