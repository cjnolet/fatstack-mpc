#include "mpc_plugin.h"
#include "FatstackDSP.h"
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
  addParam(floatParam("mix","Mix",0.f,100.f,100.f,"%",0));
  addParam(boolParam("auto_gain","Auto Gain",false));
  for(const char* id: {"in_l","in_r","out_l","out_r"}) addParam(floatParam(id,id,-60.f,0.f,-60.f,"dB",1));
  addParam(choiceParam("oversampling","Oversampling",{"1x","2x","4x"},2));
  addProgram("Init",{0,0,50,0,100,0,-60,-60,-60,-60,2});
  addProgram("House Bass",{-3,55,35,0,100,0,-60,-60,-60,-60,2});
  addProgram("Drum Bus",{-3,35,55,0,100,0,-60,-60,-60,-60,2});
  addProgram("Supersaw",{-4,50,65,0,100,0,-60,-60,-60,-60,2});
  addProgram("Festival Drop",{-5,80,65,0,100,0,-60,-60,-60,-60,2});
  addProgram("Warm Vocals",{-2,20,35,0,100,0,-60,-60,-60,-60,2});
  addProgram("Master Glue",{-1,12,50,0,100,0,-60,-60,-60,-60,2});
 }
 void prepare(double sr,int) override { dsp.prepare(sr,get(1),get(2),get(3),get(0)); }
 void reset() override { dsp.reset(get(1),get(2),get(3),get(0)); }
 void process(mpc::ProcessContext& c) override {
  if(c.numInputs<1 || c.numOutputs<1) return;
  const float* in[2]={c.inputs[0],c.inputs[c.numInputs>1?1:0]};
  float* out[2]={c.outputs[0],c.outputs[c.numOutputs>1?1:0]};
  dsp.process(in,out,c.numInputs,c.numOutputs,c.numFrames,get(1),get(2),get(3),get(0),get(4),getBool(5),getInt(10));
  for(int k=0;k<4;++k) set(6+k,std::clamp(20.f*std::log10(std::max(1e-3f,dsp.peaks[k])),-60.f,0.f));
 }
private:
 FatstackDSP dsp;
};
MPC_PLUGIN_ENTRY(Fatstack)
