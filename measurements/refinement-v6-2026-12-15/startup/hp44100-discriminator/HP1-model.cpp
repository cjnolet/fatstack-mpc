// Independently reconstructed from public black-box input/output measurements.
// Research-only isolated 44.1 kHz HP1; not a complete plugin.
#include <cmath>
#include <cstdint>
#include <cstring>

static float bits(uint32_t word) { float value; std::memcpy(&value,&word,4);return value; }
extern "C" void renderHP1(int count,const float* input,float* output) {
    float b0=bits(0x38529c89), a1=bits(0x3ffd47f6), a2=bits(0x3f7a9d15);
    const float stepB0=bits(0x3cff7183), stepA1=bits(0xbdfe5e50);
    // This increment reproduces the observable a2 curve. Multiple nearby
    // intended step floats yield the same rounded accumulated coefficients.
    const float stepA2=.00052487850189208984375f;
    float x1[2]={},x2[2]={},y1[2]={},y2[2]={};
    bool awake=false;int phase=0;
    for(int n=0;n<count;++n) {
        if(std::fmax(std::abs(input[2*n]),std::abs(input[2*n+1]))>0x1.4f8bp-17f)awake=true;
        for(int ch=0;ch<2;++ch) {
            const float x=input[2*n+ch];
            if(!awake){output[2*n+ch]=x;continue;}
            float y=b0*x;
            y=std::fma(-2*b0,x1[ch],y);
            y=std::fma(b0,x2[ch],y);
            y=std::fma(-a1,y1[ch],y);
            y=std::fma(-a2,y2[ch],y);
            x2[ch]=x1[ch];x1[ch]=x;y2[ch]=y1[ch];y1[ch]=y;
            output[2*n+ch]=y;
        }
        if(awake&&phase<32){b0+=stepB0;a1+=stepA1;a2+=stepA2;++phase;}
    }
}
