from pathlib import Path
import sys,json,hashlib,subprocess
HERE=Path(__file__).resolve().parent
SHARED=HERE.parent/'shared'
sys.path.insert(0,str(SHARED))
import runner_store as runner
import perceptual

base=(SHARED/'baseline.cpp').read_text()
start=base.index('    double limit(double value, double normalizedKnee = .9) const {')
end=base.index('\n};',start)
methods='''    double analyticLimit(double x, double knee) const {
        const double k=ceiling*std::clamp(knee,0.0,1.0), s=ceiling-k, a=std::abs(x);
        if(s<=0) return std::clamp(x,-ceiling,ceiling);
        if(a<=k) return x;
        return std::copysign(k+s*std::tanh((a-k)/s),x);
    }
    double primitive(double x, double knee) const {
        const double k=ceiling*std::clamp(knee,0.0,1.0), s=ceiling-k, a=std::abs(x);
        if(a<=k) return .5*a*a;
        if(s<=0) return k*a-.5*k*k;
        const double z=std::abs((a-k)/s);
        const double logcosh=z+std::log1p(std::exp(-2*z))-std::log(2.0);
        return .5*k*k+k*(a-k)+s*s*logcosh;
    }
    double limitADAA(double x, double previous, double knee) const {
        const double delta=x-previous;
        if(std::abs(delta)<=1e-7*std::max({1.0,std::abs(x),std::abs(previous)}))
            return analyticLimit(.5*(x+previous),knee);
        return (primitive(x,knee)-primitive(previous,knee))/delta;
    }'''
candidate=base[:start]+methods+base[end:]
candidate=candidate.replace('        idleGates = {};','        idleGates = {};\n        limiterPrevious[0]=limiterPrevious[1]=0;')
old='''            for(int ch=0;ch<2;++ch)for(int n=0;n<count;++n)
                b[ch][n]=limitAwake?tables.limit(a[ch][n]*limiterUnityGain,p[n].knee):a[ch][n];'''
new='''            for(int ch=0;ch<2;++ch)for(int n=0;n<count;++n) {
                if(limitAwake) {
                    const double x=a[ch][n]*limiterUnityGain;
                    b[ch][n]=tables.limitADAA(x,limiterPrevious[ch],p[n].knee);
                    limiterPrevious[ch]=x;
                } else b[ch][n]=a[ch][n];
            }'''
