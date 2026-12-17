from pathlib import Path
import sys,json,subprocess,hashlib,shutil,ctypes
import numpy as np
from scipy.io import wavfile
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parent;O=R/'final-bundle';O.mkdir(exist_ok=True);sys.path.insert(0,str(R.parent/'shared'));import runner
H=R.parents[1]/'FATSTACK-cpu-optimization-20261216-side'
s=(R/'optimized/candidate.cpp').read_text();assert runner.sha(R/'optimized/candidate.cpp')=='b4d445f0ad14c8c982cc4d61ef1764de72bedc1aab365863976683f1581933d3'
names=['BatchReplay.h','BundleReplay.h','certificate-functions.h'];texts={n:(H/n).read_text() for n in names}
def body(v):return '\n'.join(l for l in v.splitlines() if not l.startswith('#include') and l!='#pragma once')+'\n'
cert=texts['certificate-functions.h'];cert=cert[cert.index('// A conservative'):]
hybrid=(H/'stereo-filter-20261217/carry/model.cpp').read_text();a=hybrid.index('struct ReplayPair {');b=hybrid.index('\n}\n}',a)+2;pair=hybrid[a:b]+'\n'
helpers=body(texts['BatchReplay.h'])+body(texts['BundleReplay.h'])+cert+pair+'''\nReplayPair replayCompShortWake(float makeup,float threshold,float decay,uint64_t compQuiet,uint64_t gainQuiet,bool havePartial,const bundleReplay::Partial& partial) {
    if(havePartial && compQuiet==gainQuiet && compQuiet>=partial.consumed) {
        const uint64_t left=compQuiet-partial.consumed;
        return {integerReplay::steps(partial.makeup,makeup,decay,left),integerReplay::steps(partial.threshold,threshold,decay,left)};
    }
    return replayPair(1.f,makeup,1.f,threshold,decay,compQuiet);
}
'''
a=s.index('float replayShortWake(');s=s[:a]+helpers+s[a:]
s=s.replace('            const bool gainWasAsleep=', '            bundleReplay::Partial partialReplay{};bool havePartialReplay=false;\n            const bool gainWasAsleep=')
a='''            if(gainWasAsleep && gainAwake) inputGainState=gainExpired
                ?static_cast<float>(targetInputGain)
                :replayShortWake(0.f,static_cast<float>(targetInputGain),controlDecay,gainQuiet);'''
b='''            if(gainWasAsleep && gainAwake) {
                if(gainExpired) inputGainState=static_cast<float>(targetInputGain);
                else if(!idleGates[4].awake && idleGates[4].quiet==gainQuiet) {
                    partialReplay=bundleReplay::partial(static_cast<float>(targetInputGain),targetMakeupDb,targetThreshold,controlDecay,gainQuiet);
                    havePartialReplay=true;
                    inputGainState=integerReplay::steps(partialReplay.gain,static_cast<float>(targetInputGain),controlDecay,gainQuiet-partialReplay.consumed);
                } else inputGainState=replayShortWake(0.f,static_cast<float>(targetInputGain),controlDecay,gainQuiet);
            }'''
assert s.count(a)==1;s=s.replace(a,b)
a='''                makeupDbState=compExpired?targetMakeupDb:replayShortWake(1.f,targetMakeupDb,controlDecay,compQuiet);
                thresholdState=compExpired?targetThreshold:replayShortWake(1.f,targetThreshold,controlDecay,compQuiet);'''
b='''                if(compExpired) {makeupDbState=targetMakeupDb;thresholdState=targetThreshold;}
                else {
                    const auto pair=replayCompShortWake(targetMakeupDb,targetThreshold,controlDecay,compQuiet,gainQuiet,havePartialReplay,partialReplay);
                    makeupDbState=pair.first;thresholdState=pair.second;
                }'''
