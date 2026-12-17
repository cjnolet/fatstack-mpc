
#include "mpc_plugin.h"
#undef MPC_PLUGIN_ENTRY
#define MPC_PLUGIN_ENTRY(X)
#include "model.cpp"
#include <vector>
#include <cstring>
static Fatstack* make(int mode){
#ifdef CANDIDATE
 return new Fatstack(mode==0);
#else
 return new Fatstack();
#endif
}
extern "C" int save(int mode,const float* values,int normalized,unsigned char* bytes){
 auto* p=make(mode); for(int i=0;i<4;++i){if(normalized)p->setNormalised(i,values[i]);else p->set(i,values[i]);}
 const auto& s=p->internalSaveState();int n=int(s.size());std::memcpy(bytes,s.data(),n);delete p;return n;
}
extern "C" int inspect(int mode,const unsigned char* bytes,int n,float* values){
 auto* p=make(mode);bool ok=p->internalLoadState(bytes,n);for(int i=0;i<4;++i){values[i]=p->get(i);values[i+4]=p->getNormalised(i);}delete p;return ok;
}
extern "C" int render(int mode,const unsigned char* bytes,int size,int count,const float* input,float* output,int events,const int* times,const float* norms,int block,double rate){
 auto* p=make(mode);if(!p->internalLoadState(bytes,size)){delete p;return 1;}
 mpc::ScopedDenormalsOff guard;p->prepare(rate,block);p->reset();
 std::vector<float> l(count),r(count),ol(count),orr(count);
 for(int i=0;i<count;++i){l[i]=input[2*i];r[i]=input[2*i+1];}
 int at=0,e=0;while(at<count){while(e<events&&times[e]==at){p->setNormalised(3,norms[e]);++e;}
 int end=std::min(count,at+block);if(e<events)end=std::min(end,times[e]);if(end<=at){delete p;return 2;}
 const float* in[]={l.data()+at,r.data()+at};float* out[]={ol.data()+at,orr.data()+at};mpc::ProcessContext c;c.inputs=in;c.outputs=out;c.numInputs=c.numOutputs=2;c.numFrames=end-at;c.sampleRate=rate;p->process(c);at=end;}
 for(int i=0;i<count;++i){output[2*i]=ol[i];output[2*i+1]=orr[i];}delete p;return 0;
}

extern "C" int resave(int mode,const unsigned char* bytes,int n,unsigned char* result){auto* p=make(mode);if(!p->internalLoadState(bytes,n)){delete p;return -1;}const auto& s=p->internalSaveState();int count=int(s.size());std::memcpy(result,s.data(),count);delete p;return count;}
extern "C" void metadata(int mode,float* range){auto* p=make(mode);range[0]=p->param(3).min;range[1]=p->param(3).max;delete p;}
