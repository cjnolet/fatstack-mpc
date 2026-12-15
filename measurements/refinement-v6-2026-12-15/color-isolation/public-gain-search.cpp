#include "FastApproxMath.h"
#include <cmath>
#include <cstdint>
#include <cstring>
#include <iomanip>
#include <iostream>
#include <vector>

int main() {
    std::cout << std::setprecision(17) << "{\"scope\":\"Public helper only; normalized Gain mapping remains a black-box test hypothesis.\",\"targets\":[";
    bool first=true;
    for(float target: {.25f,.125f}) {
        float guess=static_cast<float>((20*std::log10(target)+36)/72);
        uint32_t center;std::memcpy(&center,&guess,4);
        std::vector<uint32_t> hits;
        for(uint32_t bits=center-8192;bits<=center+8192;++bits) {
            float n;std::memcpy(&n,&bits,4);
            const float p1=(n-.5f)*72.f;
            const float p2=std::fma(72.f,n,-36.f);
            volatile float product=72.f*n;
            const float p3=product-36.f;
            if(fatstackMath::decibels(p1)==target && fatstackMath::decibels(p2)==target && fatstackMath::decibels(p3)==target)
                hits.push_back(bits);
        }
        if(!first)std::cout<<",";first=false;
        std::cout<<"{\"target\":"<<target<<",\"public_scan_center_bits\":"<<center<<",\"declared_radius\":8192,\"hits\":[";
        bool firsthit=true;
        for(uint32_t bits:hits) {
            float n;std::memcpy(&n,&bits,4);
            if(!firsthit)std::cout<<",";firsthit=false;
            std::cout<<"{\"bits\":"<<bits<<",\"normalized\":"<<n<<",\"plain_fma\":"<<std::fma(72.f,n,-36.f)<<"}";
        }
        std::cout<<"]}";
    }
    std::cout<<"]}\n";
}