assert s.count(a)==1;s=s.replace(a,b);(O/'candidate.cpp').write_text(s)
# Freeze all supporting execution sources prospectively, correcting earlier imported-helper gap.
for src,dest in [(R/'cpu.py',O/'cpu-helper-snapshot.py'),(R.parent/'shared/runner.py',O/'runner-helper-snapshot.py')]:shutil.copyfile(src,dest)
for n,v in texts.items():(O/n).write_text(v)
(O/'PairReplay-existing-hybrid.h').write_text(pair)
construction=r'''
#include "mpc_plugin.h"
#undef MPC_PLUGIN_ENTRY
#define MPC_PLUGIN_ENTRY(PluginClass)
#include "candidate.cpp"
#include <cstdio>
#include <random>
float literal(float s,float t,float d,uint64_t n){for(uint64_t i=0;i<n;++i){s=smoothFloat(s,t,d);if(std::memcmp(&s,&t,4)==0)break;}return s;}
bool same(float a,float b){return std::memcmp(&a,&b,4)==0;}
int main(){std::mt19937 gen(202612171819);uint64_t checked=0;
const double rates[]={8000,44100,48000,96000,176400,192000,352800,384000,768000,1536000,3072000};
for(int i=0;i<8000;++i){double rate=rates[i%11];float d=float(std::exp(-100./rate));if(rate==44100)d=.99773406982421875f;if(rate==48000)d=.997920989990234375f;if(rate==96000)d=.99896240234375f;
float g=float(48.*double(gen())/gen.max()-24),m=float(1.+39.*double(gen())/gen.max()),t=float(std::pow(10.,-34.*double(gen())/gen.max()/20.));if(i%17==0)g=-0.f;if(i%19==0)m=1.f;if(i%23==0)t=1.f;if(i%29==0)m=-0.f;
uint64_t n=gen()%uint64_t(rate);if(i%7==0)n=gen()%65;if(i%31==0)n=0;
const auto p=bundleReplay::partial(g,m,t,d,n);const auto got=bundleReplay::finish(g,m,t,d,n);const float a=literal(0,g,d,n),b=literal(1,m,d,n),c=literal(1,t,d,n);
if(!same(got.gain,a)||!same(got.makeup,b)||!same(got.threshold,c)){std::printf("FAIL bundle%d\n",i);return 1;}
const auto pair=replayPair(1,m,1,t,d,n);if(!same(pair.first,b)||!same(pair.second,c)){std::printf("FAIL pair%d\n",i);return 2;}
for(int j=0;j<4;++j){uint64_t cq=j==0?n:(j==1?n+33:(j==2?n/2:0));bool have=j!=3;const auto comp=replayCompShortWake(m,t,d,cq,n,have,p);if(!same(comp.first,literal(1,m,d,cq))||!same(comp.second,literal(1,t,d,cq))){std::printf("FAIL owncounter%d/%d\n",i,j);return 3;}++checked;}
}std::printf("PASS8000bundle+pair cases and%lluown-counter compositions including signedzero\n",(unsigned long long)checked);}
'''
(O/'construction.cpp').write_text(construction)
# Future CPU script copied before any execution, with own scalar/parity gate and retained outputs.
cpu=(R/'cpu.py').read_text().replace("sys.path.insert(0,str(O.parent/'shared'))","sys.path.insert(0,str(O.parent.parent/'shared'))").replace("C=O/'cpu';C.mkdir(exist_ok=True)","assert json.loads((O/'PARITY-BEFORE-TIMING.json').read_text())['all_exact']\nC=O/'cpu';C.mkdir(exist_ok=True)")
(O/'cpu.py').write_text(cpu)
runner.dump(O/'PROTOCOL-FROZEN.json',{'source_sha256':runner.sha(O/'candidate.cpp'),'parent_source':'b4d445f0ad14c8c982cc4d61ef1764de72bedc1aab365863976683f1581933d3','one_successor_only':True,'semantics':'Existing general exact bundle partial when Gain own shortwake and independently sleeping comp has same prior quiet. Cached compressor states consumed only inside comp own actual asleep-to-awake shortwake predicate and matching counts; otherwise existing paired exact replay. No other DSP change.','audio_gate':'All165+18fresh+558broad complete scalar native arrays wordexact BEFORE any timing. Original scalar scientific results/failures unchanged.','construction_gate':'8000bundle+pair random cases plus32000owncounter compositions, exact words incl signedzero/nondefaulttargets/unequalcounters.','cpu_gate':'Same25native directprocessB32 configurations x7, no outlier removal; all350callback arrays must equal scalar BEFORE deadline metrics. All25maxima below B32/rate nominal deadline required. No half-headroom requirement introduced. No actualSDKABI/hardware realtime claim; bounded directprocess diagnostic only.','stop':'Stop even if any deadline remains; no fourth candidate.'})
files=[Path(__file__),O/'candidate.cpp',O/'construction.cpp',O/'cpu.py',O/'PROTOCOL-FROZEN.json',O/'cpu-helper-snapshot.py',O/'runner-helper-snapshot.py']+[O/n for n in names]+[O/'PairReplay-existing-hybrid.h']
runner.dump(O/'FROZEN-BEFORE.json',{'before_any_construction_audio_or_timing':True,'files':{str(p):runner.sha(p) for p in files}})
cmd=json.loads((R/'trial/BUILD.json').read_text())['H1']['command'];cmd=[q for q in cmd if q!='-dynamiclib'];cmd=[str(O/'construction.cpp') if q.endswith('bridge.cpp') else str(O/'construction') if q.endswith('render.dylib') else q for q in cmd];runner.dump(O/'CONSTRUCTION-BUILD.json',{'command':cmd});q=subprocess.run(cmd,text=True,capture_output=True);(O/'construction-compile.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
q=subprocess.run([str(O/'construction')],text=True,capture_output=True);(O/'construction.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stdout
# Compile once with strict runner165; then use frozen same library across fresh+broad wordparity.
runner.trial(O/'trial',s,json.loads((O/'PROTOCOL-FROZEN.json').read_text()),json.loads((R/'trial/RECORDS.json').read_text()))
parity=[]
for i,r in enumerate(json.loads((R/'trial/RECORDS.json').read_text())):
 a=np.load(R/'trial/audio/H1'/f'{i:03d}.npy');b=np.load(O/'trial/audio/H1'/f'{i:03d}.npy');parity.append({'cohort':'existing165','index':i,'id':r['id'],'word_exact':a.tobytes()==b.tobytes()})
lib=ctypes.CDLL(str(O/'trial/build/H1/render.dylib'));arr=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');inte=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS');lib.render_schedule.argtypes=[ctypes.c_int,arr,arr,arr,ctypes.c_int,inte,arr,ctypes.c_int,ctypes.c_double];lib.render_schedule.restype=ctypes.c_int
for cohort,path in [('fresh18',R/'fresh/RECORDS.json'),('broad558',R/'validation/RECORDS.json')]:
 records=json.loads(path.read_text());out=O/cohort;out.mkdir()
 for i,r in enumerate(records):
  rate,x=wavfile.read(r['input']);y=np.empty_like(x)
  if cohort=='fresh18':initial=r['initial'];ev=r['events'];fr=[e['frame'] for e in ev];va=[v for e in ev for v in e['values']];a=wavfile.read(R/'fresh/audio/H1'/f'{i:02d}.wav')[1]
  else:
   order=['Output','Fatness','Color','Gain'];current=r['case']['parameters'].copy();initial=[current[k] for k in order];ev=r['case'].get('events',[]);fr=[];va=[]
   for e in ev:current.update(e['parameters']);fr.append(e['frame']);va.extend(current[k] for k in order)
   a=np.load(R/'validation/audio/H1'/f'{i:03d}.npy')
  assert lib.render_schedule(len(x),x,y,np.array(initial,np.float32),len(fr),np.array(fr,np.int32),np.array(va,np.float32),r['block'],float(rate))==0
  assert np.isfinite(y).all();np.save(out/f'{i:03d}.npy',y);parity.append({'cohort':cohort,'index':i,'id':r['id'],'word_exact':a.tobytes()==y.tobytes(),'raw_sha256':hashlib.sha256(y.tobytes()).hexdigest()})
runner.dump(O/'PARITY-BEFORE-TIMING.json',{'source_sha256':runner.sha(O/'candidate.cpp'),'all_exact':all(r['word_exact'] for r in parity),'records':len(parity),'rows':parity});assert all(r['word_exact'] for r in parity)
for p,h in json.loads((O/'FROZEN-BEFORE.json').read_text())['files'].items():assert runner.sha(p)==h,p
print('ALL741wordexact before timing; source',runner.sha(O/'candidate.cpp'))
