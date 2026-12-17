#include <vector>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdint>
#include <cstring>
extern "C" int render_original(int,const float*,float*,const float*,int,const int*,const float*,int,double);
extern "C" int render_schedule(int,const float*,float*,const float*,int,const int*,const float*,int,double);
int main(){
    uint64_t words=0;int cases=0;
    for(int rate:{44100,48000,96000,192000,384000})for(double seconds:{.005,.02,.08,.18,.75})
    for(int block:{32,127,128})for(int scenario=0;scenario<4;++scenario){
        const int prefix=int(seconds*rate)+1,active=int(std::round(.12*rate)),frames=prefix+int(std::round(.14*rate));
        std::vector<float> input(size_t(frames)*2),a(input.size()),b(input.size());
        const float left[]={.25f,.25f,-.25f,-.25f},right[]={.1875f,-.1875f,.1875f,-.1875f};
        for(int i=0;i<active;++i){input[size_t(prefix+i)*2]=left[i%4];input[size_t(prefix+i)*2+1]=right[i%4];}
        const std::array<float,4> initial={.8f,0.f,.25f,.5f};
        std::vector<int> events={prefix};std::vector<float> values={.8f,1.f,.25f,0.f};
        if(scenario){
            const int quiet=int(std::round(.05*rate));const float scale=(scenario==2?.000002f:.00002f)/.25f;
            for(int i=0;i<quiet;++i){input[size_t(prefix+i)*2]*=scale;input[size_t(prefix+i)*2+1]*=scale;}
            if(scenario==3){events.push_back(prefix+int(std::round(.025*rate)));values.insert(values.end(),{.8f,.45f,.25f,0.f});}
            events.push_back(prefix+quiet);values.insert(values.end(),{.8f,scenario==3?.45f:1.f,.25f,0.f});
        }
        const int ra=render_original(frames,input.data(),a.data(),initial.data(),int(events.size()),events.data(),values.data(),block,rate);
        const int rb=render_schedule(frames,input.data(),b.data(),initial.data(),int(events.size()),events.data(),values.data(),block,rate);
        if(ra||rb||std::memcmp(a.data(),b.data(),a.size()*sizeof(float))){
            std::printf("FAIL rate%d prefix%d block%d scenario%d\n",rate,prefix,block,scenario);return 1;
        }
        words+=a.size();++cases;
    }
    std::printf("PASS sanitized full processors: cases=%d words=%llu; distinct class identities\n",cases,(unsigned long long)words);
}
