from pathlib import Path
import json,hashlib,subprocess,ctypes,struct,difflib,xml.etree.ElementTree as ET
import numpy as np
O=Path(__file__).resolve().parent
S=O.parent/'shared'; M=Path('/Users/cnolet/.codex/worktrees/fatstack-twenty-short-wake/fatstack-mpc')
SDK=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk/framework')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
base=(S/'baseline.cpp').read_text()
cand=base.replace('Fatstack() : mpc::Plugin(makeInfo())','Fatstack(bool legacyGain = false) : mpc::Plugin(makeInfo())').replace('"Gain", -24.f, 24.f','"Gain", legacyGain ? -24.f : -36.f, legacyGain ? 24.f : 36.f')
assert cand!=base
(O/'H0.cpp').write_text(base);(O/'H1.cpp').write_text(cand)
(O/'candidate.patch').write_text(''.join(difflib.unified_diff(base.splitlines(True),cand.splitlines(True),fromfile='a/Fatstack.cpp',tofile='b/Fatstack.cpp')))
bridge=r'''
#include "mpc_plugin.h"
#undef MPC_PLUGIN_ENTRY
#define MPC_PLUGIN_ENTRY(X)
#include "model.cpp"
#include <vector>
#include <cstring>
static Fatstack* make(int mode){
#ifdef CANDIDATE
 return new Fatstack(mode==0);
#else
 return new Fatstack();
#endif
}
extern "C" int save(int mode,const float* values,int normalized,unsigned char* bytes){
 auto* p=make(mode); for(int i=0;i<4;++i){if(normalized)p->setNormalised(i,values[i]);else p->set(i,values[i]);}
 const auto& s=p->internalSaveState();int n=int(s.size());std::memcpy(bytes,s.data(),n);delete p;return n;
}
extern "C" int inspect(int mode,const unsigned char* bytes,int n,float* values){
 auto* p=make(mode);bool ok=p->internalLoadState(bytes,n);for(int i=0;i<4;++i){values[i]=p->get(i);values[i+4]=p->getNormalised(i);}delete p;return ok;
}
extern "C" int render(int mode,const unsigned char* bytes,int size,int count,const float* input,float* output,int events,const int* times,const float* norms,int block,double rate){
 auto* p=make(mode);if(!p->internalLoadState(bytes,size)){delete p;return 1;}
 mpc::ScopedDenormalsOff guard;p->prepare(rate,block);p->reset();
 std::vector<float> l(count),r(count),ol(count),orr(count);
 for(int i=0;i<count;++i){l[i]=input[2*i];r[i]=input[2*i+1];}
 int at=0,e=0;while(at<count){while(e<events&&times[e]==at){p->setNormalised(3,norms[e]);++e;}
 int end=std::min(count,at+block);if(e<events)end=std::min(end,times[e]);if(end<=at){delete p;return 2;}
 const float* in[]={l.data()+at,r.data()+at};float* out[]={ol.data()+at,orr.data()+at};mpc::ProcessContext c;c.inputs=in;c.outputs=out;c.numInputs=c.numOutputs=2;c.numFrames=end-at;c.sampleRate=rate;p->process(c);at=end;}
 for(int i=0;i<count;++i){output[2*i]=ol[i];output[2*i+1]=orr[i];}delete p;return 0;
}
'''
for label,src in [('H0',base),('H1',cand)]:
 d=O/'build'/label;d.mkdir(parents=True,exist_ok=True);(d/'model.cpp').write_text(src);(d/'bridge.cpp').write_text(bridge);(d/'FastApproxMath.h').write_bytes((S/'FastApproxMath.h').read_bytes())
protocol={'hypothesis':'Constructor-selected per-instance range: restore recognized legacy state with legacy ±24 metadata and math; fresh instance ±36. All DSP code unchanged. Native SDK actual serialization/restoration, Python strict outer versioned envelope and recognized desktop XML fixtures. No claim of JUCE-host deployment.', 'gates':{'db_error':2e-5,'raw_max_FS':1e-6,'raw_rms_FS':1e-6,'finite':True},'formats':'MPCP v1/v2 accepted only with explicit legacy provenance; unversioned FATSTACK XML from pinned old wrapper recognized plain dB; versioned envelope explicitly carries mode and saved format. Ambiguous untagged SDK chunks rejected. No numeric guessing.', 'automation':'Every subsequent normalized event retains mode semantics. Fresh .75 =>18; legacy .75 =>12. Cannot drop into unchanged static-range JUCE AudioParameterFloat or SDK loader: constructor mode is selected before enumeration in this prototype. Requires host range metadata rebinding/notification or versioned parameter/UID. Not shippable unchanged.', 'selection':'Synthetic deterministic audio and state positions prospective; no reference accuracy claim. Current c655 DSP H0; all audio complete, no trim or alignment.', 'realtime':'All state parsing/serialization and construction outside process; process code unchanged; vectors in offline harness only.'}
dump(O/'PROTOCOL.json',protocol)
gains=[-24.,-23.4567,-12.,-0.0001,0.,0.0001,0.123456,12.,23.4567,24.]
records=[]
for fmt in ['SDKv1','SDKv2','desktopXML']:
 for g in gains:records.append({'id':fmt+'/'+str(g),'format':fmt,'gain':g,'rate':48000,'block':127,'events':False})
