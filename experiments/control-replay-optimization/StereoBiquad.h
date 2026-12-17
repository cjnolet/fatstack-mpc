#pragma once
#include <cmath>

// Each lane keeps the original scalar expression and update order. Coefficient
// access is pure; state/coefficient writes are private until this block returns.
namespace stereoBiquad {
#if defined(__clang__) && __has_builtin(__builtin_elementwise_fma)
typedef float Float2 __attribute__((ext_vector_type(2)));
template<class CoeffAt> inline void measured(Biquad& l,Biquad& r,
        const double* il,const double* ir,double* ol,double* or_,int count,CoeffAt coeff){
    if(count<2){
        if(count==1){l.c=r.c=coeff(0);ol[0]=l.processMeasured(float(il[0]));or_[0]=r.processMeasured(float(ir[0]));}
        return;
    }
    Float2 x1={float(l.x1),float(r.x1)},x2={float(l.x2),float(r.x2)};
    Float2 y1={float(l.y1),float(r.y1)},y2={float(l.y2),float(r.y2)};
    for(int n=0;n<count;++n){
        const auto c=coeff(n);
        const Float2 x={float(il[n]),float(ir[n])};
        const Float2 b0={float(c.b0),float(c.b0)},b1={float(c.b1),float(c.b1)},b2={float(c.b2),float(c.b2)};
        const Float2 a1={-float(c.a1),-float(c.a1)},a2={-float(c.a2),-float(c.a2)};
        Float2 y=b0*x;
        y=__builtin_elementwise_fma(b1,x1,y);
        y=__builtin_elementwise_fma(b2,x2,y);
        y=__builtin_elementwise_fma(a1,y1,y);
        y=__builtin_elementwise_fma(a2,y2,y);
        if(std::isfinite(y[0])&&std::isfinite(y[1])){
            x2=x1;x1=x;y2=y1;y1=y;
        }else{
            for(int ch=0;ch<2;++ch){
                if(std::isfinite(y[ch])){x2[ch]=x1[ch];x1[ch]=x[ch];y2[ch]=y1[ch];y1[ch]=y[ch];}
                else{x1[ch]=x2[ch]=y1[ch]=y2[ch]=0.f;y[ch]=0.f;}
            }
        }
        ol[n]=y[0];or_[n]=y[1];
    }
    l.x1=x1[0];r.x1=x1[1];l.x2=x2[0];r.x2=x2[1];
    l.y1=y1[0];r.y1=y1[1];l.y2=y2[0];r.y2=y2[1];
    l.c=r.c=coeff(count-1);
}
#if defined(__aarch64__) || defined(__x86_64__)
typedef double Double2 __attribute__((ext_vector_type(2)));
inline Double2 calculate(Double2 x,Double2 x1,Double2 x2,Double2 y1,Double2 y2,const Coefficients& c){
    const Double2 b0={c.b0,c.b0},b1={c.b1,c.b1},b2={c.b2,c.b2};
    const Double2 a1={-c.a1,-c.a1},a2={-c.a2,-c.a2};
    Double2 y=__builtin_elementwise_fma(b0,x,b1*x1);
    y=__builtin_elementwise_fma(b2,x2,y);
    y=__builtin_elementwise_fma(a1,y1,y);
    return __builtin_elementwise_fma(a2,y2,y);
}
template<class CoeffAt> inline void general(Biquad& l,Biquad& r,
        const double* il,const double* ir,double* ol,double* or_,int count,CoeffAt coeff,bool unityAware){
    if(count<1)return;
    Double2 x1={l.x1,r.x1},x2={l.x2,r.x2},y1={l.y1,r.y1},y2={l.y2,r.y2};
    for(int n=0;n<count;++n){
        const auto c=coeff(n);const Double2 x={il[n],ir[n]};Double2 y,nextY2=y1;
        if(unityAware&&c.b0==1.&&c.b1==c.a1&&c.b2==c.a2){
            const auto mask=(x1==y1)&(x2==y2);
            if(mask[0]&&mask[1]){y=x;nextY2=x1;}
            else{const Double2 filtered=calculate(x,x1,x2,y1,y2,c);y=mask?x:filtered;nextY2=mask?x1:y1;}
        }else y=calculate(x,x1,x2,y1,y2,c);
        x2=x1;x1=x;y2=nextY2;y1=y;ol[n]=y[0];or_[n]=y[1];
    }
    l.x1=x1[0];r.x1=x1[1];l.x2=x2[0];r.x2=x2[1];
    l.y1=y1[0];r.y1=y1[1];l.y2=y2[0];r.y2=y2[1];l.c=r.c=coeff(count-1);
}
#endif
#endif
}
