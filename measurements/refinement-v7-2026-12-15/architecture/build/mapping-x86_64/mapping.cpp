#include <juce_core/juce_core.h>
#include "mpc_plugin.h"
#include <fstream>
#include <vector>
#include <cmath>

// Same empty release-mode sentinel definition as JUCE's juce_core.cpp.
// This one-TU header-only range probe has no linked JUCE module object.
namespace juce {
this_will_fail_to_link_if_some_of_your_compile_units_are_built_in_release_mode
    ::this_will_fail_to_link_if_some_of_your_compile_units_are_built_in_release_mode() noexcept {}
}

int main(int argc,char** argv) {
    if(argc!=3) return 2;
    std::ifstream input(argv[1],std::ios::binary);
    int count=0;input.read(reinterpret_cast<char*>(&count),4);
    std::vector<float> norms(count);input.read(reinterpret_cast<char*>(norms.data()),count*4);
    std::ofstream output(argv[2],std::ios::binary);
    mpc::ScopedDenormalsOff denormals;
    for (int index=0;index<4;++index) {
        float minimum=0,maximum=0;
        input.read(reinterpret_cast<char*>(&minimum),4);input.read(reinterpret_cast<char*>(&maximum),4);
        auto p=mpc::floatParam("test","test",minimum,maximum,0);
        juce::NormalisableRange<float> oldRange(minimum,maximum);
        juce::NormalisableRange<float> explicitRange(minimum,maximum,
            [](float start,float end,float norm){return std::fma(end-start,norm,start);},
            [](float start,float end,float plain){return (plain-start)/(end-start);});
        for(float norm:norms) {
            float oldPlain=oldRange.convertFrom0to1(norm);
            float newPlain=explicitRange.convertFrom0to1(norm);
            float oldNorm=p.toNormalised(oldPlain), newNorm=p.toNormalised(newPlain);
            float row[]={norm,oldPlain,newPlain,oldNorm,newNorm,
                std::fma(maximum-minimum,oldNorm,minimum),
                std::fma(maximum-minimum,newNorm,minimum),
                oldRange.convertTo0to1(oldPlain),explicitRange.convertTo0to1(newPlain)};
            output.write(reinterpret_cast<char*>(row),sizeof(row));
        }
    }
    return !input || !output;
}
