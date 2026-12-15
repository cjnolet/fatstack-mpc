#include "portable.c"
#include <stddef.h>
void makeup_curve(size_t n,const double *targets,double *out,double alpha,int domain,int state_mode,int coefficient_mode){
 float af=(float)alpha,df=1.f-(float)alpha;
 if(coefficient_mode==1){df=(float)(1-alpha);af=1-df;}
 double state=domain==1?1:domain==2?portable_db(1):0;
 float sf=(float)state;
 for(size_t i=0;i<n;i++){
  double target=targets[i];
  if(domain==1)target=1+39*target;
  if(domain==2)target=portable_db((float)(1+39*target));
  if(state_mode==0){state+=alpha*(target-state);sf=(float)state;}
  else{
   float tf=(float)target;
   if(state_mode==1)sf=sf+af*(tf-sf);
   if(state_mode==2)sf=df*(sf-tf)+tf;
   if(state_mode==3)sf=df*sf+af*tf;
   if(state_mode==4)sf=fmaf(af,tf-sf,sf);
   if(state_mode==5)sf=fmaf(df,sf-tf,tf);
   state=sf;
  }
  float db;
  if(domain==0)db=1.f+39.f*sf;
  if(domain==1)db=sf;
  if(domain==2){out[i]=state/portable_db(1);continue;}
  out[i]=portable_db(db)/portable_db(1);
 }
}
void makeup_scaled_curve(size_t n,const double *targets,double *out,double alpha,float scale,float offset,int state_mode,int coefficient_mode,int snap){
 float af=(float)alpha,df=1.f-(float)alpha;
 if(coefficient_mode==1){df=(float)(1-alpha);af=1-df;}
 float sf=offset;
 for(size_t i=0;i<n;i++){
  float tf=offset+scale*(float)targets[i],old=sf;
  if(state_mode==1)sf=sf+af*(tf-sf);
  if(state_mode==2)sf=df*(sf-tf)+tf;
  if(state_mode==3)sf=df*sf+af*tf;
  if(state_mode==4)sf=fmaf(af,tf-sf,sf);
  if(state_mode==5)sf=fmaf(df,sf-tf,tf);
  if(snap&&sf==old)sf=tf;
  out[i]=portable_db(1.f+39.f*((sf-offset)/scale))/portable_db(1);
 }
}
void makeup_db_curve(size_t n,const double *targets,double *out,float decay,int direct){
 float sf=1;
 for(size_t i=0;i<n;i++){
  float tf=1.f+39.f*(float)targets[i],old=sf;
  sf=fmaf(decay,sf-tf,tf);
  if(sf==old)sf=tf;
  float db=direct?sf:1.f+39.f*((sf-1.f)/39.f);
  out[i]=portable_db(db)/portable_db(1);
 }
}
