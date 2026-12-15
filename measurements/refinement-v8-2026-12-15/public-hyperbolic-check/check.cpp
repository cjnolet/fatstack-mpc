// Diagnostic only. Public fastapprox headers retain their BSD notices.
#include "public/fasthyperbolic.h"
#include <cmath>
#include <cstdio>

int main() {
    constexpr double pi=3.14159265358979323846;
    constexpr double rates[]={44100.,48000.,96000.};
    constexpr double frequencies[]={40.,45.481204986572266,128.,6720.};
    std::puts("rate,frequency,nominal_bandwidth,method,argument,sinh_value,effective_exact_bandwidth");
    for(double rate:rates) for(double f:frequencies) {
        const double w=2*pi*f/rate;
        const double scale=std::log(2.)*.5*w/std::sin(w);
        const float argument=static_cast<float>(1.9*scale);
        const float values[]={std::sinh(argument),fastsinh(argument),fastersinh(argument)};
        const char* names[]={"libm_float_sinh","public_fastsinh","public_fastersinh"};
        for(int i=0;i<3;++i)
            std::printf("%.0f,%.17g,1.9,%s,%.17g,%.17g,%.17g\n",rate,f,names[i],
                        double(argument),double(values[i]),std::asinh(double(values[i]))/scale);
    }
}
