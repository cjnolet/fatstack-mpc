#include <juce_audio_utils/juce_audio_utils.h>
#include "mpc_vst2_abi.h"
#include <dlfcn.h>
#include <cmath>
#include <cstring>
#include <iostream>
#include <stdexcept>
#include <vector>

using juce::var;
static void need(bool c, const char* m) { if (!c) throw std::runtime_error(m); }
static var obj() { return var(new juce::DynamicObject); }
static void put(var& v, const char* k, var x) { v.getDynamicObject()->setProperty(k, x); }
static var json(const juce::File& p) { return juce::JSON::parse(p.loadFileAsString()); }
static void write(const juce::File& p, const var& v) { need(p.replaceWithText(juce::JSON::toString(v)), "Cannot write report"); }
static int64_t word(float f) { uint32_t b; std::memcpy(&b,&f,4); return b; }
static VstIntPtr callback(AEffect*, VstInt32 op,VstInt32,VstIntPtr,void*,float) { return op==audioMasterVersion?2400:0; }
static std::vector<uint8_t> chunk(AEffect* e) {
    void* p=nullptr; auto n=e->dispatcher(e,effGetChunk,0,0,&p,0); need(p&&n>=12,"Invalid saved chunk");
    return {static_cast<uint8_t*>(p),static_cast<uint8_t*>(p)+n};
}
static uint32_t u32(const std::vector<uint8_t>& b,size_t& p) {
    need(p+4<=b.size(),"Truncated chunk"); uint32_t x=0;for(int k=0;k<4;++k)x|=uint32_t(b[p++])<<(8*k);return x;
}
static float f32(const std::vector<uint8_t>& b,size_t& p) { auto w=u32(b,p);float f;std::memcpy(&f,&w,4);return f; }
struct Saved { float plain=0, norm=0; var parameters; };
static Saved parse(const std::vector<uint8_t>& b) {
    need(std::memcmp(b.data(),"MPCP",4)==0,"Bad chunk magic");size_t p=4;auto version=u32(b,p),n=u32(b,p);Saved s;s.parameters=obj();
    for(uint32_t i=0;i<n;++i) { need(p<b.size(),"Missing id");auto l=b[p++];need(p+l<=b.size(),"Bad id");std::string id(reinterpret_cast<const char*>(b.data()+p),l);p+=l;float plain=f32(b,p),norm=version>=2?f32(b,p):-1;
        put(s.parameters,id.c_str(),plain);if(id=="gain"){s.plain=plain;s.norm=norm;}
    }return s;
}
static std::vector<uint8_t> v1(const std::vector<uint8_t>& b) {
    std::vector<uint8_t> out={'M','P','C','P',1,0,0,0};size_t p=4;need(u32(b,p)==2,"Expected v2");size_t npos=p;auto n=u32(b,p);out.insert(out.end(),b.begin()+npos,b.begin()+p);
    for(uint32_t i=0;i<n;++i){size_t start=p;need(p<b.size(),"Bad v2");p+=1+b[p];need(p+8<=b.size(),"Bad v2 data");out.insert(out.end(),b.begin()+start,b.begin()+p+4);p+=8;}
    out.insert(out.end(),b.begin()+p,b.end());return out;
}
struct Native {
    void* lib=nullptr;AEffect* effect=nullptr;
    Native(const char* path){lib=dlopen(path,RTLD_NOW|RTLD_LOCAL);need(lib,"Cannot load native");auto f=reinterpret_cast<AEffect*(*)(audioMasterCallback)>(dlsym(lib,"VSTPluginMain"));need(f,"Missing entry");effect=f(callback);need(effect,"Missing effect");}
    ~Native(){if(effect)effect->dispatcher(effect,effClose,0,0,nullptr,0);if(lib)dlclose(lib);}
};
static var sdk(const char* oldpath,const char* newpath,const juce::File& plan) {
    Native old(oldpath),fresh(newpath);auto* a=old.effect;auto* b=fresh.effect;var report=obj();
    put(report,"old_uid",int(a->uniqueID));put(report,"new_uid",int(b->uniqueID));put(report,"old_version",int(a->version));put(report,"new_version",int(b->version));
    put(report,"old_parameter_count",a->numParams);put(report,"new_parameter_count",b->numParams);juce::Array<var> rows;
    auto cases=json(plan);for(auto item:*cases.getArray()) {
        float n=float(double(item["normalized"]));a->setParameter(a,0,.271f);a->setParameter(a,1,.317f);a->setParameter(a,2,.113f);a->setParameter(a,3,n);auto saved=chunk(a);auto prior=parse(saved);
        for(int version:{1,2}) {auto bytes=version==1?v1(saved):saved;b->setParameter(b,3,.123f);auto ok=b->dispatcher(b,effSetChunk,0,VstIntPtr(bytes.size()),bytes.data(),0);need(ok==1,"State rejected");auto after=parse(chunk(b));
            var row=obj();put(row,"case",item["name"]);put(row,"chunk_version",version);put(row,"old_plain",prior.plain);put(row,"old_norm",prior.norm);put(row,"old_norm_word",word(prior.norm));put(row,"new_plain",after.plain);put(row,"new_norm",after.norm);put(row,"new_norm_word",word(after.norm));put(row,"plain_delta",double(after.plain)-prior.plain);put(row,"old_parameters",prior.parameters);put(row,"new_parameters",after.parameters);rows.add(row);
        }
    }
    juce::Array<var> programs;for(int i=0;i<b->numPrograms;++i){b->dispatcher(b,effSetProgram,0,i,nullptr,0);auto s=parse(chunk(b));var r=obj();put(r,"index",i);put(r,"gain_plain",s.plain);put(r,"gain_normalized",s.norm);programs.add(r);}
    put(report,"cases",rows);put(report,"factory_programs",programs);return report;
}
static std::unique_ptr<juce::XmlElement> ownXml(const juce::MemoryBlock& data) {
    auto outer=juce::AudioProcessor::getXmlFromBinary(data.getData(),int(data.getSize()));need(outer!=nullptr,"Cannot decode host XML");
    if(outer->hasTagName("FATSTACK"))return outer;
    auto* c=outer->getChildByName("IComponent");need(c,"Missing component");juce::MemoryBlock inner;need(inner.fromBase64Encoding(c->getAllSubText()),"Cannot decode component");
    std::string text(static_cast<const char*>(inner.getData()),inner.getSize());auto start=text.find("<FATSTACK");need(start!=std::string::npos,"Missing owned FATSTACK XML");auto end=text.find("/>",start);need(end!=std::string::npos,"Bad own XML");return juce::XmlDocument::parse(juce::String::fromUTF8(text.data()+start,int(end+2-start)));
}
static var desktop(const char* bundle,const juce::File& plan,const juce::File& stateDir,bool save) {
    juce::VST3PluginFormat format;juce::OwnedArray<juce::PluginDescription> ds;format.findAllTypesForFile(ds,bundle);need(ds.size()==1,"Expected one plugin");juce::String error;auto p=format.createInstanceFromDescription(*ds[0],48000,128,error);need(p!=nullptr,"Cannot instantiate VST3");
    var report=obj();put(report,"description",ds[0]->createXml()->toString());put(report,"version",ds[0]->version);put(report,"unique_id",ds[0]->uniqueId);put(report,"program_count",p->getNumPrograms());juce::Array<var> ids;
    for(auto* q:p->getParameters()){var id=obj();put(id,"name",q->getName(256));if(auto* h=dynamic_cast<juce::HostedAudioProcessorParameter*>(q))put(id,"id",h->getParameterID());ids.add(id);}put(report,"parameters",ids);
    juce::AudioProcessorParameter* gain=nullptr;for(auto* q:p->getParameters())if(q->getName(256)=="Gain")gain=q;need(gain,"Missing Gain");juce::Array<var> rows;juce::MemoryBlock initial;p->getStateInformation(initial);put(report,"fresh_default_gain_plain",ownXml(initial)->getDoubleAttribute("gain"));put(report,"fresh_default_gain_normalized",gain->getValue());
    auto cases=json(plan);for(auto item:*cases.getArray()) {
        auto path=stateDir.getChildFile(item["name"].toString()+".bin");juce::MemoryBlock data;
        if(save){for(auto* q:p->getParameters()){auto name=q->getName(256);if(name=="Output")q->setValueNotifyingHost(.271f);if(name=="Fatness")q->setValueNotifyingHost(.317f);if(name=="Color")q->setValueNotifyingHost(.113f);}gain->setValueNotifyingHost(float(double(item["normalized"])));p->getStateInformation(data);need(path.replaceWithData(data.getData(),data.getSize()),"Cannot save state");}
        else {need(path.loadFileAsData(data),"Cannot load saved state");gain->setValueNotifyingHost(.123f);p->setStateInformation(data.getData(),int(data.getSize()));}
        auto before=ownXml(data);juce::MemoryBlock after;p->getStateInformation(after);auto xml=ownXml(after);var row=obj();put(row,"case",item["name"]);put(row,"source_plain",before->getDoubleAttribute("gain"));put(row,"result_plain",xml->getDoubleAttribute("gain"));put(row,"plain_delta",xml->getDoubleAttribute("gain")-before->getDoubleAttribute("gain"));put(row,"result_normalized",gain->getValue());put(row,"result_norm_word",word(gain->getValue()));put(row,"source_xml",before->toString());put(row,"result_xml",xml->toString());
        juce::Array<var> repeat;for(int i=0;i<5;++i){p->setStateInformation(after.getData(),int(after.getSize()));p->getStateInformation(after);repeat.add(ownXml(after)->getDoubleAttribute("gain"));}put(row,"five_repeated_plain_recalls",repeat);rows.add(row);
    }
    juce::Array<var> programs;for(int i=0;i<p->getNumPrograms();++i){p->setCurrentProgram((i+1)%p->getNumPrograms());p->setCurrentProgram(i);juce::MemoryBlock s;p->getStateInformation(s);var r=obj();put(r,"index",i);put(r,"gain_plain",ownXml(s)->getDoubleAttribute("gain"));put(r,"gain_normalized",gain->getValue());programs.add(r);}put(report,"factory_programs",programs);put(report,"cases",rows);return report;
}
int main(int argc,char**argv){juce::ScopedJuceInitialiser_GUI gui;try{need(argc==6,"mode old-or-bundle new-or-plan plan-or-states output");var r;if(std::string(argv[1])=="sdk")r=sdk(argv[2],argv[3],juce::File(argv[4]));else r=desktop(argv[2],juce::File(argv[3]),juce::File(argv[4]),std::string(argv[1])=="desktop-save");write(juce::File(argv[5]),r);return 0;}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}}
