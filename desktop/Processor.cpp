#include <juce_audio_utils/juce_audio_utils.h>
#include "FatstackDSP.h"
class Processor final : public juce::AudioProcessor {
 using State=juce::AudioProcessorValueTreeState;
 static State::ParameterLayout layout(){
  State::ParameterLayout l;
  auto add=[&](const char* id,const char* name,float lo,float hi,float def,const char* unit){
   l.add(std::make_unique<juce::AudioParameterFloat>(juce::ParameterID{id,1},name,juce::NormalisableRange<float>(lo,hi,.01f),def,juce::AudioParameterFloatAttributes().withLabel(unit)));
  };
  add("output","Output",-24,6,0,"dB"); add("fatness","Fatness",0,100,0,"%");
  add("color","Color",0,100,50,"%"); add("gain","Gain",-24,24,0,"dB");
  add("mix","Mix",0,100,100,"%");
  l.add(std::make_unique<juce::AudioParameterBool>(juce::ParameterID{"auto_gain",1},"Auto Gain",false));
  l.add(std::make_unique<juce::AudioParameterChoice>(juce::ParameterID{"oversampling",1},"Oversampling",juce::StringArray{"1x","2x","4x"},2)); return l;
 }
 State state{*this,nullptr,"FATSTACK",layout()};
 FatstackDSP dsp;
 float v(const char* id){return state.getRawParameterValue(id)->load();}
public:
 Processor():AudioProcessor(BusesProperties().withInput("Input",juce::AudioChannelSet::stereo(),true).withOutput("Output",juce::AudioChannelSet::stereo(),true)){}
 const juce::String getName() const override{return "FATSTACK";}
 bool acceptsMidi() const override{return false;}
 bool producesMidi() const override{return false;}
 bool isMidiEffect() const override{return false;}
 double getTailLengthSeconds() const override{return 0;}
 int getNumPrograms() override{return 1;}
 int getCurrentProgram() override{return 0;}
 void setCurrentProgram(int) override{}
 const juce::String getProgramName(int) override{return "Init";}
 void changeProgramName(int,const juce::String&) override{}
 bool isBusesLayoutSupported(const BusesLayout& b) const override{return b.getMainInputChannelSet()==juce::AudioChannelSet::stereo() && b.getMainOutputChannelSet()==juce::AudioChannelSet::stereo();}
 void prepareToPlay(double sr,int) override{dsp.prepare(sr,v("fatness"),v("color"),v("gain"),v("output"));}
 void releaseResources() override{}
 void reset() override{dsp.reset(v("fatness"),v("color"),v("gain"),v("output"));}
 void processBlock(juce::AudioBuffer<float>& b,juce::MidiBuffer&) override{
  juce::ScopedNoDenormals guard;
  if(b.getNumChannels()!=2){b.clear();return;}
  const float* in[]={b.getReadPointer(0),b.getReadPointer(1)};
  float* out[]={b.getWritePointer(0),b.getWritePointer(1)};
  dsp.process(in,out,2,2,b.getNumSamples(),v("fatness"),v("color"),v("gain"),v("output"),v("mix"),v("auto_gain")>=.5f,int(v("oversampling")));
 }
 bool hasEditor() const override{return true;}
 juce::AudioProcessorEditor* createEditor() override{return new juce::GenericAudioProcessorEditor(*this);}
 void getStateInformation(juce::MemoryBlock& dest) override{if(auto xml=state.copyState().createXml())copyXmlToBinary(*xml,dest);}
 void setStateInformation(const void* data,int size) override{if(auto xml=getXmlFromBinary(data,size))if(xml->hasTagName(state.state.getType()))state.replaceState(juce::ValueTree::fromXml(*xml));}
};
juce::AudioProcessor* JUCE_CALLTYPE createPluginFilter(){return new Processor();}