for rate in [44100,48000,96000]:
 for block in [32,127,512]:records.append({'id':f'automation/{rate}/{block}','format':'SDKv2','gain':12.,'rate':rate,'block':block,'events':True})
records += [{'id':'fresh/'+str(g),'format':'new','gain':g,'rate':48000,'block':127,'events':False} for g in [-36.,-24.,0.,24.,36.]]
dump(O/'RECORDS.json',records)
files=[O/'run.py',O/'PROTOCOL.json',O/'RECORDS.json',O/'H0.cpp',O/'H1.cpp',O/'candidate.patch']+list((O/'build').rglob('*.cpp'))+list((O/'build').rglob('*.h'))+[SDK/'mpc_plugin.h']
dump(O/'FROZEN-BEFORE.json',{'before_build_and_output':True,'files':{str(p):sha(p) for p in files},'baseline_raw_sha256':sha(S/'baseline.cpp')})
libs={};build=[]
for label in ['H0','H1']:
 d=O/'build'/label;cmd=['/Library/Developer/CommandLineTools/usr/bin/clang++','-std=c++17','-O3','-fno-fast-math','-ffp-contract=off','-fno-associative-math','-dynamiclib','-nostdinc++','-isysroot','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-I',str(SDK),str(d/'bridge.cpp'),'-o',str(d/'render.dylib')]
 if label=='H1':cmd.insert(1,'-DCANDIDATE=1')
 p=subprocess.run(cmd,capture_output=True,text=True);(d/'build.log').write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr
 lib=ctypes.CDLL(str(d/'render.dylib'));ptr=ctypes.c_void_p
 lib.save.argtypes=[ctypes.c_int,ptr,ctypes.c_int,ptr];lib.inspect.argtypes=[ctypes.c_int,ptr,ctypes.c_int,ptr];lib.render.argtypes=[ctypes.c_int,ptr,ctypes.c_int,ctypes.c_int,ptr,ptr,ctypes.c_int,ptr,ptr,ctypes.c_int,ctypes.c_double];libs[label]=lib;build.append({'command':cmd,'sha256':sha(d/'render.dylib')})
dump(O/'BUILD.json',build)
def save(label,mode,g):
 a=np.array([-3,37,52,g],np.float32);b=ctypes.create_string_buffer(4096);n=libs[label].save(mode,a.ctypes.data,0,b);return b.raw[:n]
def inspect(label,mode,b):
 a=np.zeros(8,np.float32);assert libs[label].inspect(mode,b,len(b),a.ctypes.data)==1;return a
# Fully parse the actual SDK structure; reject unknown versions, IDs/order, non-finite data, trailing bytes.
IDS=['output','fatness','color','gain']
def parse(b):
 assert b[:4]==b'MPCP';v,n=struct.unpack_from('<II',b,4);assert v in [1,2] and n==4;at=12;rows=[]
 for expected in IDS:
  ln=b[at];at+=1;pid=b[at:at+ln].decode();at+=ln;assert pid==expected
  plain=struct.unpack_from('<f',b,at)[0];at+=4;norm=None
  if v==2:norm=struct.unpack_from('<f',b,at)[0];at+=4
  assert np.isfinite(plain) and (norm is None or (np.isfinite(norm) and 0<=norm<=1));rows.append((pid,plain,norm))
 extra=struct.unpack_from('<I',b,at)[0];at+=4;assert extra==0 and at==len(b)
 return v,rows

def v1(b):
 _,rows=parse(b);out=b'MPCP'+struct.pack('<II',1,4)
 for pid,p,n in rows:out+=bytes([len(pid)])+pid.encode()+struct.pack('<f',p)
 return out+struct.pack('<I',0)
def envelope(b,mode):return json.dumps({'schema':'FATSTACK-Gain-State','version':1,'gain_mode':mode,'payload_format':'MPCP','payload_hex':b.hex()},sort_keys=True).encode()
def restore(b,provenance=None):
 if b.startswith(b'{'):
  x=json.loads(b);assert x['schema']=='FATSTACK-Gain-State' and x['version']==1 and x['gain_mode'] in ['legacy24','wide36'] and x['payload_format']=='MPCP';raw=bytes.fromhex(x['payload_hex']);parse(raw);return int(x['gain_mode']=='wide36'),raw
 if b.startswith(b'MPCP'):
  parse(b)
  if provenance!='pinned-c655-legacy24':raise ValueError('ambiguous untagged MPCP: explicit range provenance required')
  return 0,b
 if b.startswith(b'<'):
  x=ET.fromstring(b)
  if provenance!='pinned-old-JUCE-plain-XML':raise ValueError('unversioned XML requires pinned wrapper provenance')
  assert x.tag=='FATSTACK' and set(x.attrib)==set(IDS+['program']);vals=np.array([float(x.attrib[k]) for k in IDS],np.float32);assert np.isfinite(vals).all();buf=ctypes.create_string_buffer(4096);n=libs['H1'].save(0,vals.ctypes.data,0,buf);return 0,buf.raw[:n]
 raise ValueError('unknown format')
