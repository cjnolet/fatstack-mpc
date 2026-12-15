#!/usr/bin/env python3
"""Own-source architecture isolation. Never loads or inspects the reference plugin."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import argparse, hashlib, json, shutil, struct, subprocess
import numpy as np
from scipy.io import wavfile

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
V6=ROOT/'measurements/refinement-v6-2026-12-15'
FRESH=V6/'unseen-full-plugin'
SDK=ROOT.parent/'mpc-plugin-builder-sdk/framework'

HARNESS=r'''
#include "mpc_plugin.h"
#undef MPC_PLUGIN_ENTRY
#define MPC_PLUGIN_ENTRY(PluginClass)
#include "Fatstack.cpp"
#include <fstream>
#include <iomanip>
#include <iostream>
template<class T> void read(std::ifstream& f,T& v){f.read(reinterpret_cast<char*>(&v),sizeof(v));}
int main(int argc,char**argv){
 if(argc!=3)return 2;
 std::ifstream f(argv[1],std::ios::binary);int count,block,eventCount;double rate;float initial[4];
 read(f,count);read(f,block);read(f,rate);for(auto&v:initial)read(f,v);read(f,eventCount);
 std::vector<int> eventFrames(eventCount);std::vector<std::array<float,4>> eventValues(eventCount);
 for(int i=0;i<eventCount;i++){read(f,eventFrames[i]);for(auto&v:eventValues[i])read(f,v);}
 std::vector<float> left(count),right(count),outLeft(count),outRight(count);
 for(int i=0;i<count;i++){read(f,left[i]);read(f,right[i]);}if(!f)return 3;
 mpc::ScopedDenormalsOff denormals;Fatstack dsp;
 auto set=[&](const float* v){for(int k=0;k<4;k++)dsp.set(k,dsp.param(k).toPlain(v[k]));};
 set(initial);dsp.prepare(rate,block);dsp.reset();
 for(int k=0;k<4;k++)std::cout<<k<<" "<<std::hexfloat<<initial[k]<<" "<<dsp.getNormalised(k)<<" "<<dsp.get(k)<<"\n";
 int offset=0,event=0;
 while(offset<count){
  while(event<eventCount&&eventFrames[event]==offset){set(eventValues[event].data());++event;}
  int end=offset+std::min(block,count-offset);if(event<eventCount)end=std::min(end,eventFrames[event]);
  if(end<=offset)return 4;
  const float* in[]={left.data()+offset,right.data()+offset};float* out[]={outLeft.data()+offset,outRight.data()+offset};
  mpc::ProcessContext context;context.inputs=in;context.outputs=out;context.numInputs=context.numOutputs=2;
  context.numFrames=end-offset;context.sampleRate=rate;dsp.process(context);offset=end;
 }
 std::ofstream o(argv[2],std::ios::binary);for(int i=0;i<count;i++){o.write(reinterpret_cast<char*>(&outLeft[i]),4);o.write(reinterpret_cast<char*>(&outRight[i]),4);}return !o;
}
'''

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def dump(path,value):Path(path).write_text(json.dumps(value,indent=2,allow_nan=False)+'\n')

def prepare():
 assert not (OUT/'FROZEN-BEFORE.json').exists()
 snapshot=OUT/'snapshot';snapshot.mkdir()
 for name in ('Fatstack.cpp','FastApproxMath.h'):
  shutil.copy2(ROOT/'plugins/Fatstack/src'/name,snapshot/name)
 assert sha(snapshot/'Fatstack.cpp')=='c6f67baa4009195b02f52ef749c23173df394e5e8076b35b53e7954ca5ac9167'
 assert sha(snapshot/'FastApproxMath.h')=='045045860b5fbb610c57577b8781e4450ddf5c80eace18657dce2f45b2df6ed4'
 for name in ('mpc_plugin.h','mpc_resources.h','mpc_vst2_abi.h'):shutil.copy2(SDK/name,snapshot/name)
 (snapshot/'harness.cpp').write_text(HARNESS)
 flags={'compiler':'/usr/bin/clang++','common':['-std=c++17','-O3','-DNDEBUG','-mmacosx-version-min=11.0','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1'],
  'architectures':['arm64','x86_64'],'default_fp_contract':'compiler default; production release has no explicit FP-contract override',
  'variants':{'baseline':[],'sdk-fma':[],'contract-off':['-ffp-contract=off'],'fma-isa':['-mfma']},
  'sdk_fma_change':'Only linear Float toPlain final expression becomes std::fma(max-min,norm,min), in a private header copy. No SDK/product edits.'}
 dump(OUT/'FLAGS.json',flags)
 ninja=(ROOT/'build-mac/build.ninja').read_text();start=ninja.index('build CMakeFiles/FATSTACK.dir/PluginProcessor.cpp.o:')
 (OUT/'PRODUCTION-FLAGS.txt').write_text(ninja[start:ninja.index('\nbuild ',start+1)])
 records=json.loads((V6/'x86_64-vst/RESULTS.json').read_text())['records']
 files={str(p):sha(p) for p in snapshot.iterdir() if p.is_file()}
 for p in (OUT/'FLAGS.json',OUT/'PRODUCTION-FLAGS.txt',Path(__file__)):files[str(p)]=sha(p)
 for r in records:
  for model in ('native','arm_actual','intel'):p=Path(r['hashes'][model]['path']);files[str(p)]=sha(p)
  p=FRESH/f'input-{r["rate"]}'/r['probe'];files[str(p)]=sha(p)
  p=FRESH/f'plan-native-{"odd-" if r["suite"]=="odd" else ""}{r["rate"]}.json';files[str(p)]=sha(p)
 dump(OUT/'FROZEN-BEFORE.json',{'scope':'243 reused frozen own-source input/plan cases; own crossarch arithmetic isolation only; no reference plugin/audio operations.',
  'compiler_version':subprocess.check_output(['/usr/bin/clang++','--version'],text=True),'files':files,'records':len(records),
  'production_files_edited':False,'acceptance':'Any proposed deterministic operation-order change must preserve all ARM golden audio bytes before integration; no claim of reference equality.'})
 print('Pinned own source/helper/SDK/flags and existing 243-case dependency corpus.',flush=True)

def check():
 pin=json.loads((OUT/'FROZEN-BEFORE.json').read_text())
 for p,digest in pin['files'].items():assert sha(p)==digest,p
 return pin

def build(variants):
 check();flags=json.loads((OUT/'FLAGS.json').read_text());build=OUT/'build';build.mkdir(exist_ok=True)
 for variant in variants:
  for arch in flags['architectures']:
   if variant=='fma-isa' and arch=='arm64':continue
   d=build/(variant+'-'+arch);d.mkdir();
   for p in (OUT/'snapshot').iterdir():shutil.copy2(p,d/p.name)
   if variant=='sdk-fma':
    p=d/'mpc_plugin.h';s=p.read_text();old='return min + (max - min) * norm;';assert s.count(old)==1;p.write_text(s.replace(old,'return std::fma(max - min, norm, min);'))
   command=[flags['compiler'],*flags['common'],'-arch',arch,*flags['variants'][variant],'-I'+str(d),str(d/'harness.cpp'),'-o',str(d/'render')]
   result=subprocess.run(command,text=True,capture_output=True);(d/'build.log').write_text(result.stdout+result.stderr);assert result.returncode==0,result.stderr
   dump(d/'BUILD.json',{'command':command,'returncode':result.returncode,'files':{p.name:sha(p) for p in d.iterdir() if p.is_file()}})
   print('Built',variant,arch,flush=True)

def records():return json.loads((V6/'x86_64-vst/RESULTS.json').read_text())['records']
def key(r):return f'{r["suite"]}-{r["rate"]}-b{r["block"]}-{r["case"]}-{r["probe"][:-4]}'
def prepare_input(r):
 plan=json.loads((FRESH/f'plan-native-{"odd-" if r["suite"]=="odd" else ""}{r["rate"]}.json').read_text())
 case=next(c for c in plan['cases'] if c['name']==r['case']);rate,x=wavfile.read(FRESH/f'input-{r["rate"]}'/r['probe']);assert rate==r['rate']
 names=('Output','Fatness','Color','Gain');values=np.array([case['parameters'][n] for n in names],np.float32);events=case.get('events',[])
 result=struct.pack('<iidi',len(x),r['block'],float(rate),0) # replaced below to keep exact fixed fields
 result=struct.pack('<iid',len(x),r['block'],float(rate))+values.tobytes()+struct.pack('<i',len(events))
 for e in events:
  for name,value in e['parameters'].items():values[names.index(name)]=value
  result+=struct.pack('<i',e['frame'])+values.tobytes()
 return result+np.ascontiguousarray(x,dtype=np.float32).tobytes()

def render(variants,subset):
 check();rr=records()
 if subset:rr=[r for r in rr if r['suite']=='main' and r['rate']==48000 and r['probe'] in ('loud_full_band_chirp.wav','quiet_full_band_chirp.wav','active_broadband.wav')]
 inputs=OUT/'binary-input';inputs.mkdir(exist_ok=True)
 for r in rr:
  p=inputs/(key(r)+'.bin');b=prepare_input(r)
  if p.exists():assert p.read_bytes()==b
  else:p.write_bytes(b)
 jobs=[]
 for variant in variants:
  for arch in ('arm64','x86_64'):
   exe=OUT/'build'/(variant+'-'+arch)/'render'
   if not exe.exists():continue
   d=OUT/'renders'/(variant+'-'+arch);d.mkdir(parents=True,exist_ok=True)
   for r in rr:jobs.append((r,variant,arch,exe,d))
 def one(job):
  r,variant,arch,exe,d=job;p=d/(key(r)+'.f32');command=['/usr/bin/arch','-'+arch,str(exe),str(inputs/(key(r)+'.bin')),str(p)]
  result=subprocess.run(command,capture_output=True,text=True);assert result.returncode==0,(command,result.stderr)
  (d/(key(r)+'.log')).write_text(result.stdout+result.stderr)
  z=np.fromfile(p,np.float32).reshape((-1,2));_,gold=wavfile.read(r['hashes']['native']['path']);_,intel=wavfile.read(r['hashes']['intel']['path'])
  def metric(a):
   e=z.astype(float)-a.astype(float)
   return {'exact':z.tobytes()==a.tobytes(),'equal_samples':int(np.count_nonzero(z==a)),'samples':z.size,'max_abs':float(np.max(abs(e))),'rmse':float(np.sqrt(np.mean(e*e)))}
  return {k:r[k] for k in ('suite','rate','block','case','probe')}|{'variant':variant,'arch':arch,'sha256':sha(p),'vs_arm_golden':metric(gold),'vs_frozen_x64':metric(intel)}
 with ThreadPoolExecutor(max_workers=4) as pool:rows=list(pool.map(one,jobs))
 check();name='SUBSET' if subset else 'FULL';dump(OUT/(name+'-RESULTS.json'),{'rows':rows})
 for variant in variants:
  for arch in ('arm64','x86_64'):
   rows2=[x for x in rows if x['variant']==variant and x['arch']==arch]
   if rows2:print(variant,arch,len(rows2),'ARM exact',sum(x['vs_arm_golden']['exact'] for x in rows2),'x64 exact',sum(x['vs_frozen_x64']['exact'] for x in rows2),'ARM max',max(x['vs_arm_golden']['max_abs'] for x in rows2),flush=True)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('command',choices=('prepare','build','render'));p.add_argument('--variants',nargs='+',default=['baseline','sdk-fma']);p.add_argument('--subset',action='store_true');a=p.parse_args()
 if a.command=='prepare':prepare()
 elif a.command=='build':build(a.variants)
 else:render(a.variants,a.subset)
