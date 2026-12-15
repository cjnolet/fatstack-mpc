#!/usr/bin/env python3
"""Own H0-only checkpoints on two existing neutral startup witnesses."""
from pathlib import Path
import ctypes,json,subprocess,hashlib
import numpy as np
from scipy.io import wavfile
import run as study

OUT=Path(__file__).resolve().parent
HEADER=r'''
struct TracePoint {double frame,tag,channel,value;};
static std::vector<TracePoint> tracePoints;
__attribute__((noinline)) static void point(uint64_t frame,int tag,int channel,double value) {
    if(frame>=400 && frame<=760)tracePoints.push_back({double(frame),double(tag),double(channel),value});
}
'''
EXPORT=r'''
extern "C" __attribute__((visibility("default"))) size_t trace_count(){return tracePoints.size();}
extern "C" __attribute__((visibility("default"))) void trace_copy(double* target){
 for(size_t n=0;n<tracePoints.size();++n){const auto& p=tracePoints[n];target[n*4]=p.frame;target[n*4+1]=p.tag;target[n*4+2]=p.channel;target[n*4+3]=p.value;}
}
'''
TAGS={0:'raw_input',10:'HP1_output',11:'HP2_output',12:'Color_output',20:'inputGain_input',21:'inputGain_output',22:'inputGain_factor',
 30:'compressor_level',31:'envelope_previous',32:'envelope_updated',33:'detector_ratio',34:'reduction',35:'threshold',36:'linearGain',37:'fatGain',38:'rawMakeup',
 40:'compressor_output',50:'limiter_input',51:'limiter_output',52:'limiter_knee_start',53:'Output_gain'}

