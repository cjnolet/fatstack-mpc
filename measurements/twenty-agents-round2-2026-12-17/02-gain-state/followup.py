from pathlib import Path
import ctypes,json,hashlib,subprocess
import numpy as np
O=Path(__file__).resolve().parent
SDK=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk/framework')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
source=(O/'build/H1/bridge.cpp').read_text()+r'''
extern "C" int resave(int mode,const unsigned char* bytes,int n,unsigned char* result){auto* p=make(mode);if(!p->internalLoadState(bytes,n)){delete p;return -1;}const auto& s=p->internalSaveState();int count=int(s.size());std::memcpy(result,s.data(),count);delete p;return count;}
extern "C" void metadata(int mode,float* range){auto* p=make(mode);range[0]=p->param(3).min;range[1]=p->param(3).max;delete p;}
'''
(O/'build/H1/followup-bridge.cpp').write_text(source)
protocol={'scope':'Additional prospective direct actual wide36 graph restoration at same requested physical Gain, normalized lane conversion by general formula, five actual native SDK load/save repetitions and per-mode metadata. Original successful legacy-mode result retained.','gates':{'db':2e-5,'max_FS':1e-6,'rms_FS':1e-6},'no_fitting':True,'known_selection':True,'automation_conversion':'Decode old SDK plain = float(-24+48*n); new n=float((plain+36)/72). External host lanes require explicit host migration; this test does not magically migrate them.'}
dump(O/'FOLLOWUP-PROTOCOL.json',protocol)
dump(O/'FOLLOWUP-FROZEN-BEFORE.json',{'files':{str(p):sha(p) for p in [O/'followup.py',O/'FOLLOWUP-PROTOCOL.json',O/'build/H1/followup-bridge.cpp',O/'H0.cpp',O/'H1.cpp',O/'RECORDS.json']}})
cmd=json.loads((O/'BUILD.json').read_text())[1]['command'];cmd=[s.replace('/bridge.cpp','/followup-bridge.cpp').replace('/render.dylib','/followup.dylib') for s in cmd];p=subprocess.run(cmd,capture_output=True,text=True);(O/'build/H1/followup-build.log').write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr
libs={k:ctypes.CDLL(str(O/('build/H0/render.dylib' if k=='H0' else 'build/H1/followup.dylib'))) for k in ['H0','H1']};P=ctypes.c_void_p
for lib in libs.values():
 lib.save.argtypes=[ctypes.c_int,P,ctypes.c_int,P];lib.inspect.argtypes=[ctypes.c_int,P,ctypes.c_int,P];lib.render.argtypes=[ctypes.c_int,P,ctypes.c_int,ctypes.c_int,P,P,ctypes.c_int,P,P,ctypes.c_int,ctypes.c_double]
libs['H1'].resave.argtypes=[ctypes.c_int,P,ctypes.c_int,P];libs['H1'].metadata.argtypes=[ctypes.c_int,P]
def save(label,mode,values,normalized=False):
 a=np.array(values,np.float32);b=ctypes.create_string_buffer(4096);n=libs[label].save(mode,a.ctypes.data,int(normalized),b);return b.raw[:n]
def inspect(label,mode,b):
 a=np.zeros(8,np.float32);assert libs[label].inspect(mode,b,len(b),a.ctypes.data);return a
rows=[];index=[]
for i,g in enumerate([-24.,-23.4567,-12.,-0.0001,0.,0.0001,0.123456,12.,23.4567,24.]):
 b0=save('H0',0,[-3,37,52,g]);oldvals=inspect('H0',0,b0);b1=save('H1',1,oldvals[:4]);values=inspect('H1',1,b1);repeated=b1
 for repeat in range(5):
  out=ctypes.create_string_buffer(4096);n=libs['H1'].resave(1,repeated,len(repeated),out);assert n>0;repeated=out.raw[:n]
 final=inspect('H1',1,repeated)
 sr=48000;n=16000;t=np.arange(n)/sr;rng=np.random.default_rng(1102);x=np.stack([.04*np.sin(2*np.pi*113*t)+.002*rng.standard_normal(n),.027*np.sin(2*np.pi*997*t)+.002*rng.standard_normal(n)],axis=1).astype(np.float32);x[:480]=0;x[8000:9600]=0
 times=np.array([2400,6857,15743],np.int32);oldnorms=np.array([.75,.5000021,.00123456],np.float32);physical=np.float32(-24)+np.float32(48)*oldnorms;widenorms=(physical+np.float32(36))/np.float32(72)
 ys={}
 for label,mode,b,norms in [('H0',0,b0,oldnorms),('H1',1,repeated,widenorms)]:
  y=np.empty_like(x);assert libs[label].render(mode,b,len(b),n,x.ctypes.data,y.ctypes.data,len(times),times.ctypes.data,norms.ctypes.data,127,float(sr))==0;assert np.isfinite(y).all();ys[label]=y
  f=O/'audio'/('wide-migration-'+label)/f'{i:03d}.npy';f.parent.mkdir(exist_ok=True);np.save(f,y);index.append({'gain':g,'model':label,'path':str(f.relative_to(O)),'sha256':sha(f)})
 d=ys['H1'].astype(float)-ys['H0'].astype(float);mx=float(np.max(abs(d)));rms=float(np.sqrt(np.mean(d*d)));db=float(values[3]-oldvals[3]);rows.append({'requested_gain':g,'old_physical_db':float(oldvals[3]),'wide_restored_db':float(values[3]),'db_delta':db,'five_repeat_delta_db':float(final[3]-values[3]),'five_repeat_binary_exact':repeated==b1,'max_FS':mx,'rms_FS':rms,'db_pass':abs(db)<=2e-5,'raw_pass':mx<=1e-6 and rms<=1e-6})
metadata={}
for mode,name in [(0,'legacy24'),(1,'wide36')]:
 a=np.zeros(2,np.float32);libs['H1'].metadata(mode,a.ctypes.data);metadata[name]=a.tolist()
# Concrete SDK ambiguity: loading old near-zero state directly in unchanged wide loader.
nearzero=save('H0',0,[-3,37,52,.0001]);old=inspect('H0',0,nearzero);wide=inspect('H1',1,nearzero)
result={'rows':rows,'metadata':metadata,'old_nearzero_in_static_wide_loader':{'old_db':float(old[3]),'new_db':float(wide[3]),'db_delta':float(wide[3]-old[3]),'passes_2e5':abs(float(wide[3]-old[3]))<=2e-5},'all_db_pass':all(r['db_pass'] for r in rows),'all_raw_pass':all(r['raw_pass'] for r in rows),'failed_raw_cases':sum(not r['raw_pass'] for r in rows),'max_FS':max(r['max_FS'] for r in rows),'max_rms_FS':max(r['rms_FS'] for r in rows)}
dump(O/'FOLLOWUP-RESULTS.json',result);dump(O/'FOLLOWUP-AUDIO-INDEX.json',index);dump(O/'FOLLOWUP-BUILD.json',{'command':cmd,'sha256':sha(O/'build/H1/followup.dylib')})
print(json.dumps({k:v for k,v in result.items() if k!='rows'},indent=2))
