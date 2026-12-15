#include "fastexp.h"
#include "fastlog.h"
#include "fastpow.h"
float fa_exp2(float p){return fastpow2(p);}
float fa_exp(float p){return fastexp(p);}
float fa_log2(float p){return fastlog2(p);}
float fa_log(float p){return fastlog(p);}
float fa_pow(float x,float p){return fastpow(x,p);}
float fa_faster_exp2(float p){return fasterpow2(p);}
float fa_faster_exp(float p){return fasterexp(p);}
float fa_db_exp2(float d){return fastpow2(d*0.16609640474436812f);}
float fa_db_exp(float d){return fastexp(d*0.11512925464970228f);}
float fa_db_pow(float d){return fastpow(10.f,d*.05f);}
float fa_db_split(float d){return fastpow2((d*.05f)*3.321928094887362f);}
float fa_env(float ms,float rate){return fastexp(-1.f/(.001f*ms*rate));}
