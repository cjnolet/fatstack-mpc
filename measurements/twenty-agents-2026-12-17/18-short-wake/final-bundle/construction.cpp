
#include "mpc_plugin.h"
#undef MPC_PLUGIN_ENTRY
#define MPC_PLUGIN_ENTRY(PluginClass)
#include "candidate.cpp"
#include <cstdio>
#include <random>
float literal(float s,float t,float d,uint64_t n){for(uint64_t i=0;i<n;++i){s=smoothFloat(s,t,d);if(std::memcmp(&s,&t,4)==0)break;}return s;}
bool same(float a,float b){return std::memcmp(&a,&b,4)==0;}
int main(){std::mt19937 gen(202612171819);uint64_t checked=0;
const double rates[]={8000,44100,48000,96000,176400,192000,352800,384000,768000,1536000,3072000};
for(int i=0;i<8000;++i){double rate=rates[i%11];float d=float(std::exp(-100./rate));if(rate==44100)d=.99773406982421875f;if(rate==48000)d=.997920989990234375f;if(rate==96000)d=.99896240234375f;
float g=float(48.*double(gen())/gen.max()-24),m=float(1.+39.*double(gen())/gen.max()),t=float(std::pow(10.,-34.*double(gen())/gen.max()/20.));if(i%17==0)g=-0.f;if(i%19==0)m=1.f;if(i%23==0)t=1.f;if(i%29==0)m=-0.f;
uint64_t n=gen()%uint64_t(rate);if(i%7==0)n=gen()%65;if(i%31==0)n=0;
const auto p=bundleReplay::partial(g,m,t,d,n);const auto got=bundleReplay::finish(g,m,t,d,n);const float a=literal(0,g,d,n),b=literal(1,m,d,n),c=literal(1,t,d,n);
if(!same(got.gain,a)||!same(got.makeup,b)||!same(got.threshold,c)){std::printf("FAIL bundle%d\n",i);return 1;}
const auto pair=replayPair(1,m,1,t,d,n);if(!same(pair.first,b)||!same(pair.second,c)){std::printf("FAIL pair%d\n",i);return 2;}
for(int j=0;j<4;++j){uint64_t cq=j==0?n:(j==1?n+33:(j==2?n/2:0));bool have=j!=3;const auto comp=replayCompShortWake(m,t,d,cq,n,have,p);if(!same(comp.first,literal(1,m,d,cq))||!same(comp.second,literal(1,t,d,cq))){std::printf("FAIL owncounter%d/%d\n",i,j);return 3;}++checked;}
}std::printf("PASS8000bundle+pair cases and%lluown-counter compositions including signedzero\n",(unsigned long long)checked);}