results=[];index=[];fixtures=O/'statefixtures';fixtures.mkdir(exist_ok=True)
for i,r in enumerate(records):
 new=r['format']=='new';mode=int(new);original=save('H1' if new else 'H0',mode,r['gain']);old=original
 if r['format']=='SDKv1':old=v1(old)
 if r['format']=='desktopXML':
  vals=inspect('H0',0,old);x=ET.Element('FATSTACK',program='0',**{k:format(float(vals[j]),'.17g') for j,k in enumerate(IDS)});old=ET.tostring(x)
 if new:old=envelope(old,'wide36')
 (fixtures/f'{i:03d}.state').write_bytes(old)
 provenance='pinned-old-JUCE-plain-XML' if r['format']=='desktopXML' else 'pinned-c655-legacy24'
 restored_mode,raw=restore(old,provenance);assert restored_mode==mode
 # Resave/reparse explicit mode; repeat actual native load/save semantics 5 times.
 tagged=envelope(raw,'wide36' if new else 'legacy24');(fixtures/f'{i:03d}-versioned.state').write_bytes(tagged);mode2,raw2=restore(tagged);assert (mode2,raw2)==(mode,raw)
 vals=inspect('H1',mode,raw);baselinevals=inspect('H1' if new else 'H0',mode,original)
 n=r['rate']//3;t=np.arange(n)/r['rate'];rng=np.random.default_rng(1102);x=np.stack([.04*np.sin(2*np.pi*113*t)+.002*rng.standard_normal(n),.027*np.sin(2*np.pi*997*t)+.002*rng.standard_normal(n)],axis=1).astype(np.float32);x[:r['rate']//100]=0;x[n//2:n//2+r['rate']//30]=0
 times=np.array([r['rate']//20,r['rate']//7,n-257] if r['events'] else [],np.int32);norms=np.array([.75,.5000021,.00123456] if r['events'] else [],np.float32)
 ys={}
 for label in ['H0','H1'] if not new else ['H1']:
  y=np.empty_like(x);chunk=raw if label=='H1' else original
  assert libs[label].render(mode,chunk,len(chunk),n,x.ctypes.data,y.ctypes.data,len(times),times.ctypes.data,norms.ctypes.data,r['block'],float(r['rate']))==0
  assert np.isfinite(y).all();dest=O/'audio'/label;dest.mkdir(parents=True,exist_ok=True);f=dest/f'{i:03d}.npy';np.save(f,y);index.append({'id':r['id'],'model':label,'path':str(f.relative_to(O)),'sha256':sha(f),'shape':list(y.shape)});ys[label]=y
 delta=ys['H1'].astype(float)-ys.get('H0',ys['H1']).astype(float);mx=float(np.max(abs(delta)));rms=float(np.sqrt(np.mean(delta*delta)));db=float(vals[3]-baselinevals[3]);results.append({'id':r['id'],'physical_gain_before':float(baselinevals[3]),'physical_gain_after':float(vals[3]),'gain_delta_db':db,'mode':mode,'max_FS':mx,'rms_FS':rms,'audio_exact':mx==0,'db_pass':abs(db)<=2e-5,'raw_pass':mx<=1e-6 and rms<=1e-6,'fresh_no_old_comparison':new,'native_normalized_after':float(vals[7])})
rejections=[]
for name,b,prov in [('untagged-legacy-sdk',save('H0',0,12),None),('untagged-wide-sdk',save('H1',1,18),None),('unknown-version',b'MPCP'+struct.pack('<II',3,4),None),('xml-without-provenance',b'<FATSTACK program="0" output="0" fatness="0" color="0" gain="0"/>',None)]:
 try:restore(b,prov);rejections.append({'case':name,'rejected':False})
 except (ValueError,AssertionError,struct.error):rejections.append({'case':name,'rejected':True})
dump(O/'RESULTS.json',{'records':results,'rejections':rejections,'legacy_automation_075_db':float(np.float32(-24)+np.float32(48)*np.float32(.75)),'fresh_automation_075_db':float(np.float32(-36)+np.float32(72)*np.float32(.75))})
dump(O/'AUDIO-INDEX.json',index)
dump(O/'SUMMARY.json',{'legacy_records':sum(not r['fresh_no_old_comparison'] for r in results),'fresh_records':sum(r['fresh_no_old_comparison'] for r in results),'all_db_pass':all(r['db_pass'] for r in results),'all_raw_pass':all(r['raw_pass'] for r in results),'all_legacy_audio_exact':all(r['audio_exact'] for r in results if not r['fresh_no_old_comparison']),'max_db_error':max(abs(r['gain_delta_db']) for r in results),'max_FS':max(r['max_FS'] for r in results),'all_ambiguous_rejected':all(r['rejected'] for r in rejections)})
for p,h in json.loads((O/'FROZEN-BEFORE.json').read_text())['files'].items():assert sha(p)==h,p
print((O/'SUMMARY.json').read_text())
