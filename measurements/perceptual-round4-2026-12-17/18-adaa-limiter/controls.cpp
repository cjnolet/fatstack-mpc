#include "mpc_plugin.h"
#undef MPC_PLUGIN_ENTRY
#define MPC_PLUGIN_ENTRY(PluginClass)
#include "candidate.cpp"
#include <cstdio>
int main(){ Tables t; long n=0; double worst=0;
 for(double k:{0.,.5,.9,.999999,1.}){
  for(double x:{-10.,-1.,-.8,-.01,0.,.01,.8,1.,10.}){
   double a=t.limitADAA(x,x,k),b=t.analyticLimit(x,k);
   worst=std::max(worst,std::abs(a-b)); if(!std::isfinite(a)||std::abs(a)>ceiling+1e-8||std::abs(a-b)>1e-12)return 1; ++n;
  }
  double prev=0;
  for(int i=0;i<20001;++i){double x=-10.+i*.001;
   double y=t.limitADAA(x,prev,k), z=t.limitADAA(-x,-prev,k);
   if(!std::isfinite(y)||std::abs(y)>ceiling+1e-7||std::abs(y+z)>1e-10)return 2;
   prev=x;++n;
  }
 }
 for(int i=0;i<10000;++i){double x=.2+i*1e-7, prev=x-1e-7; double y=t.limitADAA(x,prev,.9); if(std::abs(y-.5*(x+prev))>1e-9)return 3;++n;}
 for(int i=0;i<10000;++i){double k=double(i)/9999.,x=1.2,prev=-.7;double y=t.limitADAA(x,prev,k); if(!std::isfinite(y)||std::abs(y)>ceiling+1e-7)return 4;++n;}
 std::printf("{\"passed\":true,\"checks\":%ld,\"constant_max_error\":%.17g}\n",n,worst);
}