
#include "mpc_plugin.h"
#undef MPC_PLUGIN_ENTRY
#define MPC_PLUGIN_ENTRY(PluginClass)
#include "../H1.cpp"
#include <iostream>
#include <iomanip>
#include <limits>
#include <random>
#include <stdexcept>
#include <vector>

void require(bool pass, const char* message) { if (!pass) throw std::runtime_error(message); }
int main() {
 try {
  size_t scalarMultiplyChecks=0,scalarSaturationChecks=0,edgeScalarChecks=0;
  auto bits=[](float value){uint32_t result=0;std::memcpy(&result,&value,4);return result;};
  auto real=[](uint32_t value){float result=0;std::memcpy(&result,&value,4);return result;};
  auto multiplication=[&](float a,float b){
   volatile float observed=a*b;
   const float predicted=measuredAudioFloat(double(a)*double(b));
   require(std::isfinite(predicted),"Scalar saturation returned nonfinite result");
   if(std::isfinite(observed))require(bits(predicted)==bits(observed),"Scalar finite multiply rounding differs");
   else {require(predicted==std::copysign(std::numeric_limits<float>::max(),double(a)*double(b)),"Scalar overflow did not saturate");++scalarSaturationChecks;}
   ++scalarMultiplyChecks;
  };
  auto scalarBatch=[&](){
   const uint32_t words[]={0,0x80000000,1,0x80000001,0x007fffff,0x807fffff,0x00800000,0x80800000,
      0x00800001,0x3f7fffff,0x3f800000,0x3f800001,0xbf800000,0x7f7ffffe,0x7f7fffff,0xff7fffff};
   for(auto a:words)for(auto b:words)multiplication(real(a),real(b));
   std::mt19937 randomScalar(20261215);
   for(int i=0;i<100000;++i){
    const uint32_t wa=randomScalar(),wb=randomScalar();
    if((wa&0x7f800000u)==0x7f800000u || (wb&0x7f800000u)==0x7f800000u)continue;
    multiplication(real(wa),real(wb));
   }
   for(double value:{std::numeric_limits<double>::max(),-std::numeric_limits<double>::max(),
       double(std::numeric_limits<float>::max())*2.,-double(std::numeric_limits<float>::max())*2.}){
    require(measuredAudioFloat(value)==std::copysign(std::numeric_limits<float>::max(),value),"Finite scalar input failed saturation");++scalarSaturationChecks;
   }
  };
  scalarBatch();
  {mpc::ScopedDenormalsOff denormals;scalarBatch();}
  for(double rate:{8000.,44100.,48000.,96000.,192000.,384000.})for(int block:{0,1,63,64,65,127,128,129,1024}){
   Fatstack dsp;dsp.set(0,6);dsp.set(1,100);dsp.set(2,100);dsp.set(3,24);dsp.prepare(rate,1024);
   std::vector<float> left(block+2,.125f),right(block+2,-.25f),outLeft(block+2,12345.f),outRight(block+2,-12345.f);
   const float* inputs[]={left.data()+1,right.data()+1};float* outputs[]={outLeft.data()+1,outRight.data()+1};
   mpc::ProcessContext context;context.inputs=inputs;context.outputs=outputs;context.numInputs=context.numOutputs=2;context.numFrames=block;context.sampleRate=rate;
   for(int pass=0;pass<8;++pass){
    if(block){left[1]=pass==0?std::numeric_limits<float>::max():pass==1?-std::numeric_limits<float>::max():
      pass==2?std::numeric_limits<float>::quiet_NaN():pass==3?std::numeric_limits<float>::infinity():.125f;
      right[1]=pass==4?-std::numeric_limits<float>::infinity():-.25f;}
    dsp.process(context);
    require(outLeft.front()==12345.f&&outLeft.back()==12345.f&&outRight.front()==-12345.f&&outRight.back()==-12345.f,"Scalar edge buffer overrun");
    for(int i=0;i<block;++i){require(std::isfinite(outputs[0][i])&&std::isfinite(outputs[1][i]),"Nonfinite scalar edge audio");edgeScalarChecks+=2;}
   }
  }
  std::cerr<<"SCALAR_SAFETY {\"multiply_checks\":"<<scalarMultiplyChecks<<",\"saturation_checks\":"<<scalarSaturationChecks
    <<",\"edge_output_checks\":"<<edgeScalarChecks<<",\"default_and_denormals_off\":true,\"status\":\"PASS\"}\n";

  // Fixed float outputs catch compiler contraction/order changes in the
  // adapted math used for the measured makeup curve.
  const float dbInputs[] = {1.f, 10.75f, 20.5f, 30.25f, 40.f, .1f, -.1f};
  const float dbOutputs[] = {1.1219635009765625f, 3.447357177734375f,
                            10.592529296875f, 32.54541015625f, 99.9990234375f,
                            1.011566162109375f, .9885520935058594f};
  for (int i = 0; i < 7; ++i)
   require(fatstackMath::decibels(dbInputs[i]) == dbOutputs[i], "Fastapprox float operation order regression");
  const auto& t = Tables::shared();
  double dbError = 0, compError = 0, limitError = 0, colorLimitError = 0;
  auto testDb = [&](double d) {
   double expected = std::pow(10., d / 20), actual = t.decibels(d);
   require(std::isfinite(actual), "Nonfinite dB lookup");
   dbError = std::max(dbError, std::abs(actual / expected - 1));
  };
  auto testComp = [&](double x) {
   double expected = x <= 1 ? 1 : std::pow(x, -.9), actual = t.compression(x);
   require(std::isfinite(actual), "Nonfinite compression lookup");
   compError = std::max(compError, std::abs(actual / expected - 1));
  };
  for (int i = 0; i <= 200000; ++i) {
   testDb(-24 + 82. * i / 200000);
   testComp(std::exp(115. * i / 200000));
   double x = -2 + 4. * i / 200000, ax = std::abs(x);
   double expected = ax <= kneeStart ? x : std::copysign(kneeStart + kneeSpan * std::tanh((ax-kneeStart)/kneeSpan),x);
   limitError = std::max(limitError,std::abs(t.limit(x)-expected));
  }
  for (int e = 0; e < 150; ++e) {
   double v = std::exp2(e);
   for (double x : {v,std::nextafter(v,0.),std::nextafter(v,std::numeric_limits<double>::infinity())}) testComp(x);
  }
  for (int e = -4; e <= 10; ++e) {
   double v = e / .16609640474436812;
   for (double x : {v,std::nextafter(v,-100.),std::nextafter(v,100.)}) testDb(x);
  }
  for (double d : {-1e-300, -1e-30, -1e-16, -1e-15, 0., 1e-16}) testDb(d);
  for (double color : {0., .25, .5, .75, 1.}) for (int i=0; i<=20000; ++i) {
   const double x=-2+4.*i/20000, magnitude=std::abs(x);
   const double knee=double(float(.9f+.1f*float(color)));
   const double start=ceiling*knee, span=ceiling-start;
   const double expected=span==0 ? std::clamp(x,-ceiling,ceiling) : (magnitude<=start ? x : std::copysign(start+span*std::tanh((magnitude-start)/span),x));
   const double actual=t.limit(x,knee);
   require(std::isfinite(actual), "Nonfinite Color limiter output");
   colorLimitError=std::max(colorLimitError,std::abs(actual-expected));
  }
  require(colorLimitError<4e-8,"Color-dependent limiter lookup regression");
  require(dbError < 4e-9, "dB lookup accuracy regression");
  require(compError < 1.5e-8, "Compression lookup accuracy regression");
  require(limitError < 4e-8, "Limiter lookup accuracy regression");

  std::mt19937 random(20261214);
  std::normal_distribution<float> input(0,.3f);
  std::uniform_real_distribution<float> value(0,1);
  size_t frames = 0, checks = 0;
  double outputPeak = 0;
  for (double rate : {8000.,44100.,48000.,96000.,192000.,384000.,0.,-1.,std::numeric_limits<double>::quiet_NaN(),std::numeric_limits<double>::infinity(),-std::numeric_limits<double>::infinity()}) {
   for (int block : {1,17,32,128,157,512}) {
    Fatstack dsp; dsp.prepare(rate,512);
    std::vector<float> left(block),right(block),outLeft(block),outRight(block);
    const float* inputs[] = {left.data(),right.data()}; float* outputs[] = {outLeft.data(),outRight.data()};
    mpc::ProcessContext ctx;ctx.inputs=inputs;ctx.outputs=outputs;ctx.numInputs=ctx.numOutputs=2;ctx.numFrames=block;ctx.sampleRate=rate;
    for (int pass = 0; pass < 200; ++pass) {
     dsp.set(0,-24+30*value(random));dsp.set(1,100*value(random));dsp.set(2,100*value(random));dsp.set(3,-24+48*value(random));
     if(pass<50) {dsp.set(0,6);dsp.set(1,100);dsp.set(2,100);dsp.set(3,24);}
     else if(pass<100) {dsp.set(0,-24);dsp.set(1,0);dsp.set(2,0);dsp.set(3,-24);}
     for (int n=0;n<block;++n) {left[n]=input(random);right[n]=input(random);}
     if (pass==10) left[0]=std::numeric_limits<float>::max();
     if (pass==11) right[0]=-std::numeric_limits<float>::max();
     if (pass==12) left[0]=std::numeric_limits<float>::infinity();
     if (pass==13) right[0]=std::numeric_limits<float>::quiet_NaN();
     if (pass==14) left[0]=-std::numeric_limits<float>::infinity();
     if(pass>=15 && pass<=18) dsp.set(pass-15,std::numeric_limits<float>::quiet_NaN());
     if(pass==19) {for(int parameter=0;parameter<4;++parameter) dsp.setNormalised(parameter,std::numeric_limits<float>::quiet_NaN());dsp.reset();}
     if (pass==150) { dsp.reset();std::fill(left.begin(),left.end(),0);std::fill(right.begin(),right.end(),0); }
     dsp.process(ctx);
     for (int n=0;n<block;++n) for(float sample:{outLeft[n],outRight[n]}) {
      require(std::isfinite(sample),"Nonfinite stress output");require(std::abs(sample)<=2.0f,"Output exceeds limiter plus6dB ceiling");outputPeak=std::max(outputPeak,std::abs(double(sample)));++checks;
     }
     frames+=block;
    }
   }
  }

  double aliasError = 0;
  size_t aliasChecks = 0;
  for(double rate:{44100.,48000.,96000.}) for(int channels:{1,2}) {
   Fatstack separate, shared;
   const float initial[4]={-1,75,40,3};
   for(int i=0;i<4;++i) {separate.set(i,initial[i]);shared.set(i,initial[i]);}
   separate.prepare(rate,512);shared.prepare(rate,512);
   std::vector<float> left(512),right(512),outLeft(512),outRight(512),inPlaceLeft(512),inPlaceRight(512);
   const float* inputs[]={left.data(),right.data()};float* outputs[]={outLeft.data(),outRight.data()};
   const float* aliasInputs[]={inPlaceLeft.data(),inPlaceRight.data()};float* aliasOutputs[]={inPlaceLeft.data(),inPlaceRight.data()};
   const int sequence[]={32,128,17,512,1,157};
   for(int pass=0;pass<240;++pass) {
    const int block=sequence[pass%6];
    if(pass%7==0) {
     const float settings[4]={-24+30*value(random),100*value(random),100*value(random),-24+48*value(random)};
     for(int i=0;i<4;++i) {separate.set(i,settings[i]);shared.set(i,settings[i]);}
    }
    if(pass%31==0) {separate.reset();shared.reset();}
    for(int n=0;n<block;++n) {
     left[n]=pass%12==0 ? 0 : input(random);right[n]=pass%12==0 ? 0 : input(random);
     inPlaceLeft[n]=left[n];inPlaceRight[n]=right[n];
    }
    mpc::ProcessContext a;a.inputs=inputs;a.outputs=outputs;a.numInputs=a.numOutputs=channels;a.numFrames=block;a.sampleRate=rate;
    mpc::ProcessContext b=a;b.inputs=aliasInputs;b.outputs=aliasOutputs;
    separate.process(a);shared.process(b);
    for(int n=0;n<block;++n) for(int ch=0;ch<channels;++ch) {
     const float expected=outputs[ch][n],actual=aliasOutputs[ch][n];
     require(std::isfinite(expected)&&std::isfinite(actual),"Nonfinite alias comparison");
     aliasError=std::max(aliasError,std::abs(double(expected)-actual));++aliasChecks;
    }
   }
  }
  require(aliasError<=1e-7,"Identical-state in-place and out-of-place processing differ");

  // A negative input-gain state passes through tiny negative dB values while
  // settling back to zero. Exercise the table endpoint after a real transition.
  for (double rate : {44100., 48000., 96000.}) {
   Fatstack dsp; dsp.set(3,-24); dsp.prepare(rate,128);
   float left[128]={},right[128]={},outLeft[128]={},outRight[128]={};
   for(int i=0;i<128;++i) {left[i]=.003f;right[i]=-.002f;}
   const float* inputs[]={left,right};float* outputs[]={outLeft,outRight};
   mpc::ProcessContext ctx;ctx.inputs=inputs;ctx.outputs=outputs;ctx.numInputs=ctx.numOutputs=2;ctx.numFrames=128;ctx.sampleRate=rate;
   for(int pass=0;pass<static_cast<int>(rate/128)*2;++pass) {
    if(pass==static_cast<int>(rate/128)/2)dsp.set(3,0);
    dsp.process(ctx);
    for(int i=0;i<128;++i)require(std::isfinite(outLeft[i])&&std::isfinite(outRight[i]),"Nonfinite gain settling output");
   }
  }
  std::cout<<std::setprecision(16)<<"{\"db_lookup_max_relative_error\":"<<dbError<<",\"compression_lookup_max_relative_error\":"<<compError<<",\"limiter_lookup_max_absolute_error\":"<<limitError<<",\"stress_frames\":"<<frames<<",\"sample_checks\":"<<checks<<",\"inplace_sample_checks\":"<<aliasChecks<<",\"inplace_maximum_absolute_error\":"<<aliasError<<",\"output_peak\":"<<outputPeak<<",\"sanitizers\":\"address,undefined\",\"status\":\"PASS\"}\n";
  return 0;
 } catch(const std::exception& error) { std::cerr<<"FAIL "<<error.what()<<"\n";return 1; }
}
