#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <limits>

// Parameter words only. No plugin, audio, fitted constants, or product edits.
static uint32_t bits(float x) { uint32_t b; std::memcpy(&b,&x,4); return b; }
static float word(uint32_t b) { float x; std::memcpy(&x,&b,4); return x; }
static float decode(float n) { return std::fma(72.f,n,-36.f); }
static uint32_t rng=0x92e5a731u;
static uint32_t randomWord(){ rng^=rng<<13;rng^=rng>>17;rng^=rng<<5;return rng; }
struct Counts {
 const char* name;
 uint64_t tested=0,centerMiss=0,noMatch=0,multi=0,originalDiff=0,nearestRealDiff=0;
 uint64_t maxDistance=0;
 std::array<uint64_t,5> chosenOffsets{};
 std::array<uint64_t,6> matchCounts{};
 void test(float n) {
  const float p=decode(n);
  // Two explicitly rounded float operations, as in the current inverse lambda.
  const float sum=p+36.f;
  const float n0=sum/72.f;
  const uint32_t center=bits(n0);
  ++tested;
  centerMiss+=bits(decode(n0))!=bits(p);
  uint32_t chosen=0,nearest=0; int matches=0,chosenOffset=0;
  double bestDistance=std::numeric_limits<double>::infinity();
  double bestRealDistance=bestDistance;
  const double exactInverse=(double(p)+36.)/72.;
  for(int d=-2;d<=2;++d){
   const int64_t candidate=int64_t(center)+d;
   if(candidate<0 || candidate>0x3f800000ll)continue;
   const float v=word(uint32_t(candidate));
   if(bits(decode(v))!=bits(p))continue;
   ++matches;
   const double distance=std::abs(double(v)-double(n0));
   if(distance<bestDistance || (distance==bestDistance&&uint32_t(candidate)<chosen)){
    bestDistance=distance;chosen=uint32_t(candidate);chosenOffset=d;
   }
   const double realDistance=std::abs(double(v)-exactInverse);
   if(realDistance<bestRealDistance || (realDistance==bestRealDistance&&uint32_t(candidate)<nearest)){
    bestRealDistance=realDistance;nearest=uint32_t(candidate);
   }
  }
  ++matchCounts[matches];
  if(!matches){++noMatch;return;}
  multi+=matches>1;originalDiff+=chosen!=bits(n);nearestRealDiff+=chosen!=nearest;
  maxDistance=std::max(maxDistance,uint64_t(std::abs(int64_t(chosen)-int64_t(bits(n)))));
  ++chosenOffsets[size_t(chosenOffset+2)];
 }
 void print()const{
  std::printf("{\"group\":\"%s\",\"tested\":%llu,\"center_decode_mismatches\":%llu,\"no_match_within_2\":%llu,\"multiple_matches_in_5\":%llu,\"closest_to_n0_differs_from_original_n\":%llu,\"closest_to_n0_differs_from_closest_to_real_inverse\":%llu,\"max_original_normalized_word_distance\":%llu,\"chosen_offsets_minus2_to_plus2\":[",name,tested,centerMiss,noMatch,multi,originalDiff,nearestRealDiff,maxDistance);
  for(size_t i=0;i<5;++i)std::printf("%s%llu",i?",":"",chosenOffsets[i]);
  std::printf("],\"match_count_histogram_0_to_5\":[");
  for(size_t i=0;i<6;++i)std::printf("%s%llu",i?",":"",matchCounts[i]);
  std::printf("]}\n");
 }
};
int main(int argc,char**){
 if(argc>1){
  Counts exhaustive{"every_nonnegative_float_normalized_word_0_through_1"};
  for(uint32_t b=0;b<=0x3f800000u;++b)exhaustive.test(word(b));
  exhaustive.print();return 0;
 }
 constexpr uint32_t width=1000000;
 Counts zero{"normalized_zero_first_million_words"};
 Counts half{"normalized_half_plusminus_million_words"};
 Counts one{"normalized_one_last_million_words"};
 Counts boundaries{"plain_landmarks_normalized_plusminus_4096_words"};
 Counts randomBits{"million_uniform_normalized_bit_patterns"};
 Counts randomLinear{"million_linear_unit_interval_samples"};
 for(uint32_t i=0;i<width;++i){zero.test(word(i));one.test(word(0x3f800000u-i));}
 for(int64_t d=-int64_t(width);d<=int64_t(width);++d)half.test(word(uint32_t(0x3f000000ll+d)));
 for(float p:{-36.f,-35.f,-32.f,-24.f,-18.f,-16.f,-1.f,0.f,1.f,16.f,18.f,24.f,32.f,35.f,36.f}){
  const uint32_t center=bits(float((double(p)+36.)/72.));
  for(int d=-4096;d<=4096;++d){const int64_t b=int64_t(center)+d;if(b>=0&&b<=0x3f800000ll)boundaries.test(word(uint32_t(b)));}
 }
 for(uint32_t i=0;i<width;++i){randomBits.test(word(randomWord()%0x3f800001u));randomLinear.test(float(double(randomWord())/4294967295.));}
 for(const auto*c:{&zero,&half,&one,&boundaries,&randomBits,&randomLinear})c->print();
 // Reachability examples: a general plain value need not be an FMA image.
 for(float p:{-0.f,0.f,1e-20f,-1e-20f,1e-7f,-1e-7f}){
  const float n0=(p+36.f)/72.f;int matches=0;
  for(int d=-2;d<=2;++d){const int64_t b=int64_t(bits(n0))+d;if(b>=0&&b<=0x3f800000ll&&bits(decode(word(uint32_t(b))))==bits(p))++matches;}
  std::printf("{\"arbitrary_plain_word\":%u,\"plain\":%.9g,\"matches_within_2\":%d}\n",bits(p),double(p),matches);
 }
}
