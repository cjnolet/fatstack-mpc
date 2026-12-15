#!/usr/bin/env python3
"""Own Color coefficient math checkpoints, retaining the one-case audio bytes."""
from pathlib import Path
import json,shutil,subprocess,numpy as np
import run as api
import explicit_order as order
OUT=Path(__file__).resolve().parent
def main():
 api.check();flags=json.loads((OUT/'FLAGS.json').read_text());builds={}
 for arch in ['arm64','x86_64']:
  d=OUT/'build'/('trace-math-'+arch);d.mkdir();src=OUT/'build'/('trace-one-'+arch)
  for p in src.iterdir():
   if p.is_file() and p.name in ['Fatstack.cpp','FastApproxMath.h','mpc_plugin.h','mpc_resources.h','mpc_vst2_abi.h','harness.cpp']:shutil.copy2(p,d/p.name)
  s=(d/'Fatstack.cpp').read_text();s=order.replace(s,[
   ('const double scale = 1 / (1 + alpha / amplitude);',
    '''const double scale = 1 / (1 + alpha / amplitude);
    static uint64_t coefficientCall = 0;
    point(coefficientCall,600,0,rate);point(coefficientCall,601,0,frequency);point(coefficientCall,602,0,gainDb);point(coefficientCall,603,0,w);
    point(coefficientCall,604,0,sine);point(coefficientCall,605,0,cosine);point(coefficientCall,606,0,amplitude);point(coefficientCall,607,0,alpha);point(coefficientCall,608,0,scale);
    ++coefficientCall;''')]);(d/'Fatstack.cpp').write_text(s)
  cmd=[flags['compiler'],*flags['common'],'-arch',arch,'-I'+str(d),str(d/'harness.cpp'),'-o',str(d/'render')]
  p=subprocess.run(cmd,capture_output=True,text=True);assert p.returncode==0,p.stderr
  api.dump(d/'BUILD.json',{'command':cmd,'sources_before_render':{p.name:api.sha(p) for p in d.iterdir() if p.is_file()}});builds[d.name]=api.sha(d/'BUILD.json')
 api.dump(OUT/'TRACE-MATH-FROZEN-BEFORE.json',{'builds':builds,'script_sha256':api.sha(__file__)})
 name='00-grid-44100-b128-F25_C100_G0-quiet_multitone';tr={};dtype=np.dtype([('frame','<u8'),('tag','<i4'),('ch','<i4'),('v','<f8')])
 for arch in ['arm64','x86_64']:
  d=OUT/'build'/('trace-math-'+arch);zp=d/'output.f32';p=subprocess.run(['/usr/bin/arch','-'+arch,str(d/'render'),str(OUT/'legacy-binary-input'/(name+'.bin')),str(zp)],capture_output=True,text=True);assert p.returncode==0,p.stderr
  assert zp.read_bytes()==(OUT/'legacy-renders'/arch/(name+'.f32')).read_bytes(),'Instrumentation changed audio'
  a=np.fromfile(str(zp)+'.trace',dtype=dtype);tr[arch]=a[a['tag']>=600]
 a,b=tr['arm64'],tr['x86_64'];assert np.array_equal(a[['frame','tag','ch']],b[['frame','tag','ch']])
 rows=[]
 for tag in sorted(set(a['tag'])):
  ii=np.flatnonzero((a['tag']==tag)&(a['v'].view(np.uint64)!=b['v'].view(np.uint64)));i=int(ii[0]) if len(ii) else None
  rows.append({'tag':int(tag),'different_double_words':len(ii),'first':None if i is None else {'coefficient_call':int(a[i]['frame']),'arm_hex':float(a[i]['v']).hex(),'x64_hex':float(b[i]['v']).hex()}})
 api.dump(OUT/'TRACE-MATH-RESULTS.json',{'instrumented_audio_identical_to_uninstrumented':True,'tags':{'600':'rate','601':'frequency','602':'gainDb','603':'w','604':'std::sin(w)','605':'std::cos(w)','606':'std::pow(10,gainDb/40)','607':'alpha including std::sinh','608':'scale'},'rows':rows})
 print(json.dumps(rows,indent=2))
if __name__=='__main__':main()
