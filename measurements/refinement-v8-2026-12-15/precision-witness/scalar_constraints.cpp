#include "FastApproxMath.h"
#include <algorithm>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <cstring>
#include <limits>
#include <utility>
#include <vector>

namespace {
constexpr float baseMakeup=1.1219635009765625f;
constexpr float pre=1.011566162109375f;
constexpr float post=.9885520935058594f;
constexpr double combined=double(pre)*double(post);
using Interval=std::pair<uint32_t,uint32_t>;
float value(uint32_t bits){float x;std::memcpy(&x,&bits,4);return x;}
float baseline(int model,float x){
 float a=x*baseMakeup;
 if(model==1)return float(double(a)*combined);
 float b=a*pre;return b*post;
}
float compressed(int model,float x,float makeup,float reduction){
 float a=x*makeup;
 if(model==1){float b=a*reduction;return float(double(b)*combined);}
 if(model==2){float b=a*reduction;float c=b*pre;return c*post;}
 float b=a*pre;float c=b*post;return c*reduction;
}
template<class Function> uint32_t bound(uint32_t end,Function fn,float target,bool strict){
 uint32_t lo=0,hi=end;
 while(lo<hi){const uint32_t mid=lo+(hi-lo)/2;const float y=fn(value(mid));
  if(strict?y<=target:y<target)lo=mid+1;else hi=mid;}
 return lo;
}
template<class Function> bool preimage(uint32_t end,Function fn,float target,Interval& result){
 uint32_t lo=bound(end,fn,target,false),hi=bound(end,fn,target,true);
 if(lo>=hi||lo>=end)return false;
 result={lo,hi-1};return true;
}
std::vector<Interval> merged(std::vector<Interval> ranges){
 std::sort(ranges.begin(),ranges.end());std::vector<Interval> result;
 for(const auto& r:ranges){if(!result.empty()&&uint64_t(r.first)<=uint64_t(result.back().second)+1)
   result.back().second=std::max(result.back().second,r.second);else result.push_back(r);}
 return result;
}
}

// Return all admissible positive float reduction words in[0,1] for one witness.
// out: status(0complete/1too-many-latent-words), latent-X-word-count,
// range-count, then inclusive range endpoint pairs. Capacity is131uint32 words.
// Model0 uses an outward-conservative real-X/final-rounding interval; models1–3
// enumerate the COMPLETE monotone float-X baseline preimage, not a local fit.
extern "C" void single(int model,float observedBase,float observedCompressed,float makeup,uint32_t* out){
 out[0]=out[1]=out[2]=0;
 constexpr uint32_t reductionEnd=0x3f800001u;
 std::vector<Interval> ranges;
 if(model==0){
  const double xlo=(double(observedBase)+double(std::nextafter(observedBase,0.f)))*.5;
  const double xhi=(double(observedBase)+double(std::nextafter(observedBase,std::numeric_limits<float>::infinity())))*.5;
  const double ylo=(double(observedCompressed)+double(std::nextafter(observedCompressed,0.f)))*.5;
  const double yhi=(double(observedCompressed)+double(std::nextafter(observedCompressed,std::numeric_limits<float>::infinity())))*.5;
  // A fixed16-binary64-operation relative error budget per scalar path is tiny
  // versus a float ULP, but prevents a double product tie from causing a false
  // rejection of the final-rounding hypothesis. It is never fitted to audio.
  constexpr double u=0x1p-53,gamma=16*u/(1-16*u);
  const double lo=std::nextafter(((ylo*double(baseMakeup))/(xhi*double(makeup)))*((1-gamma)/(1+gamma)),-std::numeric_limits<double>::infinity());
  const double hi=std::nextafter(((yhi*double(baseMakeup))/(xlo*double(makeup)))*((1+gamma)/(1-gamma)),std::numeric_limits<double>::infinity());
  uint32_t a=0,b=reductionEnd;
  while(a<b){uint32_t m=a+(b-a)/2;if(double(value(m))<lo)a=m+1;else b=m;}
  const uint32_t first=a;a=0;b=reductionEnd;
  while(a<b){uint32_t m=a+(b-a)/2;if(double(value(m))<=hi)a=m+1;else b=m;}
  if(first<a&&first<reductionEnd)ranges.push_back({first,a-1});
  out[1]=0xffffffffu;
 }else{
  Interval latent;
  if(preimage(0x7f800000u,[&](float x){return baseline(model,x);},observedBase,latent)){
   const uint64_t count=uint64_t(latent.second)-latent.first+1;out[1]=uint32_t(count);
   if(count>64){out[0]=1;return;}
   for(uint32_t word=latent.first;;++word){
    Interval reduction;
    if(preimage(reductionEnd,[&](float r){return compressed(model,value(word),makeup,r);},observedCompressed,reduction))
     ranges.push_back(reduction);
    if(word==latent.second)break;
   }
  }
 }
 ranges=merged(ranges);
 if(ranges.size()>64){out[0]=1;return;}
 out[2]=uint32_t(ranges.size());
 for(size_t k=0;k<ranges.size();++k){out[3+2*k]=ranges[k].first;out[4+2*k]=ranges[k].second;}
}

extern "C" void makeups(size_t n,int event,float initial,float* gain,float* dbState){
 float state=1.f;
 for(size_t i=0;i<n;++i){const float fat=event>=0&&int(i)>=event?1.f:initial;
  const float target=std::fma(39.f,fat,1.f),next=std::fma(.99896240234375f,state-target,target);
  state=next==state?target:next;gain[i]=fatstackMath::decibels(state);dbState[i]=state;}
}

// Independent point check used by the read-back audit. This does not render or
// choose a gain. It confirms declared scalar orders at arbitrary supplied words.
extern "C" float evaluate(int model,int isBase,float x,float makeup,float reduction){
 if(isBase)return model==0?float(double(x)*double(baseMakeup)*combined):baseline(model,x);
 return model==0?float(double(x)*double(makeup)*double(reduction)*combined):compressed(model,x,makeup,reduction);
}
