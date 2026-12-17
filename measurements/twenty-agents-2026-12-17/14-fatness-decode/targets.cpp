#include "mpc_plugin.h"
#include <cmath>
#include <iostream>
#include <iomanip>
int main(){
 auto p=mpc::floatParam("fatness","Fatness",0.f,100.f,0.f,"%",0);
 float requests[]={0x0.0p+0f,0x1.16872c0000000p-6f,0x1.22d0e60000000p-4f,0x1.6c8b440000000p-4f,0x1.1893740000000p-3f,0x1.624dd20000000p-3f,0x1.2c08320000000p-2f,0x1.6353f80000000p-2f,0x1.a4dd300000000p-2f,0x1.d3f7ce0000000p-2f,0x1.0000000000000p-1f,0x1.3ced920000000p-1f,0x1.7645a20000000p-1f,0x1.9604180000000p-1f,0x1.b9db220000000p-1f,0x1.c418940000000p-1f,0x1.dfbe760000000p-1f,0x1.0000000000000p+0f};
 std::cout<<std::setprecision(17);
 std::cout<<"host_float,plain_in,stored_normalized,decoded_percent,old_F,new_F,delta_F,old_makeup,new_makeup,delta_makeup,old_threshold,new_threshold,delta_threshold\n";
 for(float host:requests){
 float plain=std::fma(p.max-p.min,host,p.min);
 float n=p.toNormalised(plain), percent=p.toPlain(n);
 double oldF=std::clamp(double(percent)*.01,0.,1.);
 double newF=std::isfinite(n)?std::clamp(double(n),0.,1.):0.;
 float om=1.f+39.f*static_cast<float>(oldF),nm=1.f+39.f*static_cast<float>(newF);
 float ot=static_cast<float>(std::pow(10.0,(-34*oldF)/20));
 float nt=static_cast<float>(std::pow(10.0,(-34*newF)/20));
 std::cout<<host<<","<<plain<<","<<n<<","<<percent<<","<<oldF<<","<<newF<<","<<newF-oldF<<","<<om<<","<<nm<<","<<double(nm)-om<<","<<ot<<","<<nt<<","<<double(nt)-ot<<"\n";
 }
}