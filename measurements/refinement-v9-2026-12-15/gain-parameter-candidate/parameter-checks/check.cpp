#include "FloatGainMapping.h"
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <limits>
float word(uint32_t u){float v;std::memcpy(&v,&u,4);return v;}
uint32_t bits(float v){uint32_t u;std::memcpy(&u,&v,4);return u;}
int main(){
 uint64_t count=0,ordinary=0;
 for(uint32_t u=0;u<=0x3f800000u;++u){
  const float n=word(u),p=std::fma(72.f,n,-36.f);
  const float q=fatstackParameters::gainNormalised(p);
  if(bits(fatstackParameters::gainPlain(q))!=bits(p)){std::printf("FAIL word %u\n",u);return 1;}
  const float old=(p+36.f)/72.f;
  ordinary+=bits(std::fma(72.f,old,-36.f))!=bits(p);++count;
 }
 const float plains[]={-100,-36,-35.999996f,-24,-18,-12,-5,-1e-4f,-1e-7f,-1e-20f,-0.f,0.f,1e-20f,1e-7f,1e-4f,3,5,12,18,24,35.999996f,36,100};
 for(float p:plains){float q=fatstackParameters::gainNormalised(p);double error=std::abs(double(fatstackParameters::gainPlain(q))-std::clamp(double(p),-36.,36.));
  float n=std::clamp((p+36.f)/72.f,0.f,1.f);uint32_t center=bits(n);
  for(int d=-16;d<=16;++d){int64_t u=int64_t(center)+d;if(u<0||u>0x3f800000)continue;
   double other=std::abs(double(fatstackParameters::gainPlain(word(uint32_t(u))))-std::clamp(double(p),-36.,36.));if(other<error){std::puts("FAIL fallback");return 2;}}
 }
 for(float p:{std::numeric_limits<float>::infinity(),-std::numeric_limits<float>::infinity(),std::numeric_limits<float>::quiet_NaN()})if(fatstackParameters::gainNormalised(p)!=.5f)return 3;
 std::printf("{\"status\":\"PASS\",\"generated_image_words\":%llu,\"ordinary_inverse_misses\":%llu,\"nearest_fallback_controls\":23,\"nonfinite_controls\":3}\n",(unsigned long long)count,(unsigned long long)ordinary);
}
