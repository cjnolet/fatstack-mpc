#include "mpc_plugin.h"
#undef MPC_PLUGIN_ENTRY
#define MPC_PLUGIN_ENTRY(PluginClass)
#include "../plugins/Fatstack/src/Fatstack.cpp"
#include <complex>
#include <iostream>
#include <stdexcept>

using Audio = std::array<std::vector<float>, 2>;
void require(bool condition, const char* message) { if (!condition) throw std::runtime_error(message); }
Audio render(int mode, float mix, bool automatic, float fatness, int rate=44100, int block=128,
             double hz=997, bool leftOnly=false, int frames=132300) {
    FatstackSkin plugin;
    plugin.set(1,fatness);plugin.set(2,50);plugin.set(4,float(mode));plugin.set(5,automatic?1.f:0.f);plugin.set(6,mix);
    plugin.prepare(rate,block);
    Audio result;for(auto& c:result)c.resize(static_cast<size_t>(frames));
    Audio input;for(auto& c:input)c.resize(static_cast<size_t>(block));
    for(int offset=0;offset<frames;offset+=block) {
        const int count=std::min(block,frames-offset);
        for(int n=0;n<count;++n) {
            input[0][static_cast<size_t>(n)]=float(.2*std::sin(2*pi*hz*(offset+n)/rate));
            input[1][static_cast<size_t>(n)]=leftOnly?0:input[0][static_cast<size_t>(n)];
        }
        const float* ins[]={input[0].data(),input[1].data()};
        float* outs[]={result[0].data()+offset,result[1].data()+offset};
        mpc::ProcessContext c;c.inputs=ins;c.outputs=outs;c.numInputs=c.numOutputs=2;c.numFrames=count;plugin.process(c);
    }
    for(const auto& channel:result)for(float v:channel)require(std::isfinite(v),"Nonfinite rendered audio");
    if(leftOnly) {
        require(std::abs(plugin.get(7)+13.9794f)<.3f,"Input meter incorrect");
        require(plugin.get(8)==-60,"Silent right input meter is not at its floor");
        require(plugin.get(9)>-50,"Output meter does not respond");
        require(plugin.get(10)==-60,"Silent right output meter is not at its floor");
    }
    return result;
}
double rms(const std::vector<float>& x,size_t start) {
    double sum=0;for(size_t i=start;i<x.size();++i)sum+=double(x[i])*x[i];return std::sqrt(sum/double(x.size()-start));
}
double magnitude(const std::vector<float>& x,double hz,int rate) {
    const size_t start=x.size()-static_cast<size_t>(rate);std::complex<double> value{};
    for(size_t i=start;i<x.size();++i) {
        const double t=double(i-start)/rate,w=.5-.5*std::cos(2*pi*t);
        value+=double(x[i])*w*std::exp(std::complex<double>(0,-2*pi*hz*t));
    }
    return std::abs(value);
}
int main() {
 try {
    int dryCases=0;
    for(int rate:{44100,48000,96000})for(int block:{32,128,512})for(int mode:{0,1,2,3}) {
        const auto y=render(mode,0,true,70,rate,block,997,false,4097);
        for(size_t n=0;n<y[0].size();++n) {
            const float expected=n<32?0:float(.2*std::sin(2*pi*997*double(n-32)/rate));
            require(std::abs(y[0][n]-expected)<1e-6,"Mix0 does not preserve the latency-aligned dry signal");
        }
        ++dryCases;
    }
    std::cout<<"PASS "<<dryCases<<" dry-path/rate/block/oversampling cases; exact 32-sample alignment\n";
    const auto loud=render(2,100,false,70),matched=render(2,100,true,70);
    const double target=.2/std::sqrt(2.0);
    const double before=20*std::log10(rms(loud[0],88200)/target),after=20*std::log10(rms(matched[0],88200)/target);
    require(std::abs(after)<.5,"Auto Gain does not match steady-state RMS");
    require(std::abs(after)+3<std::abs(before),"Auto Gain did not improve level matching");
    std::cout<<"PASS Auto Gain steady RMS error "<<before<<" -> "<<after<<" dB\n";
    for(int mode:{0,1,2,3})render(mode,100,false,80,44100,128,997,true,44100);
    std::cout<<"PASS four live meter outputs and stereo channel isolation in all modes\n";
    const auto single=render(0,100,false,90,44100,128,19000),four=render(2,100,false,90,44100,128,19000);
    const double aliasOne=magnitude(single[0],12900,44100)/magnitude(single[0],19000,44100);
    const double aliasFour=magnitude(four[0],12900,44100)/magnitude(four[0],19000,44100);
    const double reduction=20*std::log10(aliasFour/aliasOne);
    require(reduction<-10,"4x oversampling does not suppress the tested aliased harmonic");
    std::cout<<"PASS 4x oversampling reduces tested third-harmonic alias by "<<-reduction<<" dB\n";
    FatstackSkin state;state.prepare(44100,128);
    for(int i=0;i<7;++i)state.setNormalised(i,float(i+1)/8);
    std::array<float,7> saved{};for(int i=0;i<7;++i)saved[static_cast<size_t>(i)]=state.getNormalised(i);
    const auto bytes=state.internalSaveState();
    for(int i=0;i<7;++i)state.setNormalised(i,0);
    require(state.internalLoadState(bytes.data(),bytes.size()),"Saved state rejected");
    for(int i=0;i<7;++i)require(std::abs(state.getNormalised(i)-saved[static_cast<size_t>(i)])<1e-6,"Persistent control did not restore");
    for(int i=7;i<11;++i)require(!state.param(i).automatable,"Meter must not be automatable");
    require(state.info().latencySamples==32,"Host latency report is wrong");
    std::cout<<"PASS all seven persistent controls restore; meters are non-automatable; latency reported\n";
    Audio buffers;for(auto& c:buffers)c.resize(128);
    const float* inPlace[]={buffers[0].data(),buffers[1].data()};float* outPlace[]={buffers[0].data(),buffers[1].data()};
    for(int iteration=0;iteration<80;++iteration) {
        state.set(4,float(iteration%4));state.set(5,float(iteration%2));state.set(6,float(iteration%3)*50);
        for(int n=0;n<128;++n)buffers[0][static_cast<size_t>(n)]=buffers[1][static_cast<size_t>(n)]=float(.2*std::sin(.14*(n+iteration*128)));
        mpc::ProcessContext c;c.inputs=inPlace;c.outputs=outPlace;c.numInputs=c.numOutputs=2;c.numFrames=128;state.process(c);
        for(const auto& b:buffers)for(float sample:b)require(std::isfinite(sample),"Nonfinite mode-switch audio");
    }
    std::cout<<"PASS live oversampling/Auto Gain/Mix changes and in-place processing\n";
    return 0;
 } catch(const std::exception& error) {std::cerr<<"FAIL "<<error.what()<<'\n';return 1;}
}
