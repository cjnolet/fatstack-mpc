#include "certificate-functions.h"
#include "history-functions.h"
#include <random>
#include <cstdio>
#include <cassert>
uint32_t word(float x) {uint32_t b;std::memcpy(&b,&x,4);return b;}
float replay(float s,float t,float d,uint64_t n) {
 for(uint64_t i=0;i<n;++i) {s=smoothFloat(s,t,d);if(word(s)==word(t))break;}return s;
}
int main() {
 std::mt19937 random(20261216);
 const float d=.99896240234375f;
 uint64_t exact=0,invalidated=0;
 for(int test=0;test<2000;++test) {
  const float seed=(test&1)?0.f:1.f;
  float state=seed,target=seed;
  ReplayHistory h{};uint64_t frames=0;
  for(int c=0;c<20;++c) {
   if(c==0 || ((test%3)!=0 && random()%5==0)) target=float(int(random()%7200)-3600)/100;
   h.observe(target);
   if(h.matches(frames)) {assert(word(state)==word(replay(seed,target,d,frames)));++exact;}
   else ++invalidated;
   const int n=int(random()%65);
   for(int i=0;i<n;++i)state=smoothFloat(state,target,d);
   h.advance(n);frames+=uint64_t(n);
   assert(!h.matches(frames+1));
  }
 }
 ReplayHistory h{};h.observe(0.f);h.advance(64);h.observe(-0.f);assert(!h.matches(64));
 h.observe(0.f);assert(!h.matches(64));
 h={};h.frames=std::numeric_limits<uint64_t>::max()-2;h.advance(8);assert(!h.unchanged);
 h={};h.observe(3.f);h.observe(7.f);assert(h.matches(0));
 std::printf("PASS histories=2000 reused_state_assertions=%llu invalidated_states=%llu signed_zero_return_to_old_target_overflow_empty_reset_checks=PASS\n",(unsigned long long)exact,(unsigned long long)invalidated);
}
