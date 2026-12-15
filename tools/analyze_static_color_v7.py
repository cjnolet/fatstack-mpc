#!/usr/bin/env python3
"""Fixed-setting Color constraints, with no candidate/grid or audio rendering."""
import ctypes
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

import numpy as np

PROJECT=Path(__file__).resolve().parents[1]
OUT=PROJECT/'measurements/refinement-v7-2026-12-15/static-color'
SOURCE=PROJECT/'measurements/refinement-v6-2026-12-15/candidate/Fatstack-v026.cpp'
EXPECTED='c6f67baa4009195b02f52ef749c23173df394e5e8076b35b53e7954ca5ac9167'
CPP=r'''
#include "mpc_plugin.h"
#undef MPC_PLUGIN_ENTRY
#define MPC_PLUGIN_ENTRY(PluginClass)
#include "model.cpp"
extern "C" void inspect(int rate,float colorNormalized,float gainNormalized,double*out){
 Fatstack dsp;dsp.set(2,dsp.param(2).toPlain(colorNormalized));dsp.set(3,dsp.param(3).toPlain(gainNormalized));
 const float normalized=dsp.getNormalised(2),plain=dsp.param(2).toPlain(normalized);
 const double color=double(plain)*.01;
 const float targetFrequency=static_cast<float>(colorFrequency(color)),targetGain=static_cast<float>(8*color);
 out[0]=colorNormalized;out[1]=normalized;out[2]=plain;out[3]=color;out[4]=static_cast<float>(color);
 out[5]=targetFrequency;out[6]=targetGain;out[7]=dsp.param(3).toPlain(dsp.getNormalised(3));
 const auto c=colorFilter(rate,targetFrequency,targetGain);
 out[8]=c.b0;out[9]=c.b1;out[10]=c.b2;out[11]=c.a1;out[12]=c.a2;
 const float decay=rate==44100?.99773406982421875f:rate==48000?.997920989990234375f:.99896240234375f;
 for(int history=0;history<2;++history){
  float f=history?static_cast<float>(colorFrequency(1)):40.f,g=history?8.f:0.f;
  int firstFrequency=-1,firstGain=-1,index=13+history*8;
  for(int frame=1;frame<=20*rate;++frame){
   f=smoothFloat(f,targetFrequency,decay);g=smoothFloat(g,targetGain,decay);
   if(firstFrequency<0&&f==targetFrequency)firstFrequency=frame;
   if(firstGain<0&&g==targetGain)firstGain=frame;
   if(frame==2*rate){out[index+2]=f;out[index+3]=g;}
   if(frame==10*rate){out[index+4]=f;out[index+5]=g;}
   if(frame==20*rate){out[index+6]=f;out[index+7]=g;}
  }
  out[index]=firstFrequency;out[index+1]=firstGain;
 }
}
'''


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def dump(path,value):path.write_text(json.dumps(value,indent=2,allow_nan=False)+'\n')


def condition(coeff):
    b0,b1,b2,a1,a2=map(float,coeff);denominator=1+a1+a2;numerator=b0+b1+b2
    return {'dc_denominator':denominator,'dc_numerator':numerator,'dc_gain':numerator/denominator,
        'float_a1_one_ulp_fraction_of_dc_denominator':abs(float(np.spacing(np.float32(a1))))/abs(denominator),
        'mathematical_pole_radius':float(np.max(abs(np.roots([1.,a1,a2]))))}


