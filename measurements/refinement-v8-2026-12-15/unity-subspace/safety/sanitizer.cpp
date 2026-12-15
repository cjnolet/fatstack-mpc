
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
  size_t identityChecks=0,falsePredicateChecks=0;
  auto bits64=[](double value){uint64_t result=0;std::memcpy(&result,&value,8);return result;};
  auto equalState=[&](const Biquad& a,const Biquad& b){return bits64(a.x1)==bits64(b.x1)&&bits64(a.x2)==bits64(b.x2)&&bits64(a.y1)==bits64(b.y1)&&bits64(a.y2)==bits64(b.y2);};
  const double inputs[]={0.,-0.,1.,-1.,double(std::numeric_limits<float>::max()),-double(std::numeric_limits<float>::max()),double(std::numeric_limits<float>::denorm_min())};
  std::mt19937 identityRandom(20261216);
  std::uniform_real_distribution<double> identityValue(-.25,.25);
  for(double a1:{-1.9963130168105834,-1.5,-.5,0.,.5}){
   Biquad b;b.c={1.,a1,.9963198580869734,a1,.9963198580869734};b.x1=b.y1=.125;b.x2=b.y2=-.25;
   for(int n=0;n<10000;++n){const double x=n<7?inputs[n]:identityValue(identityRandom);const double y=b.processUnityAware(x);
    require(bits64(x)==bits64(y),"Exact identity subspace changed input word");require(bits64(b.x1)==bits64(b.y1)&&bits64(b.x2)==bits64(b.y2),"Exact identity subspace lost equal histories");++identityChecks;}
  }
  {Biquad b;b.c={1.,0.,0.,0.,0.};b.x1=0.;b.y1=-0.;b.x2=-0.;b.y2=0.;const double y=b.processUnityAware(-0.);
   require(bits64(y)==bits64(-0.),"Identity signed-zero input sign lost");require(bits64(b.x1)==bits64(b.y1)&&bits64(b.x2)==bits64(b.y2),"Identity signed-zero histories differ");++identityChecks;}
  for(int n=0;n<1000;++n)for(int variant=0;variant<6;++variant)for(double x:inputs){
   Biquad original;original.c={1.,-1.9963130168105834,.9963198580869734,-1.9963130168105834,.9963198580869734};
   original.x1=original.y1=.5+identityValue(identityRandom);original.x2=original.y2=-.5+identityValue(identityRandom);
   if(variant==0)original.c.b0=std::nextafter(1.,2.);
   if(variant==1)original.c.b1=std::nextafter(original.c.a1,0.);
   if(variant==2)original.c.b2=std::nextafter(original.c.a2,2.);
   if(variant==3)original.y1=std::nextafter(original.x1,2.);
   if(variant==4)original.y2=std::nextafter(original.x2,-2.);
   if(variant==5){original.y1+=.125;original.y2-=.25;}
   Biquad aware=original;
   require(!(aware.c.b0==1.&&aware.c.b1==aware.c.a1&&aware.c.b2==aware.c.a2&&aware.x1==aware.y1&&aware.x2==aware.y2),"Tail fixture accidentally entered identity subspace");
   const double expected=original.process(x),actual=aware.processUnityAware(x);
   require(bits64(expected)==bits64(actual)&&equalState(original,aware),"False-predicate path differs from original process");++falsePredicateChecks;
  }
  std::cerr<<"UNITY_SAFETY {\"identity_checks\":"<<identityChecks<<",\"false_predicate_checks\":"<<falsePredicateChecks<<",\"status\":\"PASS\"}\n";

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
