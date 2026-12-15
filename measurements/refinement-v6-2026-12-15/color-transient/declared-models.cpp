
#include "FastApproxMath.h"
#include <cmath>
#include <algorithm>
float smooth(float s,float t,float d){float n=std::fma(d,s-t,t);return n==s?t:n;}
float frequency(float c){return c<=0?40.f:40.f+6680.f*fatstackMath::pow(c,3.219f);}
double coeff(double fs,double freq,double gain,double ampOverride=0){
 double w=6.283185307179586476925286766559*std::min(freq,fs*.45)/fs;
 double a=ampOverride>0?ampOverride:std::pow(10.,gain/40.);
 double alpha=std::sin(w)*std::sinh(std::log(2.)*.5*1.893*w/std::sin(w));
 return (1+alpha*a)/(1+alpha/a);
}
extern "C" void curve(int count,double rate,int change,float before,float after,int mode,double*out){
 float d=rate==48000?.997920989990234375f:.99896240234375f;
 float f=40,g=0,c=0,amp=1,b0=1;double start=1,end=1;
 for(int n=0;n<count;++n){
  float raw=n<change?before:after;
  f=smooth(f,frequency(raw),d);g=smooth(g,8.f*raw,d);c=smooth(c,raw,d);
  amp=smooth(amp,float(std::pow(10.,(8.f*raw)/40.)),d);
  b0=smooth(b0,float(coeff(rate,frequency(raw),8.f*raw)),d);
  double next=mode==0?coeff(rate,f,g):mode==1?coeff(rate,frequency(c),8.f*c):mode==2?coeff(rate,f,g,amp):b0;
  if((n&31)==0){start=end;end=next;}
  if(n==0)start=end=next;
  out[n]=start+(end-start)*(double(n&31)/32.);
 }
}
