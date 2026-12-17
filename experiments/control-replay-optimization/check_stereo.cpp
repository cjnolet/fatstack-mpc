#include <cstdint>
#if defined(__x86_64__) || defined(__i386__)
#include <xmmintrin.h>
#endif
struct ScopedTestDenormalsOff {
#if defined(__aarch64__)
    uint64_t old;
    ScopedTestDenormalsOff(){asm volatile("mrs %0, fpcr":"=r"(old));const uint64_t next=old|(uint64_t(1)<<24);asm volatile("msr fpcr, %0"::"r"(next));}
    ~ScopedTestDenormalsOff(){asm volatile("msr fpcr, %0"::"r"(old));}
#elif defined(__x86_64__) || defined(__i386__)
    unsigned old;
    ScopedTestDenormalsOff():old(_mm_getcsr()){_mm_setcsr(old|0x8040u);}
    ~ScopedTestDenormalsOff(){_mm_setcsr(old);}
#else
    ScopedTestDenormalsOff()=default;
#endif
};
#include <array>
#include <cmath>
#include <cstring>
#include <cstdio>
#include <cstdlib>
#include <random>
#include <vector>
struct Coefficients { double b0 = 1, b1 = 0, b2 = 0, a1 = 0, a2 = 0; };
Coefficients interpolate(const Coefficients& a, const Coefficients& b, double t) {
    return {std::fma(t, b.b0 - a.b0, a.b0), std::fma(t, b.b1 - a.b1, a.b1), std::fma(t, b.b2 - a.b2, a.b2),
            std::fma(t, b.a1 - a.a1, a.a1), std::fma(t, b.a2 - a.a2, a.a2)};
}
struct Biquad {
    Coefficients c;
    double x1 = 0, x2 = 0, y1 = 0, y2 = 0;
    void reset() { x1 = x2 = y1 = y2 = 0; }

    // Float state and this explicit FMA order match causally isolated reference stages.
    double processMeasured(float x) {
        float y=static_cast<float>(c.b0)*x;
        y=std::fma(static_cast<float>(c.b1),static_cast<float>(x1),y);
        y=std::fma(static_cast<float>(c.b2),static_cast<float>(x2),y);
        y=std::fma(-static_cast<float>(c.a1),static_cast<float>(y1),y);
        y=std::fma(-static_cast<float>(c.a2),static_cast<float>(y2),y);
        if(!std::isfinite(y)) { reset();return 0; }
        x2=x1;x1=x;y2=y1;y1=y;
        return y;
    }

    double process(double x) {
        double y = std::fma(c.b0, x, c.b1 * x1);
        y = std::fma(c.b2, x2, y);
        y = std::fma(-c.a1, y1, y);
        y = std::fma(-c.a2, y2, y);
        x2 = x1; x1 = x; y2 = y1; y1 = y;
        return y;
    }
    // Preserve the exact identity subspace without generating a numerical tail.
    // Unequal audio state may contain a real tail and uses the original kernel.
    double processUnityAware(double x) {
        if(c.b0==1. && c.b1==c.a1 && c.b2==c.a2 && x1==y1 && x2==y2) {
            x2=y2=x1;x1=y1=x;
            return x;
        }
        return process(x);
    }
};

#include "StereoBiquad.h"

uint64_t bits(double x){uint64_t u;std::memcpy(&u,&x,8);return u;}
int run(int cases){
 std::mt19937 rng(0x1217f033);uint64_t words=0;const int counts[]={0,1,2,3,15,31,32,63,64,127,128};
 for(int i=0;i<cases;++i){
  int count=counts[i%11];std::vector<Coefficients> c(count);std::vector<double> il(count),ir(count),al(count),ar(count),bl(count),br(count);
  for(int n=0;n<count;++n){
   double r=.9+.09*double(rng())/rng.max(),angle=.01+.4*double(rng())/rng.max();
   c[n]={.1+.8*double(rng())/rng.max(),-.1,.07,-2*r*std::cos(angle),r*r};
   if(i%7==0)c[n]={1.,c[n].a1,c[n].a2,c[n].a1,c[n].a2};
   il[n]=double(float(double(rng())/rng.max()*2-1));ir[n]=double(float(double(rng())/rng.max()*2-1));
   if(i%17==0)il[n]=n%2?-0.:0.;
   if(i%19==0)ir[n]=std::ldexp(ir[n],-140);
   if(i%29==0&&n==count/2)il[n]=1e300;
  }
  for(int kind=0;kind<3;++kind){
   Biquad l{},r{};l.x1=.125;l.x2=-.0625;l.y1=.03125;l.y2=-.015625;
   if(i%7==0){l.x1=-0.;l.x2=0.;l.y1=0.;l.y2=-0.;}
   if(i%13==0){r.x1=r.y1=-0.;r.x2=r.y2=0.;}
   if(i%23==0){l.x1=std::nextafter(.125,1.);r.y1=std::nextafter(.0625,1.);}
   Biquad vl=l,vr=r;
   for(int ch=0;ch<2;++ch)for(int n=0;n<count;++n){
    Biquad& s=ch?r:l;double x=ch?ir[n]:il[n];s.c=c[n];
    double y=kind==0?s.processMeasured(float(x)):kind==1?s.process(x):s.processUnityAware(x);
    (ch?ar:al)[n]=y;
   }
   auto at=[&](int n){return c[n];};
   if(kind==0)stereoBiquad::measured(vl,vr,il.data(),ir.data(),bl.data(),br.data(),count,at);
   else stereoBiquad::general(vl,vr,il.data(),ir.data(),bl.data(),br.data(),count,at,kind==2);
   for(int n=0;n<count;++n)if(bits(al[n])!=bits(bl[n])||bits(ar[n])!=bits(br[n])){
    std::printf("FAIL audio case%d kind%d n%d L%a/%a R%a/%a\n",i,kind,n,al[n],bl[n],ar[n],br[n]);return 1;
   }
   if(std::memcmp(&l,&vl,sizeof(Biquad))||std::memcmp(&r,&vr,sizeof(Biquad))){std::printf("FAIL state case%d kind%d count%d\n",i,kind,count);return 1;}
   words+=2*count;
  }
 }
 std::printf("PASS stereo kernels cases=%d words=%llu including complete state, short blocks, signed zero, one-lane reset and unity\n",cases,(unsigned long long)words);return 0;
}
int main(int argc,char**argv){int n=argc>1?std::atoi(argv[1]):10000;if(run(n))return 1;{ScopedTestDenormalsOff mode;if(run(n))return 1;}return 0;}
