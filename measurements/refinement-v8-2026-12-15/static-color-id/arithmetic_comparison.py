#!/usr/bin/env python3
"""One frozen float-target diagnostic; retained old ramp, no new reference audio."""
import argparse,ctypes,difflib,hashlib,json,subprocess,sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
HERE=Path(__file__).resolve().parent;OUT=HERE/'arithmetic-comparison';ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'tools'))
import validate_idle_gate_regression_v5 as api
V7=ROOT/'measurements/refinement-v7-2026-12-15/settled-controls'
V6=ROOT/'measurements/refinement-v6-2026-12-15/unseen-full-plugin'
SOURCE=ROOT/'measurements/refinement-v7-2026-12-15/candidate/Fatstack-v027.cpp'
RAMP=ROOT/'measurements/refinement-v6-2026-12-15/color-ramp-whole-path/paired_hp_colour_ramp.cpp'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def block(text,needle):
 start=text.index(needle);brace=text.index('{',start);depth=1;end=brace+1
 while depth:
  depth+=(text[end]=='{')-(text[end]=='}');end+=1
 return start,end,text[start:end]
TRACE=r'''
extern "C" __attribute__((visibility("default"))) void trace_static(const float* input,int frames,float color,float* output,double* trace) {
 mpc::ScopedDenormalsOff denormals;
 Fatstack dsp;float initial[4]={.8f,0.f,color,.5f};
 auto set=[&](){for(int k=0;k<4;++k)dsp.set(k,dsp.param(k).toPlain(initial[k]));};
 set();dsp.prepare(96000.,128);dsp.reset();
 std::vector<float> l(frames),r(frames),ol(frames),orr(frames);
 for(int n=0;n<frames;++n){l[n]=input[n*2];r[n]=input[n*2+1];}
 int next=0;const int points[4]={576000,1344000,2304000,2328000};
 for(int offset=0;offset<frames;) {
  if(offset>0 && offset<=384000 && offset%48000==0)set();
  int count=std::min(128,frames-offset);
  const float* in[]={l.data()+offset,r.data()+offset};float* out[]={ol.data()+offset,orr.data()+offset};
  mpc::ProcessContext c;c.inputs=in;c.outputs=out;c.numInputs=c.numOutputs=2;c.numFrames=count;c.sampleRate=96000.;dsp.process(c);offset+=count;
  if(next<4 && offset==points[next]) {
   double* t=trace+next*19;t[0]=offset;t[1]=dsp.colorFrequencyState;t[2]=dsp.colorGainState;
#ifdef OLD_RAMP
   const auto held=dsp.measuredColour.current;const auto target=MeasuredColourRamp::calculate(96000.,dsp.colorFrequencyState,dsp.colorGainState);
   for(int k=0;k<5;++k){t[3+k]=held[k];t[8+k]=target[k];}
#else
   auto held=dsp.colorEnd;auto target=colorFilter(96000.,dsp.colorFrequencyState,dsp.colorGainState);
   const double h[]={held.b0,held.b1,held.b2,held.a1,held.a2};const double q[]={target.b0,target.b1,target.b2,target.a1,target.a2};
   for(int k=0;k<5;++k){t[3+k]=h[k];t[8+k]=q[k];}
#endif
   const auto used=dsp.filters[0][2].c;const double u[]={used.b0,used.b1,used.b2,used.a1,used.a2};
   for(int k=0;k<5;++k)t[13+k]=u[k];t[18]=dsp.frameCount;++next;
  }
 }
 for(int n=0;n<frames;++n){output[n*2]=ol[n];output[n*2+1]=orr[n];}
}
'''
def cases():
 rows=[];plan=json.loads((V7/'plan-fatstack.json').read_text())
 for c in plan['cases']:
  for scalar in ['full','half']:rows.append({'cohort':'static32','rate':96000,'block':128,'case':c,'probe':scalar+'.wav','input':str(V7/'inputs'/(scalar+'.wav')),'golden':str(V7/'fatstack'/c['name']/(scalar+'.wav')),'reference':str(V7/'reference'/c['name']/(scalar+'.wav'))})
 for rate in [44100,48000,96000]:
  plan=json.loads((V6/f'plan-native-{rate}.json').read_text())
  for name in ['F0_C0_G0','F0_C11_Gneg7']:
   c=next(c for c in plan['cases'] if c['name']==name)
   for probe in ['active_broadband.wav','quiet_full_band_chirp.wav','loud_full_band_chirp.wav']:rows.append({'cohort':'existing18','rate':rate,'block':128,'case':c,'probe':probe,'input':str(V6/f'input-{rate}'/probe),'golden':str(V6/'actual-vst/generated-renders'/f'candidate-fresh-main-{rate}-b128'/name/probe),'reference':str(V6/f'reference-main-{rate}-b128'/name/probe)})
 for i,r in enumerate(rows):r['id']=f'{i:02d}-{r["case"]["name"]}-{r["rate"]}-{r["probe"][:-4]}'
 return rows
