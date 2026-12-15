/*
 * Copyright (c) 2011, Paul Mineiro
 * All rights reserved.
 *
 * Redistribution and use in source and binary forms, with or without
 * modification, are permitted provided that the following conditions
 * are met:
 *
 *   * Redistributions of source code must retain the above copyright notice,
 *     this list of conditions and the following disclaimer.
 *   * Redistributions in binary form must reproduce the above copyright notice,
 *     this list of conditions and the following disclaimer in the documentation
 *     and/or other materials provided with the distribution.
 *   * Neither the name of Paul Mineiro nor the names of its contributors
 *     may be used to endorse or promote products derived from this software
 *     without specific prior written permission.
 *
 * THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
 * AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
 * IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE
 * ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE
 * LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR
 * CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF
 * SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS
 * INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN
 * CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE)
 * ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF
 * THE POSSIBILITY OF SUCH DAMAGE.
 */
/* Explicit evaluation order of public fastapprox; see accompanying COPYING. */
#include <math.h>
#include <stdint.h>
#include <string.h>
static float from_bits(uint32_t i){float f;memcpy(&f,&i,4);return f;}
static uint32_t to_bits(float f){uint32_t i;memcpy(&i,&f,4);return i;}
float portable_exp2(float p){
 float offset=p<0.f?1.f:0.f;
 float clipp=p < -126.f ? -126.f : p;
 float z=(clipp-truncf(clipp))+offset;
 float base=clipp+121.2740575f;
 float curved=fmaf(z,-1.49012907f,base);
 float value=curved+27.7280233f/(4.84252568f-z);
 return from_bits((uint32_t)(value*8388608.f));
}
float portable_log2(float x){
 uint32_t vx=to_bits(x);
 float mx=from_bits((vx&0x007fffff)|0x3f000000);
 float y=(float)vx*1.1920928955078125e-7f;
 return fmaf(mx,-1.498030302f,y-124.22551499f)+(-1.72587999f)/(mx+.3520887068f);
}
float portable_db(float d){return portable_exp2(d*.16609640474436812f);}
float portable_pow(float x,float p){return portable_exp2(p*portable_log2(x));}
