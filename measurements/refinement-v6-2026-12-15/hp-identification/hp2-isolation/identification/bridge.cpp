
#include "arithmetic.cpp"
extern "C" __attribute__((visibility("default")))
void cascade(int frames,const float* input,float* output,const double* coefficients,int cycles){
 State states[2][2];bool awake[2]={false,false};constexpr double threshold=0x1.4f8bp-17;
 for(int cycle=0;cycle<cycles;++cycle)for(int offset=0;offset<frames;offset+=64){
  const int count=(frames-offset<64)?frames-offset:64;float values[2][64];
  for(int n=0;n<count;++n)for(int channel=0;channel<2;++channel)values[channel][n]=input[(offset+n)*2+channel];
  for(int stage=0;stage<2;++stage){
   if(!awake[stage])for(int n=0;n<count;++n)for(int channel=0;channel<2;++channel)
    if(std::abs(double(values[channel][n]))>threshold)awake[stage]=true;
   if(awake[stage])for(int n=0;n<count;++n)for(int channel=0;channel<2;++channel)
    values[channel][n]=static_cast<float>(step<1>(values[channel][n],coefficients+stage*5,states[stage][channel]));
  }
  if(cycle+1==cycles)for(int n=0;n<count;++n)for(int channel=0;channel<2;++channel)output[(offset+n)*2+channel]=values[channel][n];
 }
}