def prepare():
 OUT.mkdir(parents=True);base=SOURCE.read_text();ramp=RAMP.read_text();assert sha(SOURCE)=='ced2fbc53d2e99fdeddacf2992fad0de21e7e36ca637c7840bc34cf210213857'
 a,b,old=block(base,'Coefficients colorFilter(');_,_,target=block(ramp,'static std::array<float,5> calculate(')
 signature='static std::array<float,5> calculate(double rate,float frequency,float gainDb) {';assert target.startswith(signature)
 replacement=target.replace(signature,'Coefficients colorFilter(double rate,double frequencyValue,double gainDbValue) {',1)
 replacement=replacement.replace('#endif\n','#endif\n        const float frequency=static_cast<float>(frequencyValue),gainDb=static_cast<float>(gainDbValue);\n',1)
 changed=base[:a]+replacement+base[b:]
 (OUT/'H0.cpp').write_text(base);(OUT/'H1.cpp').write_text(changed);(OUT/'OLD-RAMP.cpp').write_text(ramp)
 (OUT/'H1.patch').write_text(''.join(difflib.unified_diff(base.splitlines(True),changed.splitlines(True),fromfile='frozen207 H0',tofile='one float target/double state/absolute interpolation H1')))
 declaration={'scope':'ONE private target-function diagnostic; no new reference/input, fitting, LUT, endpoint patch or production change.',
 'H0':'Frozen207 ced. Must reproduce all50 existing actual ARM goldens exactly.',
 'H1':'Replace only colorFilter with the exact existing float calculate body from rejected v6 ramp, explicitly converting its scalar inputs to float. Keep double signal state, current-setting targets, absolute double coefficient interpolation and first snap. Fixed BW1.893, sqrt(public dB) and zero-gain identity branch are inherited target-math assumptions, not newly selected.',
 'OLD-RAMP':'Unchanged rejected v6 whole-graph source, traced only from canonical cold/default state on actual v7 static full-level input at C0/.04/.11. Diagnostic only; never a candidate or previous-knob mapping.',
 'prior_audit':'v4 float target tests used float coefficient accumulation and inaccurate HPs. v6 float-state-only retained double target math; v6 floatRAMP also accumulated float endpoints and used float signal state. No prior exact joint-HP float target/double-state/absolute-interpolation combination found.',
 'predeclared_selection':'Diagnostic only. Report every full raw and after500ms error. Any production follow-up would require lower mean full raw RMS for F0/C.11 at each of3rates, no group worst-max increase>1e-6FS, no C0 pass-count loss, and all72 nonstatic Color history windows<=1e-6FS relative to own static output. No source/constant changes after this lock.',
 'static_scope':'All32 existing v7 Color histories/scales;18 v6 C0/C.11 white/chirp conditions. No independent generalization claim; existing13tone fits are descriptive effective LTI fits, not intended coefficient targets.',
 'trace':'Public-access-only instrumented copy; arithmetic/source payload unchanged. trace_static audio must match normal render_schedule before held coefficient inspection. Snapshots at identical original block boundaries6/14/24s and recording end24.25s.',
 'source_hashes':{'H0':sha(OUT/'H0.cpp'),'H1':sha(OUT/'H1.cpp'),'OLD-RAMP':sha(OUT/'OLD-RAMP.cpp')}}
 dump(OUT/'DECLARATION.json',declaration);dump(OUT/'CASES.json',{'records':cases()})
 sdk=OUT/'sdk';sdk.mkdir()
 for n in ['mpc_plugin.h','mpc_resources.h','mpc_vst2_abi.h']:(sdk/n).write_bytes((ROOT.parent/'mpc-plugin-builder-sdk/framework'/n).read_bytes())
 helper=ROOT/'plugins/Fatstack/src/FastApproxMath.h';builds={}
 for model in ['H0','H1','OLD-RAMP']:
  folder=OUT/'native-build'/model;folder.mkdir(parents=True);source=(OUT/(model+'.cpp')).read_text();assert source.count('private:')==1
  (folder/'model.cpp').write_text(source.replace('private:','public:',1));(folder/'FastApproxMath.h').write_bytes(helper.read_bytes());(folder/'bridge.cpp').write_text(api.BRIDGE+TRACE)
  command=['clang++','-std=c++17','-O3','-shared','-dynamiclib','-fvisibility=hidden','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-I'+str(sdk)]+(['-DOLD_RAMP=1'] if model=='OLD-RAMP' else [])+[str(folder/'bridge.cpp'),'-o',str(folder/'render.dylib')]
  result=subprocess.run(command,capture_output=True,text=True);(folder/'compile.log').write_text(result.stdout+result.stderr);assert result.returncode==0,result.stderr;builds[model]={'command':command,'returncode':0}
 dependencies=[Path(__file__),SOURCE,RAMP,Path(api.__file__),ROOT/'tools/render_candidate_matrix.py',HERE/'existing_transfer.py',HERE/'EXISTING-TRANSFER.json']+[p for p in OUT.rglob('*') if p.is_file()]
 for row in cases():dependencies += [Path(row[k]) for k in ['input','reference','golden']]
 dump(OUT/'FROZEN-BEFORE.json',{'before_any_native_output':True,'files':{str(p):sha(p) for p in dependencies},'builds':builds});print('Frozen one H1, exact old ramp, compiled models and50 prior cases before native output.',flush=True)
