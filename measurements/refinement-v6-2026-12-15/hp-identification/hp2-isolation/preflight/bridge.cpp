
#include "arithmetic.cpp"
extern "C" __attribute__((visibility("default")))
void hp1(int frames,const float* input,float* output,const double* coefficients,int cycles){
 State states[2];bool awake=false;
 constexpr double threshold=0x1.4f8bp-17;
 for(int cycle=0;cycle<cycles;++cycle)for(int offset=0;offset<frames;offset+=64){
  const int count=(frames-offset<64)?frames-offset:64;
  if(!awake)for(int n=0;n<count;++n)for(int channel=0;channel<2;++channel)
   if(std::abs(double(input[(offset+n)*2+channel]))>threshold)awake=true;
  for(int n=0;n<count;++n)for(int channel=0;channel<2;++channel){
   const double value=awake?step<1>(input[(offset+n)*2+channel],coefficients,states[channel]):input[(offset+n)*2+channel];
   if(cycle+1==cycles)output[(offset+n)*2+channel]=static_cast<float>(value);
  }
 }
}
