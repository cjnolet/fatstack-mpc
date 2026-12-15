
#include "FastApproxMath.h"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstddef>
using D=std::array<double,5>;
using F=std::array<float,5>;
float smooth(float s,float t,float d){float n=std::fma(d,s-t,t);return n==s?t:n;}
float frequency(float c){return c<=0?40.f:40.f+6680.f*fatstackMath::pow(c,3.219f);}
D target(double rate,float fs,float gs,int amp,int norm){
 const double wd=6.283185307179586476925286766559*std::min(double(fs),rate*.45)/rate;
 if(amp<0){
  const double s=std::sin(wd),c=std::cos(wd),A=std::pow(10.,double(gs)/40.);
  const double a=s*std::sinh(std::log(2.)/2.*1.893*wd/s),scale=1./(1.+a/A);
  return {(1.+a*A)*scale,-2.*c*scale,(1.-a*A)*scale,-2.*c*scale,(1.-a/A)*scale};
 }
 if(gs==0)return {1,0,0,0,0};
 float A=float(std::pow(10.,double(gs)/40.));
 if(amp==1)A=std::pow(10.f,gs*.025f);
 if(amp==2)A=std::pow(10.f,gs/40.f);
 if(amp==3)A=std::sqrt(fatstackMath::decibels(gs));
 const float w=float(wd),s=std::sin(w),c=std::cos(w);
 const float alpha=s*std::sinh(float(std::log(2.))*.5f*1.893f*w/s),divisor=1.f+alpha/A,scale=1.f/divisor;
 F raw={1.f+alpha*A,-2.f*c,1.f-alpha*A,-2.f*c,1.f-alpha/A};D out;
 for(size_t k=0;k<5;k++)out[k]=norm?raw[k]/divisor:raw[k]*scale;
 return out;
}
extern "C" void run(size_t n,const double*input,double*output,double rate,float before,size_t event,
 int amp,int norm,double*final,double*stability){
 float decay=std::exp(-1./(.01*rate));
 if(rate==44100)decay=.99773406982421875f;
 if(rate==48000)decay=.997920989990234375f;
 if(rate==96000)decay=.99896240234375f;
 float fs=40,gs=0,previous=before;
 F currentF={1,0,0,0,0},targetF=currentF,delta={0};D start={1,0,0,0,0},end=start,current=start;
 double memory[2][4]={{0}};
 stability[0]=stability[1]=stability[2]=1e300;stability[3]=-1;stability[4]=stability[5]=0;
 for(size_t i=0;i<n;i++){
  float color=i<event?before:.04f;
  fs=smooth(fs,frequency(color),decay);gs=smooth(gs,8.f*color,decay);
  size_t phase=i&31u;
  if(phase==0){
   start=end;end=target(rate,fs,gs,amp,norm);
   for(size_t k=0;k<5;k++){targetF[k]=float(end[k]);delta[k]=(targetF[k]-currentF[k])*(1.f/32.f);}
  }
  if(i==0 || (amp>=0 && previous==0 && color!=0)){
   start=end=target(rate,fs,gs,amp,norm);
   for(size_t k=0;k<5;k++){targetF[k]=currentF[k]=float(end[k]);delta[k]=0;}
  }
  for(size_t k=0;k<5;k++)current[k]=amp<0?start[k]+double(phase)/32.*(end[k]-start[k]):currentF[k];
  double dc=1.+current[3]+current[4],ny=1.-current[3]+current[4],radiusMargin=1.-std::abs(current[4]);
  stability[0]=std::min(stability[0],dc);stability[1]=std::min(stability[1],ny);stability[2]=std::min(stability[2],radiusMargin);
  if(stability[3]<0 && !(dc>0 && ny>0 && radiusMargin>0)){
   stability[3]=double(i);stability[4]=current[3];stability[5]=current[4];
  }
  if(input && output)for(size_t ch=0;ch<2;ch++){
   const double x=input[2*i+ch];auto&s=memory[ch];
   const double y=current[0]*x+current[1]*s[0]+current[2]*s[1]-current[3]*s[2]-current[4]*s[3];
   s[1]=s[0];s[0]=x;s[3]=s[2];s[2]=y;output[2*i+ch]=y;
  }
  for(size_t k=0;k<5;k++)currentF[k]+=delta[k];
  previous=color;
 }
 for(size_t k=0;k<5;k++)final[k]=current[k];final[5]=fs;final[6]=gs;
}
