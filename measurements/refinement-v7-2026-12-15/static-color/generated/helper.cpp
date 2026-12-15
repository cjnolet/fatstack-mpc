
#include "mpc_plugin.h"
#undef MPC_PLUGIN_ENTRY
#define MPC_PLUGIN_ENTRY(PluginClass)
#include "model.cpp"
extern "C" void inspect(int rate,float colorNormalized,float gainNormalized,double*out){
 Fatstack dsp;dsp.set(2,dsp.param(2).toPlain(colorNormalized));dsp.set(3,dsp.param(3).toPlain(gainNormalized));
 const float normalized=dsp.getNormalised(2),plain=dsp.param(2).toPlain(normalized);
 const double color=double(plain)*.01;
 const float targetFrequency=static_cast<float>(colorFrequency(color)),targetGain=static_cast<float>(8*color);
 out[0]=colorNormalized;out[1]=normalized;out[2]=plain;out[3]=color;out[4]=static_cast<float>(color);
 out[5]=targetFrequency;out[6]=targetGain;out[7]=dsp.param(3).toPlain(dsp.getNormalised(3));
 const auto c=colorFilter(rate,targetFrequency,targetGain);
 out[8]=c.b0;out[9]=c.b1;out[10]=c.b2;out[11]=c.a1;out[12]=c.a2;
 const float decay=rate==44100?.99773406982421875f:rate==48000?.997920989990234375f:.99896240234375f;
 for(int history=0;history<2;++history){
  float f=history?static_cast<float>(colorFrequency(1)):40.f,g=history?8.f:0.f;
  int firstFrequency=-1,firstGain=-1,index=13+history*8;
  for(int frame=1;frame<=20*rate;++frame){
   f=smoothFloat(f,targetFrequency,decay);g=smoothFloat(g,targetGain,decay);
   if(firstFrequency<0&&f==targetFrequency)firstFrequency=frame;
   if(firstGain<0&&g==targetGain)firstGain=frame;
   if(frame==2*rate){out[index+2]=f;out[index+3]=g;}
   if(frame==10*rate){out[index+4]=f;out[index+5]=g;}
   if(frame==20*rate){out[index+6]=f;out[index+7]=g;}
  }
  out[index]=firstFrequency;out[index+1]=firstGain;
 }
}