assert old in candidate
candidate=candidate.replace(old,new).replace('    std::array<IdleGate,6> idleGates{};','    std::array<IdleGate,6> idleGates{};\n    double limiterPrevious[2]={};')
(HERE/'candidate.cpp').write_text(candidate)
protocol={'hypothesis':'Fixed first-order ADAA of existing normalized tanh limiter; no claim reference uses ADAA','candidate_count':1,'fitting':False,'known_selection_records':159,'initial_previous_input':0,'gates':'previous-input state advances on every limiter-awake sample, freezes asleep; persists across process/frame boundaries','primitive':'Even exact analytic tanh primitive; both endpoints use CURRENT knee. Hard-clip endpoint exact primitive. Stable logcosh. Close-input analytic midpoint fallback at relative 1e-7.','phase':'ADAA has intrinsic half-sample averaging and frequency/phase behavior, including below knee. Retained in all primary scores; wrapper delay remains32 frames.','preserve':'All other stages/controls/parameters/gates/wrapper unchanged','primary':'Full raw, no fitting/output gain/normalization/alignment/trimming','perceptual_protocol':str(HERE.parent/'PERCEPTUAL-PROTOCOL.md'),'prior':'Reviewed round1/2/3 tables, rational knee and Hermite reports. Prior memoryless shape/boundary/precision changes differ from this stateful ADAA. No exhaustive historical novelty claim.','controls':'Compiled constant, linear ramp, sign symmetry, hard clip, near-equal inputs, current changing knee finite/bounded; before159 outputs.','script_sha256':runner.sha(__file__),'proxy_sha256':runner.sha(SHARED/'perceptual.py')}
runner.dump(HERE/'PROTOCOL.json',protocol)
control='''#include "mpc_plugin.h"
#undef MPC_PLUGIN_ENTRY
#define MPC_PLUGIN_ENTRY(PluginClass)
#include "candidate.cpp"
#include <cstdio>
int main(){ Tables t; long n=0; double worst=0;
 for(double k:{0.,.5,.9,.999999,1.}){
  for(double x:{-10.,-1.,-.8,-.01,0.,.01,.8,1.,10.}){
   double a=t.limitADAA(x,x,k),b=t.analyticLimit(x,k);
   worst=std::max(worst,std::abs(a-b)); if(!std::isfinite(a)||std::abs(a)>ceiling+1e-8||std::abs(a-b)>1e-12)return 1; ++n;
  }
  double prev=0;
  for(int i=0;i<20001;++i){double x=-10.+i*.001;
   double y=t.limitADAA(x,prev,k), z=t.limitADAA(-x,-prev,k);
   if(!std::isfinite(y)||std::abs(y)>ceiling+1e-7||std::abs(y+z)>1e-10)return 2;
   prev=x;++n;
  }
 }
 for(int i=0;i<10000;++i){double x=.2+i*1e-7, prev=x-1e-7; double y=t.limitADAA(x,prev,.9); if(std::abs(y-.5*(x+prev))>1e-9)return 3;++n;}
 for(int i=0;i<10000;++i){double k=double(i)/9999.,x=1.2,prev=-.7;double y=t.limitADAA(x,prev,k); if(!std::isfinite(y)||std::abs(y)>ceiling+1e-7)return 4;++n;}
 std::printf("{\\"passed\\":true,\\"checks\\":%ld,\\"constant_max_error\\":%.17g}\\n",n,worst);
}'''
(HERE/'controls.cpp').write_text(control)
files=[Path(__file__),HERE/'PROTOCOL.json',HERE/'candidate.cpp',HERE/'controls.cpp',SHARED/'perceptual.py',HERE.parent/'PERCEPTUAL-PROTOCOL.md']
runner.dump(HERE/'OUTER-FROZEN.json',{'before_controls_build_and_actual_outputs':True,'files':{str(p):runner.sha(p) for p in files}})
cmd=['/Library/Developer/CommandLineTools/usr/bin/clang++','-std=c++17','-O3','-fno-fast-math','-ffp-contract=off','-fno-associative-math','-nostdinc++','-isysroot','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-I'+str(runner.SDK),'-I'+str(SHARED),str(HERE/'controls.cpp'),'-o',str(HERE/'controls')]
c=subprocess.run(cmd,capture_output=True,text=True);(HERE/'controls-build.log').write_text(c.stdout+c.stderr);assert c.returncode==0,c.stderr
c=subprocess.run([str(HERE/'controls')],capture_output=True,text=True);assert c.returncode==0,(c.returncode,c.stdout,c.stderr)
controls=json.loads(c.stdout);controls['build_command']=cmd;controls['executable_sha256']=runner.sha(HERE/'controls');runner.dump(HERE/'CONTROLS.json',controls);print(controls,flush=True)
result=runner.trial(HERE/'trial',candidate,protocol)
proxy=perceptual.trial_scores(HERE/'trial')
rows=result['rows'];fail=[r for r in rows if not r['nonregression']]
runner.dump(HERE/'REGRESSIONS.json',{'raw_nonregressions_failed':fail,'lost_pass_ids':[r['id'] for r in rows if r['models']['H0']['full']['pass_1e_6'] and not r['models']['H1']['full']['pass_1e_6']],'proxy_guard_failures':proxy['proxy_guard_failures']})
for p,h in json.loads((HERE/'OUTER-FROZEN.json').read_text())['files'].items():assert runner.sha(p)==h,p
print(json.dumps({k:v for k,v in proxy.items() if k!='rows'}),flush=True)
