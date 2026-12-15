// Independently authored evaluation-order probes. Coefficients are supplied
// from declared public RBJ/bilinear formulas, never proprietary implementation.
#include <cmath>
#include <cstddef>

struct State {
    float x1=0,x2=0,y1=0,y2=0,z1=0,z2=0;
    double dx1=0,dx2=0,dy1=0,dy2=0;
};

template<int Mode> inline double step(double input,const double* c,State& s) {
    const float x=static_cast<float>(input),b0=static_cast<float>(c[0]),b1=static_cast<float>(c[1]),
        b2=static_cast<float>(c[2]),a1=static_cast<float>(c[3]),a2=static_cast<float>(c[4]);
    float y=0;
    if constexpr(Mode==0) {
        y=(((b0*x+b1*s.x1)+b2*s.x2)-a1*s.y1)-a2*s.y2;
    } else if constexpr(Mode==1) {
        y=std::fma(-a2,s.y2,std::fma(-a1,s.y1,std::fma(b2,s.x2,std::fma(b1,s.x1,b0*x))));
    } else if constexpr(Mode==2) {
        y=static_cast<float>(double(b0)*x+double(b1)*s.x1+double(b2)*s.x2-double(a1)*s.y1-double(a2)*s.y2);
    } else if constexpr(Mode==3) {
        y=std::fma(b0,x,s.z1);
        s.z1=std::fma(b1,x,std::fma(-a1,y,s.z2));
        s.z2=std::fma(b2,x,-a2*y);
    } else if constexpr(Mode==4) {
        const float w=std::fma(-a2,s.z2,std::fma(-a1,s.z1,x));
        y=std::fma(b0,w,std::fma(b1,s.z1,b2*s.z2));
        s.z2=s.z1;s.z1=w;
    } else if constexpr(Mode==5) {
        const float feed=(b1==-2*b0 && b2==b0)
            ? b0*(std::fma(-2.f,s.x1,x)+s.x2)
            : std::fma(b0,x,std::fma(b1,s.x1,b2*s.x2));
        y=std::fma(-a2,s.y2,std::fma(-a1,s.y1,feed));
    } else if constexpr(Mode==6) {
        const double value=c[0]*input+c[1]*s.dx1+c[2]*s.dx2-c[3]*s.dy1-c[4]*s.dy2;
        s.dx2=s.dx1;s.dx1=input;s.dy2=s.dy1;s.dy1=value;
        return value;
    } else {
        const float feed=std::fma(b0,x,std::fma(b1,s.x1,b2*s.x2));
        const float feedback=std::fma(a1,s.y1,a2*s.y2);
        y=feed-feedback;
    }
    s.x2=s.x1;s.x1=x;s.y2=s.y1;s.y1=y;
    return y;
}

template<int Mode> void run(int frames,const float* input,float* output,const double* coefficients,
                            int stages,double gain,int gainPosition,int cycles) {
    State states[3][2];
    for(int cycle=0;cycle<cycles;++cycle)
        for(int n=0;n<frames;++n)
            for(int channel=0;channel<2;++channel) {
                double value=input[n*2+channel];
                for(int section=0;section<=stages;++section) {
                    if(section==gainPosition) {
                        if constexpr(Mode==6)value*=gain;
                        else value=static_cast<float>(static_cast<float>(value)*static_cast<float>(gain));
                    }
                    if(section<stages)value=step<Mode>(value,coefficients+section*5,states[section][channel]);
                }
                if(cycle+1==cycles)output[n*2+channel]=static_cast<float>(value);
            }
}

extern "C" __attribute__((visibility("default")))
void render(int frames,const float* input,float* output,const double* coefficients,
            int stages,double gain,int gainPosition,int cycles,int mode) {
    switch(mode) {
        case 0:run<0>(frames,input,output,coefficients,stages,gain,gainPosition,cycles);break;
        case 1:run<1>(frames,input,output,coefficients,stages,gain,gainPosition,cycles);break;
        case 2:run<2>(frames,input,output,coefficients,stages,gain,gainPosition,cycles);break;
        case 3:run<3>(frames,input,output,coefficients,stages,gain,gainPosition,cycles);break;
        case 4:run<4>(frames,input,output,coefficients,stages,gain,gainPosition,cycles);break;
        case 5:run<5>(frames,input,output,coefficients,stages,gain,gainPosition,cycles);break;
        case 6:run<6>(frames,input,output,coefficients,stages,gain,gainPosition,cycles);break;
        default:run<7>(frames,input,output,coefficients,stages,gain,gainPosition,cycles);break;
    }
}
