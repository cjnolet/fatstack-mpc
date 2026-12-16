// Additive branch-coverage supplement. The primary source/results stay frozen.
#define main primary_state_host_main
#include "state_host.cpp"
#undef main
int main(int argc,char**argv){audit::Report r;try{audit::need(argc==3,"new-native output-json");audit::Native fresh(argv[1]);uint64_t eligible=0,ambiguous=0;for(uint32_t w:audit::words(false)){const float n=audit::word(w),plain=audit::unfused(48.f,n);const bool repair=audit::oldOnly(plain,n);eligible+=repair;ambiguous+=!repair;audit::State s;s.version=2;s.records={{"gain",plain,n}};audit::loadCase(r,fresh,audit::encode(s),"constructed_old_unfused_n"+std::to_string(w),repair,false,0,true,2,plain);}r.check(eligible>0&&ambiguous>0,"both old-unfused-only and overlapping mappings covered");}catch(const std::exception&e){r.check(false,std::string("exception: ")+e.what());}if(argc==3)r.save(argv[2]);std::cout<<"checks="<<r.checks<<" failures="<<r.failures<<" unfused_v2="<<r.oldV2<<" repairs="<<r.repairs<<'\n';return r.failures?1:0;}
