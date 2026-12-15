
#include "mpc_plugin.h"
#undef MPC_PLUGIN_ENTRY
#define MPC_PLUGIN_ENTRY(PluginClass)

struct TraceRow {uint64_t frame;int32_t tag;int32_t channel;double value;};
static std::vector<TraceRow> traceRows;
__attribute__((noinline)) static void point(uint64_t frame,int tag,int channel,double v){if(frame<26100)traceRows.push_back({frame,tag,channel,v});}

#include "Fatstack.cpp"
#include <fstream>
#include <iomanip>
#include <iostream>
template<class T> void read(std::ifstream& f,T& v){f.read(reinterpret_cast<char*>(&v),sizeof(v));}
int main(int argc,char**argv){
 if(argc!=3)return 2;
 std::ifstream f(argv[1],std::ios::binary);int count,block,eventCount;double rate;float initial[4];
 read(f,count);read(f,block);read(f,rate);for(auto&v:initial)read(f,v);read(f,eventCount);
 std::vector<int> eventFrames(eventCount);std::vector<std::array<float,4>> eventValues(eventCount);
 for(int i=0;i<eventCount;i++){read(f,eventFrames[i]);for(auto&v:eventValues[i])read(f,v);}
 std::vector<float> left(count),right(count),outLeft(count),outRight(count);
 for(int i=0;i<count;i++){read(f,left[i]);read(f,right[i]);}if(!f)return 3;
 mpc::ScopedDenormalsOff denormals;Fatstack dsp;
 auto set=[&](const float* v){for(int k=0;k<4;k++)dsp.set(k,dsp.param(k).toPlain(v[k]));};
 set(initial);dsp.prepare(rate,block);dsp.reset();
 for(int k=0;k<4;k++)std::cout<<k<<" "<<std::hexfloat<<initial[k]<<" "<<dsp.getNormalised(k)<<" "<<dsp.get(k)<<"\n";
 int offset=0,event=0;
 while(offset<count){
  while(event<eventCount&&eventFrames[event]==offset){set(eventValues[event].data());++event;}
  int end=offset+std::min(block,count-offset);if(event<eventCount)end=std::min(end,eventFrames[event]);
  if(end<=offset)return 4;
  const float* in[]={left.data()+offset,right.data()+offset};float* out[]={outLeft.data()+offset,outRight.data()+offset};
  mpc::ProcessContext context;context.inputs=in;context.outputs=out;context.numInputs=context.numOutputs=2;
  context.numFrames=end-offset;context.sampleRate=rate;dsp.process(context);offset=end;
 }
 std::ofstream o(argv[2],std::ios::binary);for(int i=0;i<count;i++){o.write(reinterpret_cast<char*>(&outLeft[i]),4);o.write(reinterpret_cast<char*>(&outRight[i]),4);}std::ofstream tr(std::string(argv[2])+".trace",std::ios::binary);tr.write(reinterpret_cast<char*>(traceRows.data()),traceRows.size()*sizeof(TraceRow));return !o;
}
