// Owned arithmetic and public-processing regressions for finite gain overflow.
#define main forcing_suite_main
#include "anti_denormal.cpp"
#undef main

namespace {
#ifndef FATSTACK_OVERFLOW_BASELINE
void helperDomains() {
    const float maximum=std::numeric_limits<float>::max();
    const float infinity=std::numeric_limits<float>::infinity();
    const float nan=std::numeric_limits<float>::quiet_NaN();
    for(float finite:{0.f,-0.f,tiny,-tiny,1.f,-1.f,maximum,-maximum})
        exact(fatstackDynamics::finiteSample(finite),finite,"finite containment must preserve every ordinary Float bit");
    exact(fatstackDynamics::finiteSample(nan),0.f,"NaN sample must become silence");
    exact(fatstackDynamics::multiply(maximum,2.f),maximum,"positive finite gain overflow must saturate");
    exact(fatstackDynamics::multiply(-maximum,2.f),-maximum,"negative finite gain overflow must saturate");
    exact(fatstackDynamics::multiply(0.f,infinity),0.f,"invalid gain product must become silence");
    for(double previous:{0.,.5,double(nan),double(infinity),double(-infinity)})
        for(float level:{0.f,.1f,maximum,infinity,nan})
            require(std::isfinite(fatstackDynamics::envelope(previous,level)),"detector must recover from nonfinite history and contain nonfinite input");
    for(float level:{0.f,.1f,maximum,infinity,-infinity,nan})
        for(float threshold:{.001f,1.f,maximum,0.f,-1.f,infinity,nan}) {
            const float gain=fatstackDynamics::reduction(level,threshold);
            require(std::isfinite(gain)&&gain>=0.f&&gain<=1.f,"compression ratio domain guard must return a finite gain in[0,1]");
        }
    for(float sample:{0.f,.5f,maximum,-maximum,infinity,-infinity,nan})
        for(float knee:{.9f,1.f,0.f,infinity,nan}) {
            const float output=fatstackDynamics::softClip(sample,knee);
            require(std::isfinite(output)&&std::abs(output)<=1.f,"soft clip must safely contain nonfinite input or knee");
        }
}
#endif

void productAndRecovery() {
    for(double rate:{44100.,48000.,96000.})for(int channels:{1,2})
    for(int mode:{0,1,2,3})for(float gain:{0.f,36.f}) {
        Fatstack p;p.set(3,gain);p.prepare(rate,65);
        Audio extreme(65,channels);
        for(int ch=0;ch<channels;++ch)for(int n=0;n<65;++n) {
            const bool stressed=mode<2 || ch==mode-2;
            const float sign=mode==1?-1.f:((n&1)?-1.f:1.f);
            extreme.input[ch][n]=stressed?sign*std::numeric_limits<float>::max():.1f;
        }
        extreme.process(p);
        for(int ch=0;ch<channels;++ch)for(float x:extreme.output[ch])
            require(std::isfinite(x),"finite extreme input must not create nonfinite output");
        require(std::isfinite(p.envelope),"finite extreme input must leave a finite detector state");
        Audio recovery(65,channels);
        for(int ch=0;ch<channels;++ch)for(int n=0;n<65;++n)
            recovery.input[ch][n]=float(.1*std::sin((n+1)*.071*(ch+1)));
        recovery.process(p);
        bool audibleWord=false;
        for(int ch=0;ch<channels;++ch)for(float x:recovery.output[ch]) {
            require(std::isfinite(x),"ordinary input after an extreme callback must remain finite");
            audibleWord=audibleWord || x!=0.f;
        }
        require(std::isfinite(p.envelope)&&audibleWord,"ordinary input must recover without a poisoned detector or permanent digital silence");
    }
}
}
int main(){try{mpc::ScopedDenormalsOff denormals;
#ifndef FATSTACK_OVERFLOW_BASELINE
helperDomains();
#endif
productAndRecovery();std::cout<<"PASS "<<checks<<" finite-overflow checks: signed gain saturation,NaN domains,ratio clamp,stereo extremes,normal recovery\n";return 0;}catch(const std::exception&e){std::cerr<<"FAIL after "<<checks<<" checks: "<<e.what()<<"\n";return 1;}}
