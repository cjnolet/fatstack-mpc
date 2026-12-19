#include "PluginProcessor.cpp"
#include <fstream>
#include <iomanip>
#include <iostream>
#include <set>

static unsigned bits(float x) { unsigned w; std::memcpy(&w,&x,4); return w; }
static float unfused(float span,float n) {volatile float p=span*n;return p-span*.5f;}
int main(int argc,char**argv) {
    if (argc != 2) { std::cerr << "Usage: FatstackGainStateTest output.json\n"; return 2; }
    uint64_t checks=0,failures=0,xmlStates=0,normalizedControls=0,audioWords=0;
    double maxPlain=0;std::vector<std::string> errors;
    auto check=[&](bool ok,const std::string& message){++checks;if(!ok){++failures;if(errors.size()<30)errors.push_back(message);}};
    FatstackProcessor processor;
    auto* gain=dynamic_cast<juce::AudioParameterFloat*>(processor.getParameters()[3]);
    check(gain!=nullptr,"JUCE Gain parameter");
    check(gain->range.start==-36&&gain->range.end==36,"72-span JUCE bounds");
    std::vector<float> oldNorm;
    for(int i=0;i<=540;++i)oldNorm.push_back(float(double(i)/540));
    for(float p:{-.0002f,-.0001f,-.00005f,.00005f,.0001f,.0002f})oldNorm.push_back((p+24)/48);
    for(float n:oldNorm)for(bool fused:{false,true}){
        const float plain=fused?std::fma(48.f,n,-24.f):unfused(48.f,n);
        juce::XmlElement state("FATSTACK");state.setAttribute("program",0);
        state.setAttribute("output",0.);state.setAttribute("fatness",0.);state.setAttribute("color",0.);state.setAttribute("gain",double(plain));
        juce::MemoryBlock block;juce::AudioProcessor::copyXmlToBinary(state,block);
        processor.setStateInformation(block.getData(),int(block.getSize()));
        const double error=std::abs(double(gain->get())-plain);maxPlain=std::max(error,maxPlain);
        check(error<=2e-5,"XML plain Gain recall");
        check(gain->get()==fatstackParameters::gainPlain(fatstackParameters::gainNormalised(plain)),"XML nearest declared Gain image");
        juce::MemoryBlock saved;processor.getStateInformation(saved);
        auto round=juce::AudioProcessor::getXmlFromBinary(saved.getData(),int(saved.getSize()));
        check(round&&float(round->getDoubleAttribute("gain"))==gain->get(),"XML saves current plain Gain");++xmlStates;
    }
    unsigned random=0x26031807u;
    for(int i=0;i<20000;++i){
        random^=random<<13;random^=random>>17;random^=random<<5;
        const float n=float(double(random)/4294967295.);
        processor.getParameters()[3]->setValue(n);
        const float plain=fatstackParameters::gainPlain(n);
        check(gain->get()==plain,"JUCE explicit normalized decode");
        const float back=fatstackParameters::gainNormalised(gain->get());
        check(fatstackParameters::gainPlain(back)==plain,"preserves representable Gain target");++normalizedControls;
    }
    uint64_t nonGainControls=0;
    for(int p:{0,1,2}) {
        auto* actual=dynamic_cast<juce::AudioParameterFloat*>(processor.getParameters()[p]);
        Fatstack definitions;const auto& d=definitions.param(p);
        juce::NormalisableRange<float> old(d.min,d.max);
        check(actual&&actual->range.start==old.start&&actual->range.end==old.end,"non-Gain bounds unchanged");
        for(int i=0;i<20000;++i) {
            random^=random<<13;random^=random>>17;random^=random<<5;
            const float n=float(double(random)/4294967295.);
            processor.getParameters()[p]->setValue(n);
            const float expected=old.convertFrom0to1(n);
            check(bits(actual->get())==bits(expected),"ordinary JUCE non-Gain forward word");
            check(bits(processor.getParameters()[p]->getValue())==bits(old.convertTo0to1(expected)),"ordinary JUCE non-Gain inverse word");
            ++nonGainControls;
        }
    }
    for(double rate:{44100.,48000.,96000.})for(float normalized:{0.f,.25f,.5f,.75f,1.f,.317f,.9082025289535522f}){
        // Match direct's fresh lifetime; a host reset deliberately preserves DSP state.
        FatstackProcessor processor;
        processor.setRateAndBufferSizeDetails(rate,128);
        const float initial[]={.8f,.371f,.25f,normalized};
        Fatstack direct;
        for(int p=0;p<4;++p){processor.getParameters()[p]->setValue(initial[p]);const auto& def=direct.param(p);float v=p==3 ? fatstackParameters::gainPlain(initial[p]) : juce::NormalisableRange<float>(def.min,def.max).convertFrom0to1(initial[p]);if(p==3)direct.setNormalised(p,fatstackParameters::gainNormalised(v));else direct.set(p,v);}
        processor.prepareToPlay(rate,128);direct.prepare(rate,128);processor.reset();direct.reset();
        for(int block=0;block<80;++block){
            juce::AudioBuffer<float> audio(2,128);float left[128],right[128],ol[128],orr[128];
            for(int n=0;n<128;++n){const int t=block*128+n;left[n]=.1f*float(std::sin(.031*t));right[n]=.07f*float(std::cos(.047*t));audio.setSample(0,n,left[n]);audio.setSample(1,n,right[n]);}
            juce::MidiBuffer midi;processor.processBlock(audio,midi);
            const float* in[]={left,right};float*out[]={ol,orr};mpc::ProcessContext c;c.inputs=in;c.outputs=out;c.numInputs=c.numOutputs=2;c.numFrames=128;c.sampleRate=rate;direct.process(c);
            for(int n=0;n<128;++n){check(bits(audio.getSample(0,n))==bits(ol[n]),"actual JUCE/direct channel L audio");check(bits(audio.getSample(1,n))==bits(orr[n]),"actual JUCE/direct channel R audio");audioWords+=2;}
        }
        check(processor.getLatencySamples()==0&&direct.info().latencySamples==0,"Gain correction retains zero raw latency");
    }
    std::ofstream out(argv[1]);
    if (!out) { std::cerr << "Cannot open output JSON\n"; return 2; }
    out<<"{\n\"checks\":"<<checks<<",\"failures\":"<<failures<<",\"XML_states\":"<<xmlStates<<",\"normalized_controls\":"<<normalizedControls<<",\"nonGain_controls\":"<<nonGainControls<<",\"audio_words\":"<<audioWords<<",\"maximum_plain_recall_error_db\":"<<std::setprecision(17)<<maxPlain<<",\"errors\":[";
    for(size_t i=0;i<errors.size();++i)out<<(i?",":"")<<std::quoted(errors[i]);out<<"]}\n";
    std::cout<<"checks="<<checks<<" failures="<<failures<<" XML="<<xmlStates<<" audio="<<audioWords<<'\n';return failures?1:0;
}
