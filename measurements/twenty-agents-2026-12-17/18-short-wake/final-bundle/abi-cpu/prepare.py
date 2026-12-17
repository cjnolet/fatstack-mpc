from pathlib import Path
import json,hashlib,shutil
O=Path(__file__).resolve().parent;R=O.parents[1];P=O.parents[3]/'fatstack-parallel-round2-20261217/stereo-link/minimal-wake-cpu'
# Resolve workspace-root pattern explicitly; all imported execution code copied prospectively.
P=Path('/Users/cnolet/Documents/New project 2/fatstack-parallel-round2-20261217/stereo-link/minimal-wake-cpu')
s=(P/'benchmark.cpp').read_text()
s=s.replace('int rate,block,repeat,model,call;','int rate,block,repeat,model,call,prefix;')
s=s.replace('int rate,block,repeat,model,prefixCalls,latency;','int rate,block,repeat,model,prefixCalls,latency,prefix;')
s=s.replace('for(int block:{32,128})','for(double seconds:{.005,.02,.08,.25,.75})')
s=s.replace('  int m=(rep&1)?1-order:order;','  const int block=32; const int prefix=32*int(rate*seconds/32);\n  int m=(rep&1)?1-order:order;')
s=s.replace('const int prefixCalls=int(std::ceil(1.25*rate/block));','const int prefixCalls=prefix/block;')
a='''  e->setParameter(e,1,1.f);require(e->getParameter(e,1)==1.f,"Fatness step readback");
  e->processReplacing(e,in,out,block);ph=hashBlock(ph,outL,outR);host.time.samplePos+=block;'''
b='''  e->setParameter(e,1,1.f);e->setParameter(e,3,.75f);require(e->getParameter(e,1)==1.f&&e->getParameter(e,3)==.75f,"target readback");'''
assert s.count(a)==1;s=s.replace(a,b).replace('call<16','call<1')
a='inL[n]=float(.08*std::sin(6.283185307179586*431.*(frame+1)/rate));inR[n]=float(.035*std::cos(6.283185307179586*719.*(frame+1)/rate));'
assert s.count(a)==1;s=s.replace(a,'inL[n]=.137f;inR[n]=-.193f;')
s=s.replace('calls.push_back({rate,block,rep,m,call,ns,','calls.push_back({rate,block,rep,m,call,prefix,ns,').replace('runs.push_back({rate,block,rep,m,prefixCalls,e->initialDelay,ph,th});','runs.push_back({rate,block,rep,m,prefixCalls,e->initialDelay,prefix,ph,th});')
s=s.replace('<<r.rate<<",\\\"frames\\\":"','<<r.rate<<",\\\"prefix\\\":"<<r.prefix<<",\\\"frames\\\":"')
s=s.replace('additional_post_target_zero_callbacks\\\":1','additional_post_target_zero_callbacks\\\":0')
(O/'benchmark.cpp').write_text(s)
for label,source in [('H0',R/'trial/H0.cpp'),('H1',R/'final-bundle/candidate.cpp')]:
 d=O/label;d.mkdir();shutil.copyfile(source,d/'model.cpp');shutil.copyfile(R/'trial/build/H1/FastApproxMath.h',d/'FastApproxMath.h')
shutil.copyfile(P/'benchmark.cpp',O/'original-harness-snapshot.cpp')
