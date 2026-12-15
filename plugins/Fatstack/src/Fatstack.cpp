#include "mpc_plugin.h"
#include <cmath>
#include <algorithm>
class Fatstack : public mpc::Plugin {
public:
 static mpc::PluginInfo makeInfo() {
  mpc::PluginInfo i; i.name="FATSTACK"; i.vendor="Corey Nolet";
  i.uniqueId=MPC_FOURCC('C','n','F','s'); i.version=100;
  i.isInstrument=false; i.numInputs=2; i.numOutputs=2; i.tailSamples=0; return i;
 }
 Fatstack():mpc::Plugin(makeInfo()) {
  using namespace mpc;
  addParam(floatParam("output","Output",-24.f,6.f,0.f,"dB",1));
  addParam(floatParam("fatness","Fatness",0.f,100.f,0.f,"%",0));
  addParam(floatParam("color","Color",0.f,100.f,50.f,"%",0));
  addParam(floatParam("gain","Gain",-24.f,24.f,0.f,"dB",1));
  addProgram("Init",{0,0,50,0});
  addProgram("House Bass",{-3,55,35,0});
  addProgram("Drum Bus",{-3,35,55,0});
  addProgram("Supersaw",{-4,50,65,0});
  addProgram("Festival Drop",{-5,80,65,0});
  addProgram("Warm Vocals",{-2,20,35,0});
  addProgram("Master Glue",{-1,12,50,0});
 }
 void prepare(double sr,int) override {
  sr=std::max(8000.0,sr);
  smooth=1-std::exp(-1/(.015*sr)); attack=1-std::exp(-1/(.003*sr));
  release=1-std::exp(-1/(.065*sr)); tone=1-std::exp(-6.283185307*1800/sr);
  // Windowed sinc anti-alias filter at 4x sample rate.
  double sum=0; for(int j=0;j<33;++j){double t=j-16; double v=t==0?.22:std::sin(3.141592653589793*.22*t)/(3.141592653589793*t); taps[j]=v*(.42-.5*std::cos(6.283185307*j/32)+.08*std::cos(12.566370614*j/32)); sum+=taps[j];} for(float& v:taps)v/=sum;
  reset();
 }
 void reset() override {
  env=0; low[0]=low[1]=0;
  for(int k=0;k<2;++k){prev[k]=0; for(int j=0;j<33;++j) history[k][j]=0;}
  cursor=0;
  fat=get(1)*.01f; color=get(2)*.01f; gain=db(get(3)); output=db(get(0));
 }
 void process(mpc::ProcessContext& c) override {
  if(c.numInputs<1 || c.numOutputs<1) return;
  const float tf=get(1)*.01f,tc=get(2)*.01f,tg=db(get(3)),to=db(get(0));
  for(int n=0;n<c.numFrames;++n) {
   fat+=smooth*(tf-fat); color+=smooth*(tc-color);
   gain+=smooth*(tg-gain); output+=smooth*(to-output);
   float x[2]={c.inputs[0][n]*gain,c.inputs[c.numInputs>1?1:0][n]*gain};
   float peak=std::max(std::abs(x[0]),std::abs(x[1]));
   env+=(peak>env?attack:release)*(peak-env);
   float threshold=1.f-.85f*fat;
   float comp=1.f/(1.f+fat*3.f*std::max(0.f,env-threshold));
   float drive=1.f+12.f*fat*fat;
   for(int k=0;k<2;++k) {
    low[k]+=tone*(x[k]-low[k]);
    float z=(x[k]+fat*(color-.5f)*1.6f*(x[k]-low[k]))*comp*drive;
    for(int p=0;p<4;++p){float u=prev[k]+(z-prev[k])*(p+1)*.25f; history[k][(cursor+p)%33]=u/(1.f+std::abs(u));}
    prev[k]=z; float wet=0; for(int j=0;j<33;++j) wet+=taps[j]*history[k][(cursor+3-j+33)%33];
    float y=(x[k]+fat*(wet-x[k]))*output;
    if(k<c.numOutputs) c.outputs[k][n]=y;
   }
   cursor=(cursor+4)%33;
  }
 }
private:
 static float db(float x){return std::pow(10.f,x*.05f);}
 float prev[2]={},history[2][33]={},taps[33]={}; int cursor=0;
 float env=0,low[2]={},fat=0,color=.5f,gain=1,output=1;
 float smooth=.001f,attack=.01f,release=.001f,tone=.2f;
};
MPC_PLUGIN_ENTRY(Fatstack)
