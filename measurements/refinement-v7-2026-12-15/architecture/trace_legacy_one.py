#!/usr/bin/env python3
"""Instrument only our candidate's stages to locate one crossarch rounding word."""
from pathlib import Path
import json,subprocess,shutil
import numpy as np
import run as api
import explicit_order as order
OUT=Path(__file__).resolve().parent
HEADER=r'''
struct TraceRow {uint64_t frame;int32_t tag;int32_t channel;double value;};
static std::vector<TraceRow> traceRows;
__attribute__((noinline)) static void point(uint64_t frame,int tag,int channel,double v){if(frame<26100)traceRows.push_back({frame,tag,channel,v});}
'''
def main():
 api.check();flags=json.loads((OUT/'FLAGS.json').read_text());builds={}
 for arch in ['arm64','x86_64']:
  src=OUT/'build'/('local-decode-'+arch);d=OUT/'build'/('trace-one-'+arch);d.mkdir()
  for p in src.iterdir():
   if p.is_file() and p.name in ['Fatstack.cpp','FastApproxMath.h','mpc_plugin.h','mpc_resources.h','mpc_vst2_abi.h','harness.cpp']:shutil.copy2(p,d/p.name)
  h=(d/'harness.cpp').read_text().replace('#include "Fatstack.cpp"',HEADER+'\n#include "Fatstack.cpp"')
  h=h.replace('return !o;','std::ofstream tr(std::string(argv[2])+".trace",std::ios::binary);tr.write(reinterpret_cast<char*>(traceRows.data()),traceRows.size()*sizeof(TraceRow));return !o;')
  (d/'harness.cpp').write_text(h)
  s=(d/'Fatstack.cpp').read_text();s=order.replace(s,[
   ('++frameCount;','''point(frameCount,10,0,p[n].inGain);point(frameCount,11,0,p[n].rawMakeup);point(frameCount,12,0,p[n].fatGain);point(frameCount,13,0,p[n].outGain);
                point(frameCount,14,0,p[n].threshold);point(frameCount,15,0,p[n].knee);
                point(frameCount,20,0,p[n].eq.b0);point(frameCount,21,0,p[n].eq.b1);point(frameCount,22,0,p[n].eq.b2);point(frameCount,23,0,p[n].eq.a1);point(frameCount,24,0,p[n].eq.a2);
                ++frameCount;'''),
   ('idleGates[stage].end(a[0],a[1],b[0],b[1],count,sampleRate);',
    '''for(int ch=0;ch<2;++ch)for(int n=0;n<count;++n)point(frameCount-count+n,100+stage,ch,b[ch][n]);
                idleGates[stage].end(a[0],a[1],b[0],b[1],count,sampleRate);'''),
   ('const double ratio=envelope/(p[n].threshold*detectorNormalization);',
    '''point(frameCount-count+n,200,0,envelope);
                const double ratio=envelope/(p[n].threshold*detectorNormalization);
                point(frameCount-count+n,201,0,ratio);'''),
   ('idleGates[4].end(a[0],a[1],b[0],b[1],count,sampleRate);',
    '''for(int ch=0;ch<2;++ch)for(int n=0;n<count;++n)point(frameCount-count+n,300,ch,b[ch][n]);
            idleGates[4].end(a[0],a[1],b[0],b[1],count,sampleRate);'''),
   ('idleGates[5].end(a[0],a[1],b[0],b[1],count,sampleRate);',
    '''for(int ch=0;ch<2;++ch)for(int n=0;n<count;++n)point(frameCount-count+n,400,ch,b[ch][n]);
            idleGates[5].end(a[0],a[1],b[0],b[1],count,sampleRate);''')])
  (d/'Fatstack.cpp').write_text(s)
  cmd=[flags['compiler'],*flags['common'],'-arch',arch,'-I'+str(d),str(d/'harness.cpp'),'-o',str(d/'render')]
  p=subprocess.run(cmd,capture_output=True,text=True);assert p.returncode==0,p.stderr;(d/'build.log').write_text(p.stdout+p.stderr)
  api.dump(d/'BUILD.json',{'command':cmd,'sources_before_render':{p.name:api.sha(p) for p in d.iterdir() if p.is_file()}});builds[d.name]=api.sha(d/'BUILD.json')
 api.dump(OUT/'TRACE-ONE-FROZEN-BEFORE.json',{'builds':builds,'script_sha256':api.sha(__file__)})
 name='00-grid-44100-b128-F25_C100_G0-quiet_multitone';z={};tr={}
 dtype=np.dtype([('frame','<u8'),('tag','<i4'),('ch','<i4'),('v','<f8')])
 for arch in ['arm64','x86_64']:
  d=OUT/'build'/('trace-one-'+arch);zp=d/'output.f32';p=subprocess.run(['/usr/bin/arch','-'+arch,str(d/'render'),str(OUT/'legacy-binary-input'/(name+'.bin')),str(zp)],capture_output=True,text=True);assert p.returncode==0,p.stderr
  z[arch]=np.fromfile(zp,np.float32);base=np.fromfile(OUT/'legacy-renders'/arch/(name+'.f32'),np.float32);assert z[arch].tobytes()==base.tobytes(),'Instrumentation changed audio'
  tr[arch]=np.fromfile(str(zp)+'.trace',dtype=dtype)
 a,b=tr['arm64'],tr['x86_64'];assert len(a)==len(b) and np.array_equal(a[['frame','tag','ch']],b[['frame','tag','ch']])
 rows=[]
 for tag in sorted(set(a['tag'])):
  ii=np.flatnonzero((a['tag']==tag)&(a['v'].view(np.uint64)!=b['v'].view(np.uint64)))
  first=int(ii[0]) if len(ii) else None
  rows.append({'tag':int(tag),'different_double_words':len(ii),'first':None if first is None else {'frame':int(a[first]['frame']),'channel':int(a[first]['ch']),'arm':float(a[first]['v']),'x64':float(b[first]['v']),'arm_hex':float(a[first]['v']).hex(),'x64_hex':float(b[first]['v']).hex()}})
 api.dump(OUT/'TRACE-ONE-RESULTS.json',{'instrumented_audio_identical_to_uninstrumented':True,'rows':rows})
 print(json.dumps(rows,indent=2))
if __name__=='__main__':main()
