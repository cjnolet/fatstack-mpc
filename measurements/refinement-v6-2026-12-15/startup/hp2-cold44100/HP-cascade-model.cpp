// Independently reconstructed from public black-box audio. Research-only.
// Isolated two-HP cascade at44.1 kHz; downstream stages remain asleep.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
static float bits(uint32_t word){float x;std::memcpy(&x,&word,4);return x;}
struct HP {
    float b0=bits(0x38529c89),a1=bits(0x3ffd47f6),a2=bits(0x3f7a9d15);
    float stepB0,stepA1,stepA2;
    float x1[2]={},x2[2]={},y1[2]={},y2[2]={};
    int phase=0;bool awake=false;
    HP(uint32_t b,uint32_t a,float a2step):stepB0(bits(b)),stepA1(bits(a)),stepA2(a2step){}
    void process(const float* input,float* output){
        if(std::max(std::abs(input[0]),std::abs(input[1]))>0x1.4f8bp-17f)awake=true;
        for(int ch=0;ch<2;++ch){
            const float x=input[ch];
            if(!awake){output[ch]=x;continue;}
            float y=b0*x;
            y=std::fma(-2*b0,x1[ch],y);y=std::fma(b0,x2[ch],y);
            y=std::fma(-a1,y1[ch],y);y=std::fma(-a2,y2[ch],y);
            x2[ch]=x1[ch];x1[ch]=x;y2[ch]=y1[ch];y1[ch]=y;output[ch]=y;
        }
        if(awake&&phase<32){b0+=stepB0;a1+=stepA1;a2+=stepA2;++phase;}
    }
};
extern "C" void renderHPCascade(int count,const float* input,float* output){
    HP first(0x3cff7183,0xbdfe5e50,8806.f/16777216.f);
    HP second(0x3cff2c09,0xbdfe3b7e,7697.f/16777216.f);
    for(int n=0;n<count;++n){float middle[2];first.process(input+2*n,middle);second.process(middle,output+2*n);}
}
