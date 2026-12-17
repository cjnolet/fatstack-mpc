#include "PluginProcessor.cpp"
#include <iostream>
int main() {
 juce::ScopedJuceInitialiser_GUI gui; FatstackProcessor p;
 auto require=[](bool ok){if(!ok) throw std::runtime_error("state check failed");};
 require(p.getName()=="Fatstack Wide Experimental"); require(p.getParameters().size()==4);
 const char* ids[]={"output","fatness","color","gain"};
 for(int i=0;i<4;++i) require(dynamic_cast<juce::AudioProcessorParameterWithID*>(p.getParameters()[i])->paramID==ids[i]);
 auto* g=p.getParameters()[3];g->setValueNotifyingHost(.75f); juce::MemoryBlock saved;p.getStateInformation(saved);
 g->setValueNotifyingHost(.25f);p.setStateInformation(saved.getData(),(int)saved.getSize());require(std::abs(g->getValue()-.75f)<1e-6f);
 for(auto xml:{"<FATSTACK gain=\"-12\"/>","<FATSTACK_WIDE_EXPERIMENTAL gain=\"-12\"/>","<FATSTACK_WIDE_EXPERIMENTAL schemaVersion=\"2\" gain=\"-12\"/>"}) {juce::MemoryBlock bad;auto state=juce::parseXML(xml);juce::AudioProcessor::copyXmlToBinary(*state,bad);p.setStateInformation(bad.getData(),(int)bad.getSize());require(std::abs(g->getValue()-.75f)<1e-6f);}
 std::cout<<"PASS name; four IDs/order; tagged state roundtrip; old/untagged/wrong-version state rejected; gain .75 = "<<g->getText(.75f,128)<<"\n";
}
