#include <math.h>
#include "fastexp.h"
#include "fastpow.h"
static void coeff(double rate,double f,double db,double bw,int calc,int amp,float out[5]){
 double w=6.2831853071795864769*f/rate,s=sin(w),c=cos(w),A=pow(10.,db/40.),alpha=s*sinh(log(2.)/2*bw*w/s),a0;
 if(amp==1)A=fastpow2((float)db*.08304820237218406f);
 if(amp==2)A=sqrtf(fastpow2((float)db*.16609640474436812f));
 if(amp==3)A=fastpow(10.f,(float)db*.025f);
 if(calc){float wf=(float)(6.2831853071795864769*f/rate),sf=sinf(wf),cf=cosf(wf),af=(float)A,alf=sf*sinhf((float)log(2.)*.5f*(float)bw*wf/sf),scale=1.f/(1.f+alf/af);out[0]=(1.f+alf*af)*scale;out[1]=-2.f*cf*scale;out[2]=(1.f-alf*af)*scale;out[3]=out[1];out[4]=(1.f-alf/af)*scale;return;}
 a0=1+alpha/A;out[0]=(1+alpha*A)/a0;out[1]=-2*c/a0;out[2]=(1-alpha*A)/a0;out[3]=out[1];out[4]=(1-alpha/A)/a0;
}
void fl_control(float rate,float fc,float db,float bw,int precision,int calc,int amp,int interp,int alpha_mode,float*out){
 double fs=40,gs=0,a=1-exp(-1/(.01*rate));float af=(float)a, cs[5]={1,0,0,0,0},target[5]={1,0,0,0,0},delta[5]={0,0,0,0,0};
 float decay=rate==44100.f?.99773406982421875f:rate==48000.f?.997920989990234375f:.99896240234375f;
 if(alpha_mode==1)a=af=1.f-fastexp(-1.f/(.01f*rate));
 if(alpha_mode==2)a=af=1.f-expf(-1.f/(.01f*rate));
 if(alpha_mode==3)a=af=1-exp(-1/(.01*44100));
 for(int n=0;n<131072;n++){
  if(precision==2){float fnext=fmaf(decay,(float)fs-fc,fc),gnext=fmaf(decay,(float)gs-db,db);fs=fnext==(float)fs?fc:fnext;gs=gnext==(float)gs?db:gnext;}
  else if(precision){fs=(float)((float)fs+af*(fc-(float)fs));gs=(float)((float)gs+af*(db-(float)gs));}
  else {fs+=a*(fc-fs);gs+=a*(db-gs);}
  if((n&31)==0){coeff(rate,fs,gs,bw,calc,amp,target);for(int i=0;i<5;i++)delta[i]=(target[i]-cs[i])*(1.f/32.f);}
  for(int i=0;i<5;i++){
   if(interp==0)cs[i]+=delta[i];
   if(interp==1)cs[i]+=(target[i]-cs[i])*(1.f/32.f);
   if(interp==2)cs[i]=target[i];
  }
 }
 for(int i=0;i<5;i++)out[i]=cs[i];out[5]=fs;out[6]=gs;
}
