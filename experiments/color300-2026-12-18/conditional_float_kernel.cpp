#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <chrono>

static float value(uint32_t w) { float x;std::memcpy(&x,&w,4);return x; }
static uint32_t word(float x) { uint32_t w;std::memcpy(&w,&x,4);return w; }
static float graph(const float* c,float x,float x1,float x2,float y1,float y2,float bias) {
    volatile float z=x+bias;
    float y=c[0]*z;
    y=std::fma(c[1],x1,y);
    y=std::fma(c[2],x2,y);
    y=std::fma(-c[3],y1,y);
    return std::fma(-c[4],y2,y);
}
// Point rows [x,x1,x2,y1,y2,expected,bias]. Native exact Float word test.
extern "C" int search(const float* points,int n,const uint32_t* center,int radius,
                       uint64_t cap,double seconds,uint32_t* member,uint64_t* stats) {
    auto start=std::chrono::steady_clock::now();
    uint64_t count=0,ops=0;float c[5];uint32_t w[5];
    for(int d0=-radius;d0<=radius;++d0)for(int d1=-radius;d1<=radius;++d1)
    for(int d2=-radius;d2<=radius;++d2)for(int d3=-radius;d3<=radius;++d3)
    for(int d4=-radius;d4<=radius;++d4) {
        if(count>=cap) { stats[0]=count;stats[1]=ops;return -2; }
        if((count&0x3ffff)==0 && std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()>=seconds)
            { stats[0]=count;stats[1]=ops;return -1; }
        int delta[5]={d0,d1,d2,d3,d4};
        for(int k=0;k<5;++k){w[k]=uint32_t(int64_t(center[k])+delta[k]);c[k]=value(w[k]);}
        ++count;
        double a1=c[3],a2=c[4];
        if(!(1+a1+a2>0 && 1-a1+a2>0 && 1-a2>0 && 1+a2>0))continue;
        bool pass=true;
        for(int j=0;j<n;++j) {
            const float* p=points+7*j;++ops;
            float y=graph(c,p[0],p[1],p[2],p[3],p[4],p[6]);
            if(word(y)!=word(p[5])){pass=false;break;}
        }
        if(pass){std::copy(w,w+5,member);stats[0]=count;stats[1]=ops;return 1;}
    }
    stats[0]=count;stats[1]=ops;return 0;
}
extern "C" void point_eval(const float* points,int n,const uint32_t* words,float* out) {
    float c[5];for(int k=0;k<5;++k)c[k]=value(words[k]);
    for(int j=0;j<n;++j){const float* p=points+7*j;out[j]=graph(c,p[0],p[1],p[2],p[3],p[4],p[6]);}
}
extern "C" void replay(const float* x,int n,const uint32_t* words,const float* state,
                         const float* biases,float* out) {
    float c[5];for(int k=0;k<5;++k)c[k]=value(words[k]);
    float x1=state[0],x2=state[1],y1=state[2],y2=state[3];
    for(int j=0;j<n;++j){float y=graph(c,x[j],x1,x2,y1,y2,biases[j]);out[j]=y;x2=x1;x1=x[j];y2=y1;y1=y;}
}
// Wider invertible integer-coordinate box following the weak fit direction.
// This is still explicitly bounded, not a global coefficient enclosure.
extern "C" int search_coupled(const float* points,int n,const uint32_t* center,
                              const int* radius,uint64_t cap,double seconds,
                              uint32_t* member,uint64_t* stats) {
    auto start=std::chrono::steady_clock::now();uint64_t count=0,ops=0;
    float c[5];uint32_t w[5];
    for(int d0=-radius[0];d0<=radius[0];++d0)
    for(int d1=-radius[1];d1<=radius[1];++d1)
    for(int d2=-radius[2];d2<=radius[2];++d2)
    for(int d3=-radius[3];d3<=radius[3];++d3)
    for(int d4=-radius[4];d4<=radius[4];++d4) {
        if(count>=cap){stats[0]=count;stats[1]=ops;return -2;}
        if((count&0x3ffff)==0 && std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()>=seconds)
            {stats[0]=count;stats[1]=ops;return -1;}
        w[0]=uint32_t(int64_t(center[0])+d0);
        w[3]=uint32_t(int64_t(center[3])+d1);
        w[1]=uint32_t(int64_t(w[3])+int64_t(center[1])-center[3]+d4);
        w[4]=uint32_t(int64_t(center[4])+2*d1+d2);
        w[2]=uint32_t(int64_t(w[4])+int64_t(center[2])-center[4]-2*d0+d3);
        for(int k=0;k<5;++k)c[k]=value(w[k]);++count;
        double a1=c[3],a2=c[4];
        if(!(1+a1+a2>0 && 1-a1+a2>0 && 1-a2>0 && 1+a2>0))continue;
        bool pass=true;
        for(int j=0;j<n;++j){const float* p=points+7*j;++ops;
            float y=graph(c,p[0],p[1],p[2],p[3],p[4],p[6]);
            if(word(y)!=word(p[5])){pass=false;break;}}
        if(pass){std::copy(w,w+5,member);stats[0]=count;stats[1]=ops;return 1;}
    }
    stats[0]=count;stats[1]=ops;return 0;
}
