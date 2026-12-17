
#include "mpc_plugin.h"
#undef MPC_PLUGIN_ENTRY
#define MPC_PLUGIN_ENTRY(PluginClass)
#include "/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v20-2026-12-16/control-wake-recovery/control-wake-recovery/model.cpp"
#include <iostream>
#include <iomanip>
#include <limits>
#include <random>
#include <stdexcept>
#include <vector>

void require(bool pass, const char* message) { if (!pass) throw std::runtime_error(message); }

#include <fstream>
#include <string>
struct Wave { uint32_t rate=0;std::vector<float> audio; };
Wave loadWave(const char* path) {
 std::ifstream input(path,std::ios::binary);if(!input)throw std::runtime_error(std::string("Missing fixture ")+path);
 auto u32=[&](){uint32_t value=0;input.read(reinterpret_cast<char*>(&value),4);return value;};
 char marker[4];input.read(marker,4);require(std::memcmp(marker,"RIFF",4)==0,"Bad fixtureRIFF");u32();
 input.read(marker,4);require(std::memcmp(marker,"WAVE",4)==0,"Bad fixtureWAVE");
 Wave result;bool foundFormat=false,foundData=false;
 while(input && !foundData){
  input.read(marker,4);const uint32_t count=u32();if(!input)break;
  if(std::memcmp(marker,"fmt ",4)==0){
   require(count>=16,"Short fixture fmt");uint16_t format=0,channels=0,bits=0,alignment=0;
   input.read(reinterpret_cast<char*>(&format),2);input.read(reinterpret_cast<char*>(&channels),2);result.rate=u32();u32();
   input.read(reinterpret_cast<char*>(&alignment),2);input.read(reinterpret_cast<char*>(&bits),2);
   require(format==3 && channels==2 && bits==32 && alignment==8,"Expected stereo float32 fixture");
   if(count>16)input.seekg(count-16,std::ios::cur);foundFormat=true;
  }else if(std::memcmp(marker,"data",4)==0){
   require(foundFormat && count%8==0,"Bad fixture data");result.audio.resize(count/4);
   input.read(reinterpret_cast<char*>(result.audio.data()),count);require(bool(input),"Short fixture samples");foundData=true;
  }else input.seekg(count,std::ios::cur);
  if(count&1u)input.seekg(1,std::ios::cur);
 }
 require(foundData,"No fixture audio");return result;
}

