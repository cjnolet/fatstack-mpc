
#include "mpc_plugin.h"
#undef MPC_PLUGIN_ENTRY
#define MPC_PLUGIN_ENTRY(PluginClass)
#include "model.cpp"
#include <vector>
static void setNormalized(Fatstack& dsp,const float* values){
 for(int k=0;k<4;k++)dsp.set(k,dsp.param(k).toPlain(values[k]));
}
extern "C" __attribute__((visibility("default"))) void render_schedule(
 int count,const float* input,float* output,const float* initial,int eventCount,
 const int* eventFrames,const float* eventValues,int block,double rate){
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

extern "C" __attribute__((visibility("default"))) void trace_static(const float* input,int frames,float color,float* output,double* trace) {
 mpc::ScopedDenormalsOff denormals;
 Fatstack dsp;float initial[4]={.8f,0.f,color,.5f};
 auto set=[&](){for(int k=0;k<4;++k)dsp.set(k,dsp.param(k).toPlain(initial[k]));};
 set();dsp.prepare(96000.,128);dsp.reset();
 std::vector<float> l(frames),r(frames),ol(frames),orr(frames);
 for(int n=0;n<frames;++n){l[n]=input[n*2];r[n]=input[n*2+1];}
 int next=0;const int points[4]={576000,1344000,2304000,2328000};
 for(int offset=0;offset<frames;) {
  if(offset>0 && offset<=384000 && offset%48000==0)set();
  int count=std::min(128,frames-offset);
  const float* in[]={l.data()+offset,r.data()+offset};float* out[]={ol.data()+offset,orr.data()+offset};
  mpc::ProcessContext c;c.inputs=in;c.outputs=out;c.numInputs=c.numOutputs=2;c.numFrames=count;c.sampleRate=96000.;dsp.process(c);offset+=count;
  if(next<4 && offset==points[next]) {
   double* t=trace+next*19;t[0]=offset;t[1]=dsp.colorFrequencyState;t[2]=dsp.colorGainState;
#ifdef OLD_RAMP
   const auto held=dsp.measuredColour.current;const auto target=MeasuredColourRamp::calculate(96000.,dsp.colorFrequencyState,dsp.colorGainState);
   for(int k=0;k<5;++k){t[3+k]=held[k];t[8+k]=target[k];}
#else
   auto held=dsp.colorEnd;auto target=colorFilter(96000.,dsp.colorFrequencyState,dsp.colorGainState);
   const double h[]={held.b0,held.b1,held.b2,held.a1,held.a2};const double q[]={target.b0,target.b1,target.b2,target.a1,target.a2};
   for(int k=0;k<5;++k){t[3+k]=h[k];t[8+k]=q[k];}
#endif
   const auto used=dsp.filters[0][2].c;const double u[]={used.b0,used.b1,used.b2,used.a1,used.a2};
   for(int k=0;k<5;++k)t[13+k]=u[k];t[18]=dsp.frameCount;++next;
  }
 }
 for(int n=0;n<frames;++n){output[n*2]=ol[n];output[n*2+1]=orr[n];}
}
