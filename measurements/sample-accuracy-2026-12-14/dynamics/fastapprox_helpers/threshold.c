#include "portable.c"
float threshold_plateau(float target,float coefficient,int mode){
 float state=1,decay=1-coefficient;
 for(int i=0;i<200000;i++){
  float old=state;
  if(mode==0)state=state+coefficient*(target-state);
  else if(mode==1)state=decay*(state-target)+target;
  else if(mode==2)state=decay*state+coefficient*target;
  else if(mode==3)state=fmaf(coefficient,target-state,state);
  else state=fmaf(decay,state-target,target);
  if(state==old)break;
 }
 return state;
}
