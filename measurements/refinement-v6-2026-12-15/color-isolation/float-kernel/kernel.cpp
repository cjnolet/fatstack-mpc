// Independent bounded evaluation of the chained float-DFI/FMA hypothesis.
#include <cmath>
#include <algorithm>

struct State { float x1=0,x2=0,y1=0,y2=0; };
inline float step(float x,const float* c,State& s) {
    const float y=std::fma(-c[4],s.y2,std::fma(-c[3],s.y1,
                  std::fma(c[2],s.x2,std::fma(c[1],s.x1,c[0]*x))));
    s.x2=s.x1;s.x1=x;s.y2=s.y1;s.y1=y;
    return y;
}
extern "C" __attribute__((visibility("default")))
void render(int count,const float* input,float* output,const float* coefficients) {
    State s;
    for(int n=0;n<count;++n)output[n]=step(input[n],coefficients,s);
}
extern "C" __attribute__((visibility("default")))
void score(int candidates,int frames,const float* coefficients,const double* targets,
           const float* amplitudes,double* scores) {
    for(int id=0;id<candidates;++id) {
        double maximum=0,sum=0;
        for(int a=0;a<2;++a) {
            State s;
            for(int n=0;n<frames;++n) {
                const float y=step(n==0?amplitudes[a]:0.f,coefficients+id*5,s);
                const double error=double(y)-targets[a*frames+n];
                maximum=std::max(maximum,std::abs(error));sum+=error*error;
            }
        }
        scores[id*2]=maximum;scores[id*2+1]=std::sqrt(sum/(2*frames));
    }
}
