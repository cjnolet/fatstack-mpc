#include "mpc_plugin.h"
#include "FloatGainMapping.h"
#include <array>
#include <dlfcn.h>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <set>
#include <sstream>
#include <stdexcept>

// Compile the unchanged owned parser into the test without exporting a plugin.
// Actual migration/UI checks below load the separately built native artifacts.
#undef MPC_PLUGIN_ENTRY
#define MPC_PLUGIN_ENTRY(PluginClass)
#include "Fatstack.cpp"

namespace audit {
using Bytes=std::vector<uint8_t>;
uint32_t bits(float x){uint32_t w;std::memcpy(&w,&x,4);return w;}
float word(uint32_t w){float x;std::memcpy(&x,&w,4);return x;}
bool same(float a,float b){return bits(a)==bits(b)||(std::isnan(a)&&std::isnan(b));}
void need(bool x,const char*m){if(!x)throw std::runtime_error(m);}
void u32(Bytes&b,uint32_t w){for(int i=0;i<4;++i)b.push_back(uint8_t(w>>(8*i)));}
void f32(Bytes&b,float x){u32(b,bits(x));}
uint32_t read32(const Bytes&b,size_t&p){need(p<=b.size()&&b.size()-p>=4,"Own parser truncated");uint32_t w=0;for(int i=0;i<4;++i)w|=uint32_t(b[p++])<<(8*i);return w;}
struct Record{std::string id;float plain=0,norm=-1;};
struct State{uint32_t version=0;std::vector<Record> records;Bytes extra;};
State parse(const Bytes&b){need(b.size()>=12&&!std::memcmp(b.data(),"MPCP",4),"Own state magic");size_t p=4;State s;s.version=read32(b,p);const auto n=read32(b,p);for(uint32_t k=0;k<n;++k){need(p<b.size(),"Own ID missing");const size_t n=b[p++];need(n<=b.size()-p,"Own ID bounds");Record r;r.id.assign(reinterpret_cast<const char*>(b.data()+p),n);p+=n;r.plain=word(read32(b,p));if(s.version>=2)r.norm=word(read32(b,p));s.records.push_back(r);}const auto nExtra=read32(b,p);need(nExtra<=b.size()-p,"Own extra bounds");s.extra.assign(b.begin()+p,b.begin()+p+nExtra);return s;}
Bytes encode(const State&s){Bytes b={'M','P','C','P'};u32(b,s.version);u32(b,uint32_t(s.records.size()));for(const auto&r:s.records){need(r.id.size()<=255,"Own ID length");b.push_back(uint8_t(r.id.size()));b.insert(b.end(),r.id.begin(),r.id.end());f32(b,r.plain);if(s.version>=2)f32(b,r.norm);}u32(b,uint32_t(s.extra.size()));b.insert(b.end(),s.extra.begin(),s.extra.end());return b;}
Record gain(const Bytes&b){auto s=parse(b);for(auto it=s.records.rbegin();it!=s.records.rend();++it)if(it->id=="gain")return *it;throw std::runtime_error("Missing Gain");}
Bytes chunk(AEffect*e){void*p=nullptr;const auto n=e->dispatcher(e,effGetChunk,0,0,&p,0);need(p&&n>=12,"Native chunk missing");return Bytes(static_cast<uint8_t*>(p),static_cast<uint8_t*>(p)+n);}

struct Screen {
 AEffect* effect=nullptr;std::array<float,7> cache{};int controls=0,displays=0;
 bool incomplete=false,wrongGainPublication=false,popupOpenAtRefresh=false;
 float expectedGain=.5f;
 void arm(AEffect*e,float expected){effect=e;controls=displays=0;incomplete=wrongGainPublication=popupOpenAtRefresh=false;expectedGain=expected;for(int i=0;i<7;++i)cache[size_t(i)]=e->getParameter(e,i);}
};
Screen* screen=nullptr;
VstIntPtr callback(AEffect*e,VstInt32 op,VstInt32 index,VstIntPtr,void*,float value){
 if(op==audioMasterVersion)return 2400;
 if(screen&&e==screen->effect){
  if(op==audioMasterAutomate&&index>=0&&index<7){screen->cache[size_t(index)]=value;++screen->controls;if(index==3&&!same(value,screen->expectedGain))screen->wrongGainPublication=true;}
  if(op==audioMasterUpdateDisplay){++screen->displays;for(int i=0;i<7;++i)screen->incomplete|=!same(screen->cache[size_t(i)],e->getParameter(e,i));screen->popupOpenAtRefresh|=e->getParameter(e,15)!=0||e->getParameter(e,16)!=0;}
 }
 return 0;
}
struct Native {
 void*library=nullptr;AEffect*e=nullptr;
 explicit Native(const char*path){library=dlopen(path,RTLD_NOW|RTLD_LOCAL);if(!library)throw std::runtime_error(dlerror());auto entry=reinterpret_cast<AEffect*(*)(audioMasterCallback)>(dlsym(library,"VSTPluginMain"));need(entry,"Native entry missing");e=entry(callback);need(e,"Native create failed");}
 ~Native(){if(e)e->dispatcher(e,effClose,0,0,nullptr,0);if(library)dlclose(library);}
};
// Pure unchanged-SDK Gain oracle. Unknown IDs have no effect. It has no audio
// implementation and is never processed. Parser failure may partially apply.
struct SdkGain : mpc::Plugin {
 SdkGain():Plugin(mpc::PluginInfo{}){addParam(mpc::floatParam("gain","Gain",-36,36,0,"dB",1));}
 void process(mpc::ProcessContext&)override{throw std::runtime_error("Audio forbidden");}
};
struct Report {
 uint64_t checks=0,failures=0,oldV1=0,oldV2=0,newV2=0,malformed=0,repairs=0;
 double maxOldV1=0,maxOldV2=0;std::vector<std::string> errors,rows;
 void check(bool ok,const std::string&name){++checks;if(!ok){++failures;if(errors.size()<40)errors.push_back(name);}}
 void save(const char*path)const{std::ofstream out(path);need(bool(out),"Cannot open report");out<<"{\n\"checks\":"<<checks<<",\"failures\":"<<failures<<",\"old_v1_cases\":"<<oldV1<<",\"old_v2_cases\":"<<oldV2<<",\"new_v2_exact_norm_cases\":"<<newV2<<",\"malformed_or_adversarial_cases\":"<<malformed<<",\"repair_eligible_cases\":"<<repairs<<",\"old_v1_max_plain_delta_db\":"<<std::setprecision(17)<<maxOldV1<<",\"old_v2_max_plain_delta_db\":"<<maxOldV2<<",\n\"errors\":[";for(size_t i=0;i<errors.size();++i)out<<(i?",":"")<<std::quoted(errors[i]);out<<"],\n\"cases\":[\n";for(size_t i=0;i<rows.size();++i)out<<(i?",\n":"")<<rows[i];out<<"\n]}\n";}
};

float unfused(float span,float n){volatile float product=span*n;return product-span*.5f;}
bool oldOnly(float p,float n){return std::isfinite(p)&&std::isfinite(n)&&n>=0&&n<=1&&(p==std::fma(48.f,n,-24.f)||p==unfused(48.f,n))&&p!=fatstackParameters::gainPlain(n)&&p!=unfused(72.f,n);}

// Each actual SDK invocation has a non-null owned buffer and positive size.
// This mirrors every SDK read bound before the call. It accepts a bounded
// early return (partial application), but excludes negative sizes/null buffers.
bool sdkReadsBounded(const Bytes&b){
 if(b.size()<12||std::memcmp(b.data(),"MPCP",4))return true;
 size_t p=4;const auto version=read32(b,p),n=read32(b,p);
 for(uint32_t k=0;k<n;++k){if(p>=b.size())return true;const size_t len=b[p++];if(len>b.size()-p||b.size()-p-len<4)return true;p+=len+4;if(version>=2){if(b.size()-p<4)return true;p+=4;}}
 return p<=b.size();
}
void loadCase(Report&r,Native&fresh,const Bytes&b,const std::string&name,bool expectedRepair,
              bool requireNorm=false,float wantedNorm=0,bool oldState=false,int version=2,float oldPlain=0){
 auto*e=fresh.e;e->setParameter(e,3,.123f);e->setParameter(e,15,1);e->setParameter(e,16,1);
 SdkGain oracle;oracle.setNormalised(0,.123f);
 need(sdkReadsBounded(b),"SDK read preflight failed");
 const bool sdkAccepted=oracle.internalLoadState(b.data(),b.size());
 const auto parsed=fatstackState::legacyGainRepair(b.data(),VstIntPtr(b.size()));
 r.check(parsed.apply==expectedRepair,name+": repair eligibility");
 float expected=oracle.getNormalised(0);if(sdkAccepted&&parsed.apply){expected=fatstackParameters::gainNormalised(parsed.plain);++r.repairs;}
 Screen local;local.arm(e,expected);screen=&local;
 const auto accepted=e->dispatcher(e,effSetChunk,0,VstIntPtr(b.size()),const_cast<uint8_t*>(b.data()),0);screen=nullptr;
 const float actual=e->getParameter(e,3);r.check(bool(accepted)==sdkAccepted,name+": SDK accept/partial behavior");r.check(same(actual,expected),name+": Gain equals SDK plus eligible repair");
 if(requireNorm)r.check(bits(actual)==bits(wantedNorm),name+": exact new normalized word");
 r.check(local.controls==(accepted?7:0)&&local.displays==(accepted?1:0),name+": complete UI publication count");
 r.check(!local.incomplete&&!local.wrongGainPublication&&!local.popupOpenAtRefresh,name+": corrected Gain published before UI refresh");
 if(accepted)r.check(e->getParameter(e,15)==0&&e->getParameter(e,16)==0,name+": loaded popups closed");
 const auto after=gain(chunk(e));double delta=0;
 if(oldState){delta=std::abs(double(after.plain)-oldPlain);r.check(std::isfinite(delta)&&delta<=2e-5,name+": old plain within 2e-5 dB");if(version==1){++r.oldV1;r.maxOldV1=std::max(r.maxOldV1,delta);}else{++r.oldV2;r.maxOldV2=std::max(r.maxOldV2,delta);}}
 std::ostringstream row;row<<"{\"name\":"<<std::quoted(name)<<",\"accepted\":"<<bool(accepted)<<",\"repair\":"<<parsed.apply<<",\"gain_normalized_word\":"<<bits(actual)<<",\"expected_normalized_word\":"<<bits(expected)<<",\"saved_plain_word\":"<<bits(after.plain)<<",\"old_plain_delta_db\":"<<std::setprecision(17)<<delta<<"}";r.rows.push_back(row.str());
}
uint32_t randomState=0x26122109u;
uint32_t randomWord(){randomState^=randomState<<13;randomState^=randomState>>17;randomState^=randomState<<5;return randomState;}
std::set<uint32_t> words(bool broad){
 std::set<uint32_t>w;
 for(float n:{0.f,.071f,.113f,.271f,.317f,.337f,.5f,.583f,.617f,.687f,.863f,.9082025289535522f,.911f,1.f})w.insert(bits(n));
 for(float db:{-36.f,-24.f,-23.7f,-18.f,-13.175999641418457f,-12.3f,-.001f,-.00021f,-.0002f,-.0001f,0.f,.0001f,.0002f,.00021f,.001f,3.171f,13.17f,18.f,23.7f,24.f,36.f}){const float n=(db+(broad?36.f:24.f))/(broad?72.f:48.f);if(n>=0&&n<=1)w.insert(bits(n));}
 for(uint32_t anchor:{0u,0x3f000000u,0x3f800000u})for(int d=-(broad?2048:64);d<=(broad?2048:64);++d){const int64_t b=int64_t(anchor)+d;if(b>=0&&b<=0x3f800000ll)w.insert(uint32_t(b));}
 for(int i=0;i<(broad?4096:256);++i)w.insert(randomWord()%0x3f800001u);
 if(broad)for(int i=0;i<1024;++i)w.insert(bits(float(double(randomWord())/4294967295.)));
 return w;
}
void defaults(Report&r,Native&old,Native&fresh){
 const std::vector<std::string> ids={"output","fatness","color","gain","oversampling","auto_gain","mix","meter_in_l","meter_in_r","meter_out_l","meter_out_r","clip_in_l","clip_in_r","clip_out_l","clip_out_r","ui_oversampling_menu","ui_mix_popup"};
 const auto a=parse(chunk(old.e)),b=parse(chunk(fresh.e));r.check(old.e->uniqueID==fresh.e->uniqueID,"stable UI20/UI21 UID");r.check(fresh.e->version==221,"UI21 native version 221");r.check(a.records.size()==17&&b.records.size()==17&&fresh.e->numParams==17,"17 parameter count");
 for(size_t i=0;i<ids.size()&&i<b.records.size()&&i<a.records.size();++i)r.check(a.records[i].id==ids[i]&&b.records[i].id==ids[i],"stable parameter ID/index "+ids[i]);
 r.check(b.records[4].plain==2&&b.records[5].plain==0&&b.records[6].plain==100,"defaults 4x AutoGainOff Mix100");r.check(gain(chunk(fresh.e)).plain==0&&fresh.e->getParameter(fresh.e,3)==.5f,"default Gain0");r.check(fresh.e->getParameter(fresh.e,15)==0&&fresh.e->getParameter(fresh.e,16)==0,"default popups closed");
}
void programs(Report&r,Native&fresh){auto*e=fresh.e;r.check(e->numPrograms==7,"seven factory programs");e->setParameter(e,0,.271f);for(int p=0;p<e->numPrograms;++p)for(int repeat=0;repeat<2;++repeat){e->setParameter(e,3,.9f);e->setParameter(e,15,1);e->setParameter(e,16,1);Screen local;local.arm(e,.5f);screen=&local;e->dispatcher(e,effSetProgram,0,p,nullptr,0);screen=nullptr;r.check(e->getParameter(e,3)==.5f&&gain(chunk(e)).plain==0,"factory/reselection Gain0");r.check(e->getParameter(e,0)==.271f,"factory preserves Output");r.check(local.controls==7&&local.displays==1&&!local.incomplete&&!local.wrongGainPublication&&!local.popupOpenAtRefresh,"factory UI complete before refresh");}}
void adversarial(Report&r,Native&fresh){
 State base;base.version=2;base.records={{"gain",std::fma(48.f,word(0x3f000001u),-24.f),word(0x3f000001u)}};
 auto test=[&](State s,const char*name,bool repair){++r.malformed;loadCase(r,fresh,encode(s),name,repair);};
 test(base,"old_fused_single",true);State x=base;x.records[0].plain=unfused(48.f,x.records[0].norm);test(x,"old_unfused_single",oldOnly(x.records[0].plain,x.records[0].norm));
 x=base;x.records.push_back({"unknown_future",std::numeric_limits<float>::quiet_NaN(),std::numeric_limits<float>::infinity()});test(x,"unknown_nonfinite_ignored",true);
 x=base;x.records.push_back({"gain",fatstackParameters::gainPlain(.617f),.617f});test(x,"duplicate_last_new_wins",false);
 x=base;x.records.push_back({"gain",std::fma(48.f,.271f,-24.f),.271f});test(x,"duplicate_last_old_wins",true);
 for(const auto& last:std::vector<Record>{{"gain",std::numeric_limits<float>::quiet_NaN(),.5f},{"gain",.0001f,std::numeric_limits<float>::quiet_NaN()},{"gain",std::numeric_limits<float>::infinity(),.5f},{"gain",.0001f,-1.f},{"gain",.0001f,2.f}}){x=base;x.records.push_back(last);test(x,("duplicate_invalid_last_"+std::to_string(r.malformed)).c_str(),false);}
 x=base;x.records[0]={"gain",0,.5f};test(x,"old_new_overlap_no_repair",false);
 x=base;x.records[0]={"gain",.0001f,.5f};test(x,"neither_mapping_no_repair",false);
 x=base;x.version=1;test(x,"v1_never_v2_repair",false);x=base;x.version=3;test(x,"unknown_version_no_repair",false);
 const auto full=encode(base);
 for(size_t cut=0;cut<full.size();++cut){Bytes b(full.begin(),full.begin()+cut);if(b.empty())b.push_back(0);++r.malformed;loadCase(r,fresh,b,"truncated_at_"+std::to_string(cut),false);}
 Bytes tooMany=full;for(int i=0;i<4;++i)tooMany[8+size_t(i)]=0xff;++r.malformed;loadCase(r,fresh,tooMany,"oversized_record_count",false);
 Bytes extra=full;extra[extra.size()-4]=16;++r.malformed;loadCase(r,fresh,extra,"truncated_extra_payload_sdk_accepts",false);
 r.check(!fatstackState::legacyGainRepair(nullptr,100).apply,"parser-only null buffer");r.check(!fatstackState::legacyGainRepair(full.data(),-1).apply,"parser-only negative size");
}
} // namespace audit
int main(int argc,char**argv){audit::Report report;try{audit::need(argc==4,"old-native new-native output-json");audit::Native old(argv[1]),fresh(argv[2]);audit::defaults(report,old,fresh);
 for(uint32_t w:audit::words(false)){old.e->setParameter(old.e,0,.271f);old.e->setParameter(old.e,1,.317f);old.e->setParameter(old.e,2,.113f);old.e->setParameter(old.e,3,audit::word(w));const auto saved=audit::chunk(old.e);const auto g=audit::gain(saved);for(int version:{1,2}){auto s=audit::parse(saved);s.version=uint32_t(version);audit::loadCase(report,fresh,audit::encode(s),"actual_UI20_v"+std::to_string(version)+"_n"+std::to_string(w),version==2&&audit::oldOnly(g.plain,g.norm),false,0,true,version,g.plain);}}
 for(uint32_t w:audit::words(true)){fresh.e->setParameter(fresh.e,3,audit::word(w));const auto saved=audit::chunk(fresh.e);audit::loadCase(report,fresh,saved,"new_UI21_v2_n"+std::to_string(w),false,true,audit::word(w));++report.newV2;}
 audit::adversarial(report,fresh);audit::programs(report,fresh);
 }catch(const std::exception&e){report.check(false,std::string("exception: ")+e.what());}
 if(argc==4)report.save(argv[3]);std::cout<<"checks="<<report.checks<<" failures="<<report.failures<<" oldv1="<<report.oldV1<<" oldv2="<<report.oldV2<<" newv2="<<report.newV2<<" malformed="<<report.malformed<<'\n';return report.failures?1:0;}
