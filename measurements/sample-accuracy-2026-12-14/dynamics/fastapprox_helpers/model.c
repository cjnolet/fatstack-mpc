#include "portable.c"
#include <stddef.h>
void model_predict_scaled(size_t n,const double *measure,const double *detector,double *out,const double *p,int gain_mode,int state_mode,double state_scale){
 double attack=p[0],release=p[1],exponent=p[2],scale=p[3],total=p[4];
 float da=(float)(1-attack),dr=(float)(1-release),aa=1-da,ar=1-dr;
 double envelope=0;
 for(size_t i=0;i<2*n;i++){
  size_t j=i%n;
  double level=detector[j]*state_scale;
  if(state_mode==0)envelope+=(level>envelope?attack:release)*(level-envelope);
  else if(state_mode==1){float a=level>envelope?aa:ar;envelope=(float)((float)envelope+a*((float)level-(float)envelope));}
  else if(state_mode==2){float d=level>envelope?da:dr,a=1-d;envelope=(float)(d*(float)envelope+a*(float)level);}
  else if(state_mode==3){float d=level>envelope?da:dr;envelope=(float)(d*((float)envelope-(float)level)+(float)level);}
  else if(state_mode==4){float d=level>envelope?da:dr;envelope=fmaf(d,(float)envelope-(float)level,(float)level);}
  else{float a=level>envelope?aa:ar;envelope=fmaf(a,(float)level-(float)envelope,(float)envelope);}
  if(i<n)continue;
  double e=envelope/state_scale*scale;
  double gain;
  if(e<=1)gain=1;
  else if(gain_mode==0)gain=pow(e,-exponent);
  else if(gain_mode==1)gain=powf((float)e,-(float)exponent);
  else if(gain_mode==2)gain=portable_pow((float)e,-(float)exponent);
  else if(gain_mode==3)gain=portable_pow(1.f/(float)e,(float)exponent);
  else if(gain_mode==4)gain=1.f/portable_pow((float)e,(float)exponent);
  else gain=expf(-(float)exponent*logf((float)e));
  out[j]=measure[j]*total*gain;
 }
}

void model_predict(size_t n,const double *measure,const double *detector,double *out,const double *p,int gain_mode,int state_mode){model_predict_scaled(n,measure,detector,out,p,gain_mode,state_mode,1.);}