int main() {
 try {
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

  // Keep the complete established table, 3.7M-sample stress, alias, rate,
  // nonfinite and negative-gain-settling checks above unchanged.
  // This extension targets the candidate's fixed 64-frame stack buffers.
  size_t edgeFrames=0,edgeCalls=0,edgeSamples=0,edgeGuardChecks=0;
  size_t zeroFrameCalls=0,monoToStereoChecks=0,edgeRateCases=0;
  double edgeAliasError=0;
  const int edgeSequence[]={0,1,31,63,64,65,3,5,17,33,67,127,129,157,511,513,1025};
  const double edgeRates[]={8000.,44100.,48000.,96000.,192000.,384000.,0.,-1.,
      std::numeric_limits<double>::quiet_NaN(),std::numeric_limits<double>::infinity(),
      -std::numeric_limits<double>::infinity()};
  constexpr int guard=8;
  constexpr float canary=12345.625f;
  std::mt19937 edgeRandom(202612151923u);
  std::normal_distribution<float> edgeInput(0,.3f);
  auto guardCheck=[&](const std::vector<float>& buffer,int block) {
    for(int n=0;n<guard;++n) {
      require(buffer[n]==canary && buffer[guard+block+n]==canary,
              "Buffer guard overwritten by edge processing");
      edgeGuardChecks+=2;
    }
  };
  for(double rate:edgeRates) for(int numInputs:{1,2}) for(int numOutputs:{1,2}) {
    ++edgeRateCases;
    Fatstack separate,shared;
    separate.prepare(rate,1);shared.prepare(rate,1);
    auto blockCheck=[&](int block,int phase,int pass) {
      const size_t size=static_cast<size_t>(block+2*guard);
      std::vector<float> left(size,canary),right(size,canary),outLeft(size,canary),outRight(size,canary),
          aliasLeft(size,canary),aliasRight(size,canary);
      for(int n=0;n<block;++n) {
        float a=0,b=0;
        if(phase==0) {
          if(pass%7==0) {a=std::ldexp(1.f,-20);b=-a;}
          else if(pass%7==1) {a=static_cast<float>(IdleGate::threshold);b=-a;}
          else if(pass%7==2) {a=std::nextafter(static_cast<float>(IdleGate::threshold),1.f);b=-a;}
          else if(pass%7==3) {a=edgeInput(edgeRandom);b=edgeInput(edgeRandom);}
          else if(pass%7==4 && n==block/2) {a=.75f;b=-.5f;}
          else if(pass%7==5) {a=1e-20f;b=-2e-20f;}
        } else if(phase==2 && n==0) {a=.5f;b=-.25f;}
        left[guard+n]=aliasLeft[guard+n]=a;
        right[guard+n]=aliasRight[guard+n]=b;
      }
      const auto inputLeft=left,inputRight=right;
      const float* in[]={left.data()+guard,right.data()+guard};
      float* out[]={outLeft.data()+guard,outRight.data()+guard};
      const float* aliasIn[]={aliasLeft.data()+guard,aliasRight.data()+guard};
      float* aliasOut[]={aliasLeft.data()+guard,aliasRight.data()+guard};
      mpc::ProcessContext a;a.inputs=in;a.outputs=out;a.numInputs=numInputs;a.numOutputs=numOutputs;
      a.numFrames=block;a.sampleRate=rate;
      mpc::ProcessContext b=a;b.inputs=aliasIn;b.outputs=aliasOut;
      // A zero-frame call must neither dereference buffers nor advance state.
      // Only the separate processor gets the null-pointer call; exact comparison
      // on every later nonzero block tests that it is a state no-op as well.
      if(block==0) {
        a.inputs=nullptr;a.outputs=nullptr;separate.process(a);
        ++zeroFrameCalls; ++edgeCalls;
      } else {
        separate.process(a);shared.process(b);edgeCalls+=2;
      }
      require(left==inputLeft && right==inputRight,"Out-of-place edge processing mutated input");
      for(int n=0;n<block;++n) {
        for(int ch=0;ch<numOutputs;++ch) {
          const float expected=out[ch][n],actual=aliasOut[ch][n];
          require(std::isfinite(expected)&&std::isfinite(actual),"Nonfinite edge output");
          require(std::abs(expected)<=2.f,"Edge output exceeds limiter plus 6dB");
          edgeAliasError=std::max(edgeAliasError,std::abs(double(expected)-actual));
          require(expected==actual,"Edge in-place processing differs at a sample");
          ++edgeSamples;
        }
        if(numInputs==1 && numOutputs==2) {
          require(out[0][n]==out[1][n],"Mono input produced asymmetric stereo output");
          ++monoToStereoChecks;
        }
        if(numOutputs==1) {
          require(outRight[guard+n]==canary,"Mono output wrote inactive output channel");
          require(aliasRight[guard+n]==inputRight[guard+n],"Mono alias output wrote inactive channel");
        }
      }
      for(const auto* buffer:{&left,&right,&outLeft,&outRight,&aliasLeft,&aliasRight})
        guardCheck(*buffer,block);
      edgeFrames+=static_cast<size_t>(block);
    };
    // Exercise zero and partial final chunks while controls move and state resets.
    for(int pass=0;pass<170;++pass) {
      if(pass%11==0) {
        const float presets[][4]={{0,0,0,0},{6,100,100,24},{-24,0,0,-24},{-1,75,40,3}};
        const auto& settings=presets[(pass/11)%4];
        for(int i=0;i<4;++i) {separate.set(i,settings[i]);shared.set(i,settings[i]);}
      }
      if(pass%37==0) {separate.reset();shared.reset();}
      blockCheck(edgeSequence[pass%17],0,pass);
    }
    // Independently enter, exhaust and wake the one-second idle timers while
    // preserving identical state across separate and in-place buffer layouts.
    for(int parameter=0;parameter<4;++parameter) {separate.set(parameter,0);shared.set(parameter,0);}
    blockCheck(65,2,0);
    const double effectiveRate=std::isfinite(rate)?std::clamp(rate,8000.,384000.):44100.;
    int quietRemaining=static_cast<int>(effectiveRate)+129;
    int pass=0;
    while(quietRemaining>0) {
      const int wanted=edgeSequence[1+pass%16];
      const int block=std::min(wanted,quietRemaining);
      blockCheck(block,1,pass++);quietRemaining-=block;
    }
    for(int pass=0;pass<17;++pass)blockCheck(edgeSequence[pass],2,pass);
  }
  require(edgeAliasError==0,"Edge alias comparisons were not bitwise exact");
  std::cerr<<std::setprecision(16)<<"EDGE_JSON {\"edge_frames\":"<<edgeFrames
      <<",\"edge_process_calls\":"<<edgeCalls<<",\"edge_sample_comparisons\":"<<edgeSamples
      <<",\"edge_guard_checks\":"<<edgeGuardChecks<<",\"zero_frame_null_buffer_calls\":"<<zeroFrameCalls
      <<",\"mono_to_stereo_sample_checks\":"<<monoToStereoChecks<<",\"rate_io_cases\":"<<edgeRateCases
      <<",\"edge_inplace_maximum_absolute_error\":"<<edgeAliasError<<",\"status\":\"PASS\"}\n";


  size_t wakeWitnessSamples=0,wakeWitnessCases=0,wakeResetAliasChecks=0,idleContractChecks=0;
  double wakeWitnessMax=0;
  // These bit patterns/first-feedthrough expectations were independently
  // recovered from public audio before this candidate existed.
  for(int delay:{1,7,31,32,33,63,64,65,79}) {
   Fatstack dsp;for(int k=0;k<4;++k)dsp.set(k,0);dsp.prepare(44100,1);
   const int length=delay+65;std::vector<float> expectedLeft(length),expectedRight(length);
   float firstB0=fatstackMath::fromBits(0x38529c89u);
   for(int phase=0;phase<std::min(delay,32);++phase)firstB0+=fatstackMath::fromBits(0x3cff7183u);
   const float expectedFirst=fatstackMath::fromBits(0x38529c89u)*(firstB0*std::ldexp(1.f,-5));
   for(int run=0;run<2;++run) {
    if(run)dsp.reset();
    for(int frame=0;frame<length;++frame){
     float left=frame==delay?std::ldexp(1.f,-5):0.f;
     float right=(frame+1)*std::ldexp(1.f,-16),outLeft=0,outRight=0;
     const float* inputs[]={&left,&right};float* outputs[]={run?&left:&outLeft,run?&right:&outRight};
     mpc::ProcessContext context;context.inputs=inputs;context.outputs=outputs;
     context.numInputs=context.numOutputs=2;context.numFrames=1;context.sampleRate=44100;
     if(frame==delay){auto empty=context;empty.inputs=nullptr;empty.outputs=nullptr;empty.numFrames=0;dsp.process(empty);}
     dsp.process(context);const float actualLeft=*outputs[0],actualRight=*outputs[1];
     require(std::isfinite(actualLeft)&&std::isfinite(actualRight),"Nonfinite own-wake witness");
     if(frame<delay){require(actualLeft==0,"Left own-wake witness not silent before pulse");
       require(std::abs(actualRight)<IdleGate::threshold,"Guard unexpectedly woke downstream before delayed pulse");}
     if(frame==delay){
      const double error=std::abs(double(actualLeft)-expectedFirst);wakeWitnessMax=std::max(wakeWitnessMax,error);
      require(actualLeft==expectedFirst,"HP2 first-wake clock advanced while that stage slept");++wakeWitnessSamples;
     }
     if(run){require(actualLeft==expectedLeft[frame]&&actualRight==expectedRight[frame],"Own-wake reset/in-place changed output");wakeResetAliasChecks+=2;}
     else{expectedLeft[frame]=actualLeft;expectedRight[frame]=actualRight;}
    }
   }
   ++wakeWitnessCases;
  }
  // Direct public activity-boundary contract, including final partial chunks
  // and an output tail that must keep its own stage awake.
  for(int count:{1,31,63,64,65}){
   std::vector<double> a(count,0),b(count,0),c(count,0),d(count,0);IdleGate gate,other;
   a.back()=IdleGate::threshold;require(!gate.begin(a.data(),b.data(),count),"Exact floor woke idle gate");++idleContractChecks;
   a.back()=std::nextafter(float(IdleGate::threshold),std::numeric_limits<float>::infinity());
   require(gate.begin(a.data(),b.data(),count),"Last sample above floor failed to wake gate");++idleContractChecks;
   require(!other.begin(c.data(),d.data(),count),"Independent idle stage woke without input");++idleContractChecks;
   a.back()=0;const auto before=gate.quiet;gate.end(a.data(),b.data(),c.data(),d.data(),0,8000);
   require(gate.quiet==before,"Zero frame gate update advanced timeout");++idleContractChecks;
   c.back()=2*IdleGate::threshold;gate.end(a.data(),b.data(),c.data(),d.data(),count,8000);
   require(gate.awake && gate.quiet==0,"Output tail did not keep own gate awake");++idleContractChecks;c.back()=0;
   int quiet=0;
   while(quiet<7999){int n=std::min(count,7999-quiet);gate.end(a.data(),b.data(),c.data(),d.data(),n,8000);quiet+=n;}
   require(gate.awake && gate.quiet==7999,"Gate slept before one-second boundary");++idleContractChecks;
   gate.end(a.data(),b.data(),c.data(),d.data(),1,8000);require(!gate.awake,"Gate did not sleep at one second");++idleContractChecks;
  }
  size_t fixtureCases=0,fixtureSampleChecks=0,fixtureExactSamples=0,fixtureAliasChecks=0;
  double fixtureMaximum=0,fixtureAliasMaximum=0;
  struct Fixture{const char* input;const char* reference;int block;int warmup;double tolerance;};
  const Fixture fixtures[]={{"/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/startup/hp44100-discriminator/full-model-unseen/random_006.wav","/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/startup/hp44100-discriminator/full-model-unseen-reference-b1/F0/random_006.wav",1,0,2e-18},
{"/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/startup/hp44100-discriminator/full-model-unseen/random_037.wav","/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/startup/hp44100-discriminator/full-model-unseen-reference-b1/F0/random_037.wav",1,0,2e-18},
{"/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/startup/hp44100-discriminator/full-model-unseen/random_073.wav","/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/startup/hp44100-discriminator/full-model-unseen-reference-b1/F0/random_073.wav",1,0,2e-18},
{"/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/startup/hp44100-discriminator/full-model-unseen/random_141.wav","/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/startup/hp44100-discriminator/full-model-unseen-reference-b1/F0/random_141.wav",1,0,2e-18},
{"/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/startup/hp44100-discriminator/full-model-unseen/random_519.wav","/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/startup/hp44100-discriminator/full-model-unseen-reference-b1/F0/random_519.wav",1,0,2e-18},
{"/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/startup/hp44100-discriminator/full-model-unseen/sparse_011.wav","/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/startup/hp44100-discriminator/full-model-unseen-reference-b1/F0/sparse_011.wav",1,0,2e-18},
{"/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/startup/hp44100-discriminator/full-model-unseen/sparse_089.wav","/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/startup/hp44100-discriminator/full-model-unseen-reference-b1/F0/sparse_089.wav",1,0,2e-18},
{"/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/startup/hp44100-discriminator/full-model-unseen/sparse_263.wav","/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/startup/hp44100-discriminator/full-model-unseen-reference-b1/F0/sparse_263.wav",1,0,2e-18},
{"/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/startup/hp2-cold44100/fresh-input/random_005.wav","/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/startup/hp2-cold44100/fresh-reference/F0/random_005.wav",1,0,2e-18},
{"/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/startup/hp2-cold44100/fresh-input/random_029.wav","/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/startup/hp2-cold44100/fresh-reference/F0/random_029.wav",1,0,2e-18},
{"/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/startup/hp2-cold44100/fresh-input/random_067.wav","/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/startup/hp2-cold44100/fresh-reference/F0/random_067.wav",1,0,2e-18},
{"/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/startup/hp2-cold44100/fresh-input/random_131.wav","/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/startup/hp2-cold44100/fresh-reference/F0/random_131.wav",1,0,2e-18},
{"/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/startup/hp2-cold44100/fresh-input/sparse_005.wav","/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/startup/hp2-cold44100/fresh-reference/F0/sparse_005.wav",1,0,2e-18},
{"/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/startup/hp2-cold44100/fresh-input/sparse_029.wav","/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/startup/hp2-cold44100/fresh-reference/F0/sparse_029.wav",1,0,2e-18},
{"/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/startup/hp2-cold44100/fresh-input/sparse_067.wav","/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/startup/hp2-cold44100/fresh-reference/F0/sparse_067.wav",1,0,2e-18},
{"/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/startup/hp2-cold44100/fresh-input/sparse_131.wav","/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/startup/hp2-cold44100/fresh-reference/F0/sparse_131.wav",1,0,2e-18},
{"/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/hp-identification/hp1-isolation/fresh/input-48000/alternating_sparse.wav","/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/hp-identification/hp1-isolation/fresh/reference-48000/F0_C0/alternating_sparse.wav",1,0,0},
{"/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/hp-identification/hp1-isolation/fresh/input-48000/offset_chirp.wav","/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/hp-identification/hp1-isolation/fresh/reference-48000/F0_C0/offset_chirp.wav",1,0,0},
{"/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/hp-identification/hp1-isolation/fresh/input-48000/random_nonzero.wav","/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/hp-identification/hp1-isolation/fresh/reference-48000/F0_C0/random_nonzero.wav",1,0,0},
{"/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/hp-identification/hp1-isolation/fresh/input-48000/sparse_offset.wav","/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/hp-identification/hp1-isolation/fresh/reference-48000/F0_C0/sparse_offset.wav",1,0,0},
{"/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/hp-identification/hp1-isolation/fresh/input-96000/alternating_sparse.wav","/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/hp-identification/hp1-isolation/fresh/reference-96000/F0_C0/alternating_sparse.wav",1,0,0},
{"/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/hp-identification/hp1-isolation/fresh/input-96000/offset_chirp.wav","/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/hp-identification/hp1-isolation/fresh/reference-96000/F0_C0/offset_chirp.wav",1,0,0},
{"/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/hp-identification/hp1-isolation/fresh/input-96000/random_nonzero.wav","/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/hp-identification/hp1-isolation/fresh/reference-96000/F0_C0/random_nonzero.wav",1,0,0},
{"/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/hp-identification/hp1-isolation/fresh/input-96000/sparse_offset.wav","/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/hp-identification/hp1-isolation/fresh/reference-96000/F0_C0/sparse_offset.wav",1,0,0},
{"/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/hp-identification/hp2-isolation/fresh/input-48000/alternating_sparse.wav","/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/hp-identification/hp2-isolation/fresh/reference-48000/base/alternating_sparse.wav",64,12,0},
{"/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/hp-identification/hp2-isolation/fresh/input-48000/nonzero_steps.wav","/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/hp-identification/hp2-isolation/fresh/reference-48000/base/nonzero_steps.wav",64,12,0},
{"/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/hp-identification/hp2-isolation/fresh/input-48000/offset_chirp.wav","/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/hp-identification/hp2-isolation/fresh/reference-48000/base/offset_chirp.wav",64,12,0},
{"/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/hp-identification/hp2-isolation/fresh/input-48000/random.wav","/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/hp-identification/hp2-isolation/fresh/reference-48000/base/random.wav",64,12,0},
{"/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/hp-identification/hp2-isolation/fresh/input-96000/alternating_sparse.wav","/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/hp-identification/hp2-isolation/fresh/reference-96000/base/alternating_sparse.wav",64,12,0},
{"/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/hp-identification/hp2-isolation/fresh/input-96000/nonzero_steps.wav","/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/hp-identification/hp2-isolation/fresh/reference-96000/base/nonzero_steps.wav",64,12,0},
{"/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/hp-identification/hp2-isolation/fresh/input-96000/offset_chirp.wav","/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/hp-identification/hp2-isolation/fresh/reference-96000/base/offset_chirp.wav",64,12,0},
{"/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/hp-identification/hp2-isolation/fresh/input-96000/random.wav","/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v6-2026-12-15/hp-identification/hp2-isolation/fresh/reference-96000/base/random.wav",64,12,0}};
  for(const auto& fixture:fixtures){
   const Wave source=loadWave(fixture.input),reference=loadWave(fixture.reference);
   require(source.rate==reference.rate && source.audio.size()==reference.audio.size(),"Fixture rate/shape mismatch");
   const int frames=static_cast<int>(source.audio.size()/2);
   std::vector<float> left(frames),right(frames),outLeft(frames),outRight(frames),firstOutput(source.audio.size());
   for(int n=0;n<frames;++n){left[n]=source.audio[n*2];right[n]=source.audio[n*2+1];}
   Fatstack dsp;for(int k=0;k<4;++k)dsp.set(k,0);dsp.prepare(source.rate,fixture.block);
   for(int run=0;run<2;++run){
    if(run)dsp.reset();
    for(int cycle=0;cycle<=fixture.warmup;++cycle)for(int offset=0;offset<frames;offset+=fixture.block){
     const int count=std::min(fixture.block,frames-offset);
     std::vector<float> aliasLeft,aliasRight;
     if(run){aliasLeft.assign(left.begin()+offset,left.begin()+offset+count);aliasRight.assign(right.begin()+offset,right.begin()+offset+count);}
     const float* inputs[]={run?aliasLeft.data():left.data()+offset,run?aliasRight.data():right.data()+offset};
     float* outputs[]={run?aliasLeft.data():outLeft.data()+offset,run?aliasRight.data():outRight.data()+offset};
     mpc::ProcessContext context;context.inputs=inputs;context.outputs=outputs;context.numInputs=context.numOutputs=2;
     context.numFrames=count;context.sampleRate=source.rate;dsp.process(context);
     if(cycle==fixture.warmup)for(int n=0;n<count;++n)for(int channel=0;channel<2;++channel){
      const int index=(offset+n)*2+channel;const float actual=outputs[channel][n],expected=reference.audio[index];
      require(std::isfinite(actual),"Nonfinite complete public fixture output");
      const double error=std::abs(double(actual)-expected);fixtureMaximum=std::max(fixtureMaximum,error);
      require(error<=fixture.tolerance,"Actual source differs from frozen complete public-audio fixture");
      ++fixtureSampleChecks;if(actual==expected)++fixtureExactSamples;
      if(run){const double aliasError=std::abs(double(actual)-firstOutput[index]);fixtureAliasMaximum=std::max(fixtureAliasMaximum,aliasError);
       require(aliasError==0,"Fixture in-place replay differs from separate output");++fixtureAliasChecks;}
      else firstOutput[index]=actual;
     }
    }
   }
   ++fixtureCases;
  }
  std::cerr<<std::setprecision(16)<<"WAKE_JSON {\"own_wake_cases\":"<<wakeWitnessCases
    <<",\"first_wake_sample_checks\":"<<wakeWitnessSamples<<",\"first_wake_max_error\":"<<wakeWitnessMax
    <<",\"own_wake_reset_alias_sample_checks\":"<<wakeResetAliasChecks<<",\"idle_contract_checks\":"<<idleContractChecks
    <<",\"frozen_public_fixture_cases\":"<<fixtureCases<<",\"fixture_sample_checks\":"<<fixtureSampleChecks
    <<",\"fixture_exact_samples\":"<<fixtureExactSamples<<",\"fixture_max_raw_error\":"<<fixtureMaximum
    <<",\"fixture_alias_checks\":"<<fixtureAliasChecks<<",\"fixture_alias_max_error\":"<<fixtureAliasMaximum<<",\"status\":\"PASS\"}\n";

  std::cout<<std::setprecision(16)<<"{\"db_lookup_max_relative_error\":"<<dbError<<",\"compression_lookup_max_relative_error\":"<<compError<<",\"limiter_lookup_max_absolute_error\":"<<limitError<<",\"stress_frames\":"<<frames<<",\"sample_checks\":"<<checks<<",\"inplace_sample_checks\":"<<aliasChecks<<",\"inplace_maximum_absolute_error\":"<<aliasError<<",\"output_peak\":"<<outputPeak<<",\"sanitizers\":\"address,undefined\",\"status\":\"PASS\"}\n";
  return 0;
 } catch(const std::exception& error) { std::cerr<<"FAIL "<<error.what()<<"\n";return 1; }
}
