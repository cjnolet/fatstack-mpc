
#include "FastApproxMath.h"
#include <algorithm>
#include <cmath>
#include <cstddef>
extern "C" void trace(size_t n,int block,int event,float initial,const double* baseline,double* result) {
 float makeupState=1.f,thresholdState=1.f,fat=initial;
 constexpr float decay=.99896240234375f;
 constexpr double P=1.011566162109375*.9885520935058594;
 constexpr double attack=.00839442,release=.0006889700889587402;
 double envelope=0,previous=1,held32=1,held64=1,heldHost=1;
 size_t nextHost=0;
 for(size_t i=0;i<n;++i) {
  if(int(i)==event){fat=1.f;nextHost=i;}
  const float targetMakeup=std::fma(39.f,fat,1.f);
  const float targetThreshold=float(std::pow(10.,-34.*double(fat)/20.));
  float next=std::fma(decay,makeupState-targetMakeup,targetMakeup);
  makeupState=next==makeupState?targetMakeup:next;
  next=std::fma(decay,thresholdState-targetThreshold,targetThreshold);
  thresholdState=next==thresholdState?targetThreshold:next;
  const double makeup=double(fatstackMath::decibels(makeupState))/double(fatstackMath::decibels(1.f));
  if(i%32==0)held32=makeup;
  if(i%64==0)held64=makeup;
  if(i==nextHost){heldHost=makeup;nextHost=i+size_t(block);}
  const double level=std::max(std::abs(baseline[2*i]),std::abs(baseline[2*i+1]));
  envelope=std::fma(level>envelope?attack:release,level-envelope,envelope);
  const double ratio=envelope/(double(thresholdState)*(P*P));
  const double reduction=ratio>1?double(fatstackMath::pow(float(ratio),-.9f)):1.;
  double* row=result+7*i;
  row[0]=makeup;row[1]=previous;row[2]=held32;row[3]=held64;row[4]=heldHost;
  row[5]=thresholdState;row[6]=reduction;previous=makeup;
 }
}
