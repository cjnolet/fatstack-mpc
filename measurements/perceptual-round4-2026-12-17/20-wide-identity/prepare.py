from pathlib import Path
import shutil,json,hashlib,difflib
O=Path(__file__).resolve().parent; W=O.parents[1]; P=W/'fatstack-twenty-round2-20261217/01-wide-gain'; S=W/'FATSTACK-build/fatstack-mpc'; Q=O/'project'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
assert not (O/'FROZEN-BEFORE.json').exists()
shutil.copytree(S/'desktop',Q/'desktop');(Q/'plugins/Fatstack/src').mkdir(parents=True)
for f in ['FastApproxMath.h','FloatGainMapping.h']:shutil.copyfile(P/'build/H1'/f,Q/'plugins/Fatstack/src'/f)
shutil.copyfile(P/'H1.cpp',Q/'plugins/Fatstack/src/Fatstack.cpp')
s=(P/'PluginProcessor.cpp').read_text().replace('return "FATSTACK";','return "Fatstack Wide Experimental";').replace('juce::XmlElement state("FATSTACK");','juce::XmlElement state("FATSTACK_WIDE_EXPERIMENTAL");\n        state.setAttribute("schemaVersion", 1);').replace('!state->hasTagName("FATSTACK")','!state->hasTagName("FATSTACK_WIDE_EXPERIMENTAL") || state->getIntAttribute("schemaVersion", -1) != 1')
(Q/'desktop/PluginProcessor.cpp').write_text(s)
c=(Q/'desktop/CMakeLists.txt').read_text().replace('com.coreynolet.fatstack"','com.coreynolet.fatstack.wide.experimental"').replace('PLUGIN_CODE CnFs','PLUGIN_CODE CnFw').replace('PRODUCT_NAME "FATSTACK"','PRODUCT_NAME "Fatstack Wide Experimental"')
c='\n'.join(l for l in c.splitlines() if 'juce_add_bundle_resources_directory' not in l)+'\n'
c+='\njuce_add_console_app(WideStateCheck PRODUCT_NAME "WideStateCheck")\ntarget_sources(WideStateCheck PRIVATE StateCheck.cpp)\ntarget_include_directories(WideStateCheck PRIVATE "${MPC_SDK_DIR}/framework")\ntarget_compile_features(WideStateCheck PRIVATE cxx_std_17)\ntarget_compile_definitions(WideStateCheck PRIVATE JUCE_WEB_BROWSER=0 JUCE_USE_CURL=0)\ntarget_link_libraries(WideStateCheck PRIVATE juce::juce_audio_utils)\n'
(Q/'desktop/CMakeLists.txt').write_text(c)
(Q/'desktop/StateCheck.cpp').write_text('''#include "PluginProcessor.cpp"
#include <iostream>
int main() {
 juce::ScopedJuceInitialiser_GUI gui; FatstackProcessor p;
 auto require=[](bool ok){if(!ok) throw std::runtime_error("state check failed");};
 require(p.getName()=="Fatstack Wide Experimental"); require(p.getParameters().size()==4);
 const char* ids[]={"output","fatness","color","gain"};
 for(int i=0;i<4;++i) require(dynamic_cast<juce::AudioProcessorParameterWithID*>(p.getParameters()[i])->paramID==ids[i]);
 auto* g=p.getParameters()[3];g->setValueNotifyingHost(.75f); juce::MemoryBlock saved;p.getStateInformation(saved);
 g->setValueNotifyingHost(.25f);p.setStateInformation(saved.getData(),(int)saved.getSize());require(std::abs(g->getValue()-.75f)<1e-6f);
 for(auto xml:{"<FATSTACK gain=\\"-12\\"/>","<FATSTACK_WIDE_EXPERIMENTAL gain=\\"-12\\"/>","<FATSTACK_WIDE_EXPERIMENTAL schemaVersion=\\"2\\" gain=\\"-12\\"/>"}) {juce::MemoryBlock bad;auto state=juce::parseXML(xml);juce::AudioProcessor::copyXmlToBinary(*state,bad);p.setStateInformation(bad.getData(),(int)bad.getSize());require(std::abs(g->getValue()-.75f)<1e-6f);}
 std::cout<<"PASS name; four IDs/order; tagged state roundtrip; old/untagged/wrong-version state rejected; gain .75 = "<<g->getText(.75f,128)<<"\\n";
}
''')
# Use exactly existing physical schedules and strictly compiled prior adapter sources.
for label in ['H0','H1']:
 d=O/'native'/label;shutil.copytree(P/'build'/label,d,ignore=shutil.ignore_patterns('*.dylib','compile.log'))
shutil.copyfile(P/'candidate.patch',O/'prior-candidate.patch')
rows=json.loads((P/'RECORDS.json').read_text())
fresh=json.loads((P/'fresh/RECORDS.json').read_text())
for r in fresh:r['id']='known-prior-'+r['id']
rows+=fresh;dump(O/'RECORDS.json',rows)
dump(O/'PROTOCOL.json',{'candidate':'Exact prior c655 wide DSP and inverse. Separate opt-in desktop identity only. No fitting.','identity':{'name':'Fatstack Wide Experimental','bundle':'com.coreynolet.fatstack.wide.experimental','code':'CnFw','schema':'FATSTACK_WIDE_EXPERIMENTAL version1'},'scope_correction':'Mandated source has 4 parameters, not 17. Preserve actual 4 IDs/order.','known_selection_records':187,'schedules':'H0 +/-24 and H1 +/-36 separately stored in records; expanded equal-position endpoints are capability comparisons.','proxy':'Frozen round4 shared/perceptual.py. All old failures retained. No inaudibility or migration claim.','wrapper':'Public host render if built. State executable verifies tagged versioned roundtrip and rejection. No install/sign/release/device/main product changes.'})
files=[p for p in O.rglob('*') if p.is_file()]
for r in rows:files.extend(Path(r[k]) if Path(r[k]).exists() else Path(str(r[k])+'.gz') for k in ['input','reference','golden'] if r.get(k))
files+=[O.parent/'shared/perceptual.py']
dump(O/'FROZEN-BEFORE.json',{'before_compile_and_outputs':True,'files':{str(p):sha(p) for p in files}})
