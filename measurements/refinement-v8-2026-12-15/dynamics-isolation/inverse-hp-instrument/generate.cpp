#include <algorithm>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <cstring>
#include <limits>

// Owned reconstruction of the independently isolated 96 kHz HP pair.
// No reference plugin implementation or binary information is used.
static float word(uint32_t bits) { float x;std::memcpy(&x,&bits,4);return x; }
static uint32_t ordered(float x) {
 uint32_t bits;std::memcpy(&bits,&x,4);return bits&0x80000000u?~bits:bits+0x80000000u;
}
static uint64_t ulps(float a,float b) {
 const auto x=ordered(a),y=ordered(b);return x>y?uint64_t(x)-y:uint64_t(y)-x;
}
struct HP {
 float b0,a1,a2,x1=0,x2=0,y1=0,y2=0;
 float process(float x) {
  float y=b0*x;
  y=std::fma(-2.f*b0,x1,y);
  y=std::fma(b0,x2,y);
  y=std::fma(-a1,y1,y);
  y=std::fma(-a2,y2,y);
  x2=x1;x1=x;y2=y1;y1=y;return y;
 }
 double remainder() const {
  return double(-2.f*b0)*x1+double(b0)*x2-double(a1)*y1-double(a2)*y2;
 }
};

extern "C" int generate(size_t n,int profile,float amplitude,float* input,float* output,double* stats) {
 HP a{word(0x3f7fc004u),word(0xbfffbffdu),word(0x3f7f8016u)};
 HP b{word(0x3f7fa00cu),word(0xbfff9ffcu),word(0x3f7f4039u)};
 constexpr size_t prefix=8192,up=96000,down=120000;
 size_t evaluations=0,exact=0,largestOffset=0;uint64_t worstUlp=0;double peak=0;
 for(size_t i=0;i<n;++i){
  float target=(i&1)?-amplitude:amplitude;
  if(profile&&i>=up)target*=i<down?2.f:.5f;
  float chosen=target;
  if(i>=prefix){
   const double wantedFirst=(double(target)-b.remainder())/double(b.b0);
   const float center=float((wantedFirst-a.remainder())/double(a.b0));
   auto evaluate=[&](float x){HP aa=a,bb=b;++evaluations;return bb.process(aa.process(x));};
   uint64_t best=ulps(evaluate(center),target);chosen=center;
   float lower=center,upper=center;
   for(size_t offset=1;offset<=128&&best!=0;++offset){
    lower=std::nextafter(lower,-std::numeric_limits<float>::infinity());
    upper=std::nextafter(upper,std::numeric_limits<float>::infinity());
    for(float candidate:{lower,upper}){
     const uint64_t error=ulps(evaluate(candidate),target);
     if(error<best){best=error;chosen=candidate;largestOffset=std::max(largestOffset,offset);}
     if(best==0)break;
    }
   }
  }
  const float actual=b.process(a.process(chosen));input[i]=chosen;output[i]=actual;
  peak=std::max(peak,std::abs(double(chosen)));
  if(i>=prefix){const auto error=ulps(actual,target);worstUlp=std::max(worstUlp,error);exact+=error==0;}
 }
 stats[0]=peak;stats[1]=double(worstUlp);stats[2]=double(exact);stats[3]=double(evaluations);
 stats[4]=double(largestOffset);stats[5]=double(n-prefix);stats[6]=prefix;
 return 0;
}
