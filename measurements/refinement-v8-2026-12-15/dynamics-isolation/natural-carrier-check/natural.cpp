
#include "../inverse-hp-instrument/generate.cpp"
extern "C" void natural(size_t n,int period,float amplitude,float* first,float* second) {
 HP a{word(0x3f7fc004u),word(0xbfffbffdu),word(0x3f7f8016u)};
 HP b{word(0x3f7fa00cu),word(0xbfff9ffcu),word(0x3f7f4039u)};
 for(size_t i=0;i<n;++i){
  const float input=i%size_t(period)<size_t(period/2)?amplitude:-amplitude;
  first[i]=a.process(input);second[i]=b.process(first[i]);
 }
}