def check():
 pin=json.loads((OUT/'FROZEN-BEFORE.json').read_text())
 for p,h in pin['files'].items():assert sha(Path(p))==h,p
 return pin
def metric(a,b):
 e=a.astype(np.float64)-b.astype(np.float64)
 return {'max_abs_error':float(np.max(abs(e))),'rmse':float(np.sqrt(np.mean(e*e))),'exact':a.tobytes()==b.tobytes(),'different_float_words':int(np.count_nonzero(a.view(np.uint32)!=b.view(np.uint32))),'passes_1e_minus6':bool(np.max(abs(e))<=1e-6)}
def evaluate():
 check();dest=OUT/'native-audio';dest.mkdir();models={m:api.NativeRenderer(OUT/'native-build'/m/'render.dylib') for m in ['H0','H1','OLD-RAMP']};rows=[];outputs={};traces=[]
 for row in cases():
  rate,x=wavfile.read(row['input']);sr,ref=wavfile.read(row['reference']);_,gold=wavfile.read(row['golden']);assert rate==sr==row['rate'];rr={**row,'models':{}}
  for model in ['H0','H1']:
   y=api.render_audio(models[model],x,rate,128,row['case']['parameters'],row['case'].get('events',[]));assert np.isfinite(y).all()
   if model=='H0':assert y.tobytes()==gold.tobytes(),row['id']
   y.tofile(dest/(model+'-'+row['id']+'.f32'));outputs[model,row['id']]=y;rr['models'][model]={'full':metric(y,ref),'after500ms':metric(y[round(.5*rate):],ref[round(.5*rate):]),'audio_sha256':hashlib.sha256(y.tobytes()).hexdigest()}
  rows.append(rr)
 for color in [0.,.04,.11]:
  row=next(r for r in cases() if r['cohort']=='static32' and r['case']['name']=='C'+str(color).replace('.','p')+'_static' and r['probe']=='full.wav');rate,x=wavfile.read(row['input'])
  for model in ['H0','H1','OLD-RAMP']:
   y=np.empty_like(x);state=np.full((4,19),np.nan,np.float64);fn=models[model].library.trace_static;f32=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');f64=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS');fn.argtypes=[f32,ctypes.c_int,ctypes.c_float,f32,f64];fn.restype=None;fn(x,len(x),color,y,state)
   normal=outputs.get((model,row['id']))
   if normal is None:normal=api.render_audio(models[model],x,rate,128,row['case']['parameters'],row['case'].get('events',[]));normal.tofile(dest/(model+'-'+row['id']+'.f32'));outputs[model,row['id']]=normal
   assert np.array_equal(y.view(np.uint32),normal.view(np.uint32)),('trace altered output',model,color);assert np.isfinite(state).all()
   traces.append({'model':model,'color':color,'normal_audio_sha256':hashlib.sha256(normal.tobytes()).hexdigest(),'trace_audio_bitwise_equal':True,'states':[{'frame':int(s[0]),'frequency_state':s[1],'gain_state':s[2],'held_coefficients':s[3:8].tolist(),'current_target_coefficients':s[8:13].tolist(),'last_used_coefficients':s[13:18].tolist(),'frame_count':int(s[18])} for s in state]})
 static=[]
 for row in cases():
  if row['cohort']!='static32':continue
  name=row['case']['name'];history=name.rsplit('_',1)[1];cold=name.rsplit('_',1)[0]+'_static';other=next(q for q in cases() if q['cohort']=='static32' and q['case']['name']==cold and q['probe']==row['probe'])
  if history=='static':continue
  for wait in [2,10,20]:
   start=(4+wait)*96000;static.append({'case':name,'probe':row['probe'],'wait_seconds':wait,**metric(outputs['H1',row['id']][start:start+24000],outputs['H1',other['id']][start:start+24000])})
 summary=[]
 for rate in [44100,48000,96000]:
  for name in ['F0_C0_G0','F0_C11_Gneg7']:
   selected=[r for r in rows if r['cohort']=='existing18' and r['rate']==rate and r['case']['name']==name];summary.append({'rate':rate,'case':name,'recordings':len(selected),**{m:{'mean_full_rmse':float(np.mean([r['models'][m]['full']['rmse'] for r in selected])),'worst_full_max':max(r['models'][m]['full']['max_abs_error'] for r in selected),'passes_1e_minus6':sum(r['models'][m]['full']['passes_1e_minus6'] for r in selected)} for m in ['H0','H1']}})
 check();dump(OUT/'RESULTS.json',{'all50_H0_actual_ARM_goldens_exact':True,'rows':rows,'existing18_summary':summary,'static72_windows':static,'all_static_windows_pass':all(r['passes_1e_minus6'] for r in static),'static_worst_max':max(r['max_abs_error'] for r in static),'traces':traces,'scope':'Diagnostic existing-data selection only; no production model, new reference, LUT or endpoint patch.'});print(json.dumps({'existing18_summary':summary,'static_worst_max':max(r['max_abs_error'] for r in static),'traces':[{k:r[k] for k in ['model','color','trace_audio_bitwise_equal']} for r in traces]},indent=2),flush=True)
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['prepare','evaluate']);globals()[parser.parse_args().stage]()