def main():
 study.check();folder=OUT/'H0-startup-trace';folder.mkdir();source=(OUT/'H0.cpp').read_text()
 def replace(old,new):
  nonlocal source
  assert source.count(old)==1,old;source=source.replace(old,new)
 replace('const bool newActivation=!activated && IdleGate::hot(a[0],a[1],count);',
  'for(int ch=0;ch<2;++ch)for(int n=0;n<count;++n)point(frameCount+n,0,ch,a[ch][n]);\n            const bool newActivation=!activated && IdleGate::hot(a[0],a[1],count);')
 replace('idleGates[stage].end(a[0],a[1],b[0],b[1],count,sampleRate);',
  'for(int ch=0;ch<2;++ch)for(int n=0;n<count;++n)point(frameCount-count+n,10+stage,ch,b[ch][n]);\n                idleGates[stage].end(a[0],a[1],b[0],b[1],count,sampleRate);')
 replace('idleGates[3].end(a[0],a[1],b[0],b[1],count,sampleRate);',
  '''for(int ch=0;ch<2;++ch)for(int n=0;n<count;++n) {
                point(frameCount-count+n,20,ch,a[ch][n]);point(frameCount-count+n,21,ch,b[ch][n]);point(frameCount-count+n,22,ch,p[n].inGain);
            }
            idleGates[3].end(a[0],a[1],b[0],b[1],count,sampleRate);''')
 replace('envelope=std::fma(level>envelope?attack:release,level-envelope,envelope);',
  '''point(frameCount-count+n,30,0,level);point(frameCount-count+n,31,0,envelope);
                envelope=std::fma(level>envelope?attack:release,level-envelope,envelope);''')
 needle='''?fatstackMath::pow(static_cast<float>(std::min(ratio,double(std::numeric_limits<float>::max()))),-.9f):1;'''
 replace(needle,needle+'''
                point(frameCount-count+n,32,0,envelope);point(frameCount-count+n,33,0,ratio);point(frameCount-count+n,34,0,reduction);
                point(frameCount-count+n,35,0,p[n].threshold);point(frameCount-count+n,36,0,linear);point(frameCount-count+n,37,0,p[n].fatGain);point(frameCount-count+n,38,0,p[n].rawMakeup);''')
 replace('idleGates[4].end(a[0],a[1],b[0],b[1],count,sampleRate);',
  'for(int ch=0;ch<2;++ch)for(int n=0;n<count;++n)point(frameCount-count+n,40,ch,b[ch][n]);\n            idleGates[4].end(a[0],a[1],b[0],b[1],count,sampleRate);')
 replace('idleGates[5].end(a[0],a[1],b[0],b[1],count,sampleRate);',
  '''for(int ch=0;ch<2;++ch)for(int n=0;n<count;++n) {
                point(frameCount-count+n,50,ch,a[ch][n]*limiterUnityGain);point(frameCount-count+n,51,ch,b[ch][n]);point(frameCount-count+n,52,ch,ceiling*p[n].knee);point(frameCount-count+n,53,ch,p[n].outGain);
            }
            idleGates[5].end(a[0],a[1],b[0],b[1],count,sampleRate);''')
 (folder/'model.cpp').write_text(source);(folder/'FastApproxMath.h').write_bytes((OUT/'FastApproxMath.h').read_bytes())
 bridge=study.api.BRIDGE.replace('#include "model.cpp"',HEADER+'\n#include "model.cpp"').replace(' mpc::ScopedDenormalsOff denormals;',' tracePoints.clear();\n mpc::ScopedDenormalsOff denormals;')+EXPORT
 (folder/'bridge.cpp').write_text(bridge)
 lock=json.loads((OUT/'FROZEN-BEFORE.json').read_text());command=lock['flags']+['-I'+str(OUT/'sdk'),str(folder/'bridge.cpp'),'-o',str(folder/'render.dylib')]
 p=subprocess.run(command,capture_output=True,text=True);(folder/'compile.log').write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr
 records=json.loads((OUT/'DATASETS.json').read_text())['records'];selected=[r for r in records if r['cohort']=='v6fresh243' and r['rate']==44100 and r['block']==128 and r['case']['name']=='F0_C0_G0' and r['probe'] in ['channel_asymmetry.wav','transient_train.wav']]
 assert len(selected)==2
 study.dump(folder/'FROZEN-BEFORE.json',{'before_trace_outputs':True,'purpose':'Two own-H0 neutral startup checkpoints only; no alternate algorithm/new reference/parameter grid.',
  'command':command,'files':{str(p.relative_to(OUT)):study.sha(p) for p in folder.iterdir() if p.is_file()},
  'existing_source_lock_sha256':study.sha(OUT/'FROZEN-BEFORE.json'),'cases':[r['id'] for r in selected],'tags':TAGS,
  'precision':'Buffers/control calculations are original H0 types; values exported as exact double. HP processMeasured returns promoted float; InputGain/threshold/makeup/reduction controls originate float, envelope/ratio/Color signal state are double.'})
 renderer=study.api.NativeRenderer(folder/'render.dylib');fn=renderer.library.trace_copy;fn.argtypes=[np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')];fn.restype=None;count=renderer.library.trace_count;count.argtypes=[];count.restype=ctypes.c_size_t
 reports=[]
 for r in selected:
  rate,x=wavfile.read(r['input']);_,gold=wavfile.read(r['golden']);_,ref=wavfile.read(r['reference']);c=r['case'];z=study.api.render_audio(renderer,x,rate,r['block'],c['parameters'],c.get('events',[]))
  assert z.tobytes()==gold.tobytes(),('Trace changed public output',r['id'])
  points=np.empty((count(),4),np.float64);fn(points);fr,ch=map(int,np.unravel_index(np.argmax(abs(z.astype(float)-ref)),z.shape));context=[]
  for n in range(fr-3,fr+4):
   fields={}
   for row in points[points[:,0]==n]:
    tag,channel=int(row[1]),int(row[2]);value=float(row[3]);fields.setdefault(TAGS[tag],{})[str(channel)]={'value':value,'double_hex':value.hex()}
   context.append({'frame':n,'candidate_output':z[n].astype(float).tolist(),'reference_output':ref[n].astype(float).tolist(),
    'reference_div_candidate':(ref[n].astype(float)/z[n]).tolist(),'fields':fields})
  reports.append({'id':r['id'],'probe':r['probe'],'rate':rate,'maximum_frame':fr,'maximum_channel':ch,'instrumented_complete_output_matches_golden':True,
   'complete_output_sha256':hashlib.sha256(z.tobytes()).hexdigest(),'context_previous_and_next3frames':context})
 study.check();study.dump(folder/'RESULTS.json',{'scope':'Own source internals plus existing public outputs only. Internal reference state is not observed. No correction/gain fit applied to primary audio.',
  'all_whole_output_bytes_unchanged':True,'rows':reports})
 for r in reports:
  at=next(v for v in r['context_previous_and_next3frames'] if v['frame']==r['maximum_frame']);f=at['fields']
  print(r['probe'],r['maximum_frame'],'ratio',f['detector_ratio'],'reduction',f['reduction'],'level',f['compressor_level'],'envelope previous',f['envelope_previous'],'limiter inputs',f['limiter_input'],'knee',f['limiter_knee_start'],flush=True)

if __name__=='__main__':main()
