
#include <math.h>
#include "fasttrig.h"
__attribute__((visibility("default"))) float trig(float x,int operation,int variant){
 if(operation==0){switch(variant){case 0:return sinf(x);case 1:return fastsin(x);case 2:return fastsinfull(x);case 3:return fastersin(x);default:return fastersinfull(x);}}
 if(operation==1){switch(variant){case 0:return cosf(x);case 1:return fastcos(x);case 2:return fastcosfull(x);case 3:return fastercos(x);default:return fastercosfull(x);}}
 switch(variant){case 0:return tanf(x);case 1:return fasttan(x);case 2:return fasttanfull(x);case 3:return fastertan(x);default:return fastertanfull(x);}
}
