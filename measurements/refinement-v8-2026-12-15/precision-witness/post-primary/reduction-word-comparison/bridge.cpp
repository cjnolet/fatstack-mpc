
#include "mpc_plugin.h"
#undef MPC_PLUGIN_ENTRY
#define MPC_PLUGIN_ENTRY(PluginClass)
static float* traceReduction=nullptr;
static double* traceEnvelope=nullptr;
static double* traceLevel=nullptr;
static float* traceThreshold=nullptr;
static int traceIndex=0,traceCapacity=0;
#include "model-traced.cpp"
#include <vector>
extern "C" int render_trace(int count,const float* input,float* output,float initialFat,int event,
                            float* reduction,double* envelope,double* level,float* threshold){
 mpc::ScopedDenormalsOff denormals;
 Fatstack dsp;dsp.set(0,0.f);dsp.set(1,initialFat*100.f);dsp.set(2,0.f);dsp.set(3,0.f);
 dsp.prepare(96000,64);dsp.reset();
 std::vector<float> left(count),right(count),outLeft(count),outRight(count);
 for(int i=0;i<count;++i){left[i]=input[2*i];right[i]=input[2*i+1];}
 traceReduction=reduction;traceEnvelope=envelope;traceLevel=level;traceThreshold=threshold;
 traceIndex=0;traceCapacity=count;
 for(int offset=0;offset<count;){
  if(offset==event)dsp.set(1,100.f);
  int end=offset+std::min(64,count-offset);if(event>offset)end=std::min(end,event);
  const float* in[]={left.data()+offset,right.data()+offset};float* out[]={outLeft.data()+offset,outRight.data()+offset};
  mpc::ProcessContext context;context.inputs=in;context.outputs=out;context.numInputs=context.numOutputs=2;
  context.numFrames=end-offset;context.sampleRate=96000;dsp.process(context);offset=end;
 }
 traceReduction=nullptr;
 for(int i=0;i<count;++i){output[2*i]=outLeft[i];output[2*i+1]=outRight[i];}
 return traceIndex;
}
