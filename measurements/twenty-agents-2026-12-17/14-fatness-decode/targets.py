from pathlib import Path
import json,sys,subprocess,hashlib,csv,io
import numpy as np
O=Path(__file__).resolve().parent
sys.path.insert(0,str(O.parent/'shared'))
import runner
records=json.loads((O/'RECORDS.json').read_text())
values=sorted(set(float(np.float32(p['Fatness'])) for r in records for p in [r['case']['parameters']]+[e['parameters'] for e in r['case'].get('events',[])] if 'Fatness' in p))
src='''#include "mpc_plugin.h"
#include <cmath>
#include <iostream>
#include <iomanip>
int main(){
 auto p=mpc::floatParam("fatness","Fatness",0.f,100.f,0.f,"%",0);
 float requests[]={REQUESTS};
 std::cout<<std::setprecision(17);
 std::cout<<"host_float,plain_in,stored_normalized,decoded_percent,old_F,new_F,delta_F,old_makeup,new_makeup,delta_makeup,old_threshold,new_threshold,delta_threshold\\n";
 for(float host:requests){
 float plain=std::fma(p.max-p.min,host,p.min);
 float n=p.toNormalised(plain), percent=p.toPlain(n);
 double oldF=std::clamp(double(percent)*.01,0.,1.);
 double newF=std::isfinite(n)?std::clamp(double(n),0.,1.):0.;
 float om=1.f+39.f*static_cast<float>(oldF),nm=1.f+39.f*static_cast<float>(newF);
 float ot=static_cast<float>(std::pow(10.0,(-34*oldF)/20));
 float nt=static_cast<float>(std::pow(10.0,(-34*newF)/20));
 std::cout<<host<<","<<plain<<","<<n<<","<<percent<<","<<oldF<<","<<newF<<","<<newF-oldF<<","<<om<<","<<nm<<","<<double(nm)-om<<","<<ot<<","<<nt<<","<<double(nt)-ot<<"\\n";
 }
}'''.replace('REQUESTS',','.join(v.hex()+'f' for v in values))
(O/'targets.cpp').write_text(src)
cmd=json.loads((O/'BUILD.json').read_text())['H0']['command']
cmd=[v for v in cmd if v!='-dynamiclib']
cmd[cmd.index(str(O/'build/H0/bridge.cpp'))]=str(O/'targets.cpp')
cmd[-1]=str(O/'targets-native')
runner.dump(O/'TARGETS-FROZEN-BEFORE.json',{'purpose':'Supplemental exact native parameter target ledger, no new audio candidate. Frozen before executable target outputs.','source_sha256':runner.sha(O/'targets.cpp'),'script_sha256':runner.sha(__file__),'command':cmd,'known_audio_results_already_observed':True})
c=subprocess.run(cmd,capture_output=True,text=True);(O/'targets-compile.log').write_text(c.stdout+c.stderr);assert c.returncode==0,c.stderr
out=subprocess.check_output([str(O/'targets-native')],text=True);(O/'TARGETS.csv').write_text(out)
rows=list(csv.DictReader(io.StringIO(out)))
runner.dump(O/'TARGETS-SUMMARY.json',{'distinct_float_requests':len(rows),'changed_F':sum(float(r['delta_F'])!=0 for r in rows),'changed_makeup':sum(float(r['delta_makeup'])!=0 for r in rows),'changed_threshold':sum(float(r['delta_threshold'])!=0 for r in rows),'maximum_abs_delta_F':max(abs(float(r['delta_F'])) for r in rows)})
