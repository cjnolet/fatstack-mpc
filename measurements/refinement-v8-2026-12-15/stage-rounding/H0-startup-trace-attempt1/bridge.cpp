
#include "mpc_plugin.h"
#undef MPC_PLUGIN_ENTRY
#define MPC_PLUGIN_ENTRY(PluginClass)

struct TracePoint {double frame,tag,channel,value;};
static std::vector<TracePoint> tracePoints;
__attribute__((noinline)) static void point(uint64_t frame,int tag,int channel,double value) {
    if(frame>=400 && frame<=760)tracePoints.push_back({double(frame),double(tag),double(channel),value});
}

#include "model.cpp"
#include <vector>
static void setNormalized(Fatstack& dsp,const float* values){
 for(int k=0;k<4;k++)dsp.set(k,dsp.param(k).toPlain(values[k]));
}
extern "C" __attribute__((visibility("default"))) void render_schedule(
 int count,const float* input,float* output,const float* initial,int eventCount,
 const int* eventFrames,const float* eventValues,int block,double rate){
 tracePoints.clear();
 mpc::ScopedDenormalsOff denormals;
 Fatstack dsp;setNormalized(dsp,initial);dsp.prepare(rate,block);dsp.reset();
 std::vector<float> left(count),right(count),outLeft(count),outRight(count);
 for(int i=0;i<count;i++){left[i]=input[i*2];right[i]=input[i*2+1];}
 int offset=0,event=0;
 while(offset<count){
  while(event<eventCount && eventFrames[event]==offset){setNormalized(dsp,eventValues+event*4);++event;}
  int end=offset+std::min(block,count-offset);
  if(event<eventCount)end=std::min(end,eventFrames[event]);
  if(end<=offset)return;
  const float* in[]={left.data()+offset,right.data()+offset};float* out[]={outLeft.data()+offset,outRight.data()+offset};
  mpc::ProcessContext context;context.inputs=in;context.outputs=out;context.numInputs=context.numOutputs=2;
  context.numFrames=end-offset;context.sampleRate=rate;dsp.process(context);offset=end;
 }
 for(int i=0;i<count;i++){output[i*2]=outLeft[i];output[i*2+1]=outRight[i];}
}

extern "C" __attribute__((visibility("default"))) size_t trace_count(){return tracePoints.size();}
extern "C" __attribute__((visibility("default"))) void trace_copy(double* target){
 for(size_t n=0;n<tracePoints.size();++n){const auto& p=tracePoints[n];target[n*4]=p.frame;target[n*4+1]=p.tag;target[n*4+2]=p.channel;target[n*4+3]=p.value;}
}
