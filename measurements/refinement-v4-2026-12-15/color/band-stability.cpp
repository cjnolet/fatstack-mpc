
#include "ColorCoefficientCandidate.h"
#include <cmath>
extern "C" int check(double rate,float before,float after,double*out){
 fatstackResearch::ColorCoefficientCandidate c;float fs=40,gs=0;
 float decay=std::exp(-1./(.01*rate));
 if(rate==44100)decay=.99773406982421875f;
 if(rate==48000)decay=.997920989990234375f;
 if(rate==96000)decay=.99896240234375f;
 const size_t count=size_t(rate*.4),event=size_t(rate*.1);
 out[0]=out[1]=out[2]=1e300;
 for(size_t n=0;n<count;n++){
  float raw=n<event?before:after,ft=c.frequency(raw),gt=8.f*raw,old=fs;
  fs=std::fma(decay,fs-ft,ft);if(fs==old)fs=ft;
  old=gs;gs=std::fma(decay,gs-gt,gt);if(gs==old)gs=gt;
  c.beginSample(rate,fs,gs,raw,n,n==0);
  const auto&v=c.coefficients();
  const double dc=1.+double(v[3])+double(v[4]);
  const double ny=1.-double(v[3])+double(v[4]);
  const double margin=1.-std::abs(double(v[4]));
  out[0]=std::min(out[0],dc);out[1]=std::min(out[1],ny);out[2]=std::min(out[2],margin);
  if(!(dc>0 && ny>0 && margin>0)){
   out[3]=double(n+1);out[4]=fs;out[5]=gs;
   for(int k=0;k<5;k++)out[6+k]=v[k];return 1;
  }
  c.endSample();
 }
 out[3]=double(count);return 0;
}
