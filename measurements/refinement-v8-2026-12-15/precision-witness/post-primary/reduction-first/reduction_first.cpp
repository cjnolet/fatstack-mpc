// Reuse the immutable primary monotone-preimage engine and public constants.
#include "../../scalar_constraints.cpp"

namespace {
float reductionFirst(float x,float makeup,float reduction){
 float a=x*reduction;
 float b=a*makeup;
 float c=b*pre;
 return c*post;
}
}

// Same complete domains/capacity as primary models1–3; only scalar order changes.
extern "C" void single_reduction_first(float observedBase,float observedCompressed,float makeup,uint32_t* out){
 out[0]=out[1]=out[2]=0;
 Interval latent;std::vector<Interval> ranges;
 if(preimage(0x7f800000u,[&](float x){return baseline(2,x);},observedBase,latent)){
  const uint64_t count=uint64_t(latent.second)-latent.first+1;out[1]=uint32_t(count);
  if(count>64){out[0]=1;return;}
  for(uint32_t word=latent.first;;++word){
   Interval reduction;
   if(preimage(0x3f800001u,[&](float r){return reductionFirst(value(word),makeup,r);},observedCompressed,reduction))
    ranges.push_back(reduction);
   if(word==latent.second)break;
  }
 }
 ranges=merged(ranges);
 if(ranges.size()>64){out[0]=1;return;}
 out[2]=uint32_t(ranges.size());
 for(size_t k=0;k<ranges.size();++k){out[3+2*k]=ranges[k].first;out[4+2*k]=ranges[k].second;}
}
