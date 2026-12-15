#pragma once
#include <cmath>
#include <algorithm>
class FatstackDSP {
public:
 void prepare(double sr, float f, float c, float g, float o) {
  sr=std::max(8000.0,sr); sampleRate=sr;
  smooth=1-std::exp(-1/(.015*sr)); attack=1-std::exp(-1/(.003*sr));
  release=1-std::exp(-1/(.065*sr)); tone=1-std::exp(-6.283185307*1800/sr);
  // Windowed sinc anti-alias filter at 4x sample rate.
  double sum=0; for(int j=0;j<33;++j){double t=j-16; double v=t==0?.22:std::sin(3.141592653589793*.22*t)/(3.141592653589793*t); taps[j]=v*(.42-.5*std::cos(6.283185307*j/32)+.08*std::cos(12.566370614*j/32)); sum+=taps[j];} for(float& v:taps)v/=sum;
  double sum2=0; for(int j=0;j<33;++j){double t=j-16; double v=t==0?.44:std::sin(3.141592653589793*.44*t)/(3.141592653589793*t); taps2[j]=v*(.42-.5*std::cos(6.283185307*j/32)+.08*std::cos(12.566370614*j/32));sum2+=taps2[j];} for(float& v:taps2)v/=sum2;
  reset(f,c,g,o);
 }
 void reset(float f,float c,float g,float o) {
  env=0; low[0]=low[1]=0;
  for(int k=0;k<2;++k){prev[k]=0; for(int j=0;j<33;++j) history[k][j]=0;}
  cursor=0; mix=1; for(int k=0;k<2;++k){powerIn[k]=powerWet[k]=0; compensation[k]=1;}
  fat=f*.01f; color=c*.01f; gain=db(g); output=db(o);
 }
 void process(const float* const* inputs, float* const* outputs, int ni,int no,int frames,float f,float col,float g,float o,float mixPercent=100.f,bool autoGain=false,int quality=2) {
  if(ni<1 || no<1) return;
  const float tf=f*.01f,tc=col*.01f,tg=db(g),to=db(o);
  const int factor=quality<=0?1:quality==1?2:4;
  if(factor!=lastFactor){for(int k=0;k<2;++k){for(float& v:history[k])v=0;prev[k]=0;}cursor=0;lastFactor=factor;}
  for(int k=0;k<4;++k) peaks[k]*=std::pow(0.001f,frames/(float)(sampleRate*0.8));
  for(int n=0;n<frames;++n) {
   mix+=smooth*(std::clamp(mixPercent*.01f,0.f,1.f)-mix);
   fat+=smooth*(tf-fat); color+=smooth*(tc-color);
   gain+=smooth*(tg-gain); output+=smooth*(to-output);
   float x[2]={inputs[0][n]*gain,inputs[ni>1?1:0][n]*gain};
   float peak=std::max(std::abs(x[0]),std::abs(x[1]));
   env+=(peak>env?attack:release)*(peak-env);
   float threshold=1.f-.85f*fat;
   float comp=1.f/(1.f+fat*3.f*std::max(0.f,env-threshold));
   float drive=1.f+12.f*fat*fat;
   for(int k=0;k<2;++k) {
    low[k]+=tone*(x[k]-low[k]);
    float z=(x[k]+fat*(color-.5f)*1.6f*(x[k]-low[k]))*comp*drive;
    float wet=0;
    for(int p=0;p<factor;++p){float u=prev[k]+(z-prev[k])*(p+1)/factor; history[k][(cursor+p)%33]=u/(1.f+std::abs(u));}
    prev[k]=z;
    if(factor==1) wet=history[k][cursor];
    else for(int j=0;j<33;++j) wet+=(factor==2?taps2[j]:taps[j])*history[k][(cursor+factor-1-j+33)%33];
    float dry=inputs[ni>1?k:0][n];
    float processed=x[k]+fat*(wet-x[k]);
    powerIn[k]+=release*(x[k]*x[k]-powerIn[k]);
    powerWet[k]+=release*(processed*processed-powerWet[k]);
    float target=autoGain?std::clamp(std::sqrt((powerIn[k]+1e-6f)/(powerWet[k]+1e-6f)),.25f,4.f):1.f;
    compensation[k]+=smooth*(target-compensation[k]);
    float y=(dry+mix*(processed*compensation[k]-dry))*output;
    peaks[k]=std::max(peaks[k],std::abs(dry)); peaks[k+2]=std::max(peaks[k+2],std::abs(y));
    if(k<no) outputs[k][n]=y;
   }
   cursor=(cursor+factor)%33;
  }
 }
 float peaks[4]={};
private:
 float taps2[33]={}; int lastFactor=4;
 double sampleRate=44100.;
 float mix=1,powerIn[2]={},powerWet[2]={},compensation[2]={1,1};
 static float db(float x){return std::pow(10.f,x*.05f);}
 float prev[2]={},history[2][33]={},taps[33]={}; int cursor=0;
 float env=0,low[2]={},fat=0,color=.5f,gain=1,output=1;
 float smooth=.001f,attack=.01f,release=.001f,tone=.2f;
};