def main():
    if (OUT/'RESULTS.json').exists():raise FileExistsError(OUT)
    assert sha(SOURCE)==EXPECTED;OUT.mkdir(parents=True,exist_ok=True)
    dependencies=[SOURCE,PROJECT/'plugins/Fatstack/src/FastApproxMath.h',Path(__file__),
        PROJECT/'measurements/refinement-v6-2026-12-15/color-target-constraints/FINDINGS.md',
        PROJECT/'measurements/refinement-v6-2026-12-15/color-isolation/float-kernel/SUPPORTED-C1.json',
        PROJECT/'measurements/refinement-v6-2026-12-15/color-zero-target-whole-path/RESULTS.json']
    before={str(p):sha(p) for p in dependencies}
    dump(OUT/'DECLARATION.json',{'scope':'Fixed current-setting target/control arithmetic and conditioning only. No new DSP candidate, bandwidth/normalization grid, audio render or outcome fit.',
        'settings':['C.11/Gain−7 at44100/48000/96000','C1/Gain0 at96000 as the existing conditional-kernel anchor'],
        'histories':'For source-control convergence only, start scalar frequency/gain states at their C0 and C1 extrema; inspect2/10/20s under a fixed final request.',
        'user_contract':'Settled FATSTACK response must be a deterministic function of current settings; no history lookup or accumulated-coefficient endpoint scheme is proposed.',
        'files':before})
    generated=OUT/'generated';generated.mkdir();shutil.copy2(SOURCE,generated/'model.cpp');shutil.copy2(PROJECT/'plugins/Fatstack/src/FastApproxMath.h',generated/'FastApproxMath.h');(generated/'helper.cpp').write_text(CPP)
    library=generated/'static-math.dylib';command=['clang++','-std=c++17','-O3','-shared','-dynamiclib','-isystem',
        '/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-I'+str(PROJECT.parent/'mpc-plugin-builder-sdk/framework'),str(generated/'helper.cpp'),'-o',str(library)]
    subprocess.run(command,check=True);api=ctypes.CDLL(str(library)).inspect;api.argtypes=[ctypes.c_int,ctypes.c_float,ctypes.c_float,np.ctypeslib.ndpointer(np.float64,flags='C_CONTIGUOUS')]
    rows=[]
    for rate,color,gain in ((44100,.11,-7),(48000,.11,-7),(96000,.11,-7),(96000,1.,0)):
        output=np.empty(29,np.float64);api(rate,color,.5+gain/48,output)
        coeff=output[8:13];rounded=coeff.astype(np.float32)
        states=[]
        for history in (0,1):
            index=13+history*8;states.append({'initial_extreme':'C0' if history==0 else 'C1',
                'frequency_first_equals_target_frame':int(output[index]),'gain_first_equals_target_frame':int(output[index+1]),
                '2s':output[index+2:index+4].tolist(),'10s':output[index+4:index+6].tolist(),'20s':output[index+6:index+8].tolist()})
        rows.append({'rate':rate,'requested_Color':color,'requested_Gain_dB':gain,
            'color_input_float':output[0],'native_roundtrip_normalized_color':output[1],'native_plain_color_percent':output[2],
            'native_color_double_fraction':output[3],'native_color_float_fraction':output[4],
            'target_frequency_float_hz':output[5],'target_color_gain_float_dB':output[6],'native_plain_Gain_dB':output[7],
            'reference_direct_color_float_equals_native_fraction':bool(np.float32(color)==np.float32(output[4])),
            'reference_hypothetical_float8xColor_equals_native_target_gain':bool(np.float32(8*np.float32(color))==np.float32(output[6])),
            'c6_double_target_coefficients':coeff.tolist(),'c6_target_condition':condition(coeff),
            'once_rounded_float_coefficients_diagnostic':rounded.astype(float).tolist(),
            'once_rounded_condition_diagnostic':condition(rounded),'source_control_convergence':states})
    supported=json.loads(dependencies[4].read_text());held=supported['model']['coefficients'];anchor=rows[-1]
    compare={'comparison_status':'Held C1 coefficients are conditional endpoint observations, not identified intended static target coefficients.',
        'held_coefficients':held,'held_condition':condition(held),'c6_current_setting_target':anchor['c6_double_target_coefficients'],
        'c6_target_minus_held_in_held_float_ulps':[(a-b)/abs(float(np.spacing(np.float32(b)))) for a,b in zip(anchor['c6_double_target_coefficients'],held)]}
    assert all(sha(p)==digest for p,digest in before.items())
    dump(OUT/'RESULTS.json',{'candidate_source_sha256':EXPECTED,'rows':rows,'C1_target_vs_endpoint':compare,
        'compile_command':command,'library_sha256':sha(library),'frozen_inputs_unchanged':True,
        'conclusion':'No new general static target change is selected: public parameter rounding is nondiscriminating; low-frequency conditioning explains sensitivity but not the unknown intended target. Wait for independent settled-output constraints; do not repeat rejected math/state/ramp grids.'})
    print(json.dumps({'targets':[(r['rate'],r['requested_Color'],r['target_frequency_float_hz'],r['target_color_gain_float_dB'],r['c6_target_condition']['float_a1_one_ulp_fraction_of_dc_denominator']) for r in rows],'new_candidate':False},indent=2))


if __name__=='__main__':main()
