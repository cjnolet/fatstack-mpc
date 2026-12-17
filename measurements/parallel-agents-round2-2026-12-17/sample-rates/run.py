from pathlib import Path
import ctypes,difflib,hashlib,json,shutil,subprocess,sys
import numpy as np
from scipy.io import wavfile
O=Path(__file__).resolve().parent
R=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
D=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc')
S=D/'measurements/refinement-v19-2026-12-16/sleep-target-snap/source209'
HOST=D/'build-mac/FatstackRender_artefacts/Release/FatstackRender'
PLUGIN=Path('/Library/Audio/Plug-Ins/VST3/SausageFattener.vst3')
BRIDGE=Path('/Users/cnolet/Documents/New project 2/fatstack-parallel-20261217/color-targets/build/H0/bridge.cpp')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):Path(p).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def anchors(rate):return rate in [44100,48000,96000]
def prepare():
 assert not (O/'FROZEN-BEFORE.json').exists()
 source=(R/'plugins/Fatstack/src/Fatstack.cpp').read_text();assert sha(R/'plugins/Fatstack/src/Fatstack.cpp')=='677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6'
 helper='''// Private off-anchor generalization: nominal RBJ Float high-pass design.
Coefficients nominalFloatHp(double rate,float frequency) {
    const float w=2.f*static_cast<float>(pi)*frequency/static_cast<float>(rate);
    const float cosine=std::cos(w), alpha=std::sin(w)/(2.f*(2.f/3.f));
    const float scale=1.f/(1.f+alpha);
    const float b0=(1.f+cosine)*.5f*scale;
    return {b0,-2.f*b0,b0,-2.f*cosine*scale,(1.f-alpha)*scale};
}
'''
 point='double colorFrequency(double color) {';assert source.count(point)==1
 candidate=source.replace(point,helper+point)
 point='        linearGain = db(parameters[4]);';assert candidate.count(point)==1
 candidate=candidate.replace(point,'''        if(std::abs(sampleRate-44100.)>=.5 && std::abs(sampleRate-48000.)>=.5 && std::abs(sampleRate-96000.)>=.5) {
            highpassTarget[0]=nominalFloatHp(sampleRate,20.f);
            highpassTarget[1]=nominalFloatHp(sampleRate,30.f);
        }
'''+point)
 point='(stage<2 && identifiedHpPair)\n                        ?filters[ch][stage].processMeasured';assert candidate.count(point)==1
 candidate=candidate.replace(point,'(stage<2)\n                        ?filters[ch][stage].processMeasured')
 # This condition only broadens Float HP signal arithmetic; all established
 # anchors already use the same branch. Color, gains, dynamics remain inherited.
 (O/'H0.cpp').write_text(source);(O/'H1.cpp').write_text(candidate)
 (O/'H1.patch').write_text(''.join(difflib.unified_diff(source.splitlines(True),candidate.splitlines(True),fromfile='H2 physical fallback',tofile='nominal Float HP fallback')))
 paths=[Path(__file__),O/'H0.cpp',O/'H1.cpp',O/'H1.patch',HOST,R/'plugins/Fatstack/src/Fatstack.cpp',BRIDGE]
 records=[]
 for rate in [48000,88200,96000,192000]:
  p=O/f'input-{rate}';p.mkdir()
  t=np.arange(rate*2,dtype=np.float64)/rate
  a=sum(np.sin(2*np.pi*f*t+0.17*k) for k,f in enumerate([23,47,109,431,1973,7039]))*.0002
  b=sum(np.sin(2*np.pi*f*t+0.31*k+0.4) for k,f in enumerate([29,61,137,557,2477,8317]))*.0002
  probes={'quiet_multisine':np.stack([a,b],axis=1).astype(np.float32)}
  y=np.zeros((rate*2,2),np.float32);y[:rate//50,0]=.001;y[:rate//73,1]=-.0007
  y[rate//3:rate//3+rate//37,0]=-.0008;y[rate//2:rate//2+rate//41,1]=.0009
  probes['signed_steps']=y
  for name,x in probes.items():wavfile.write(p/(name+'.wav'),rate,x);paths.append(p/(name+'.wav'))
  plan={'cases':[{'name':f'F{f}_C0_G0','parameters':{'0':f/100,'1':0.,'2':.5}} for f in [0,50]]}
  dump(O/f'plan-reference-{rate}.json',plan);paths.append(O/f'plan-reference-{rate}.json')
  for f in [0,50]:
   for name in probes:
    records.append({'index':len(records),'rate':rate,'block':128,'case':f'F{f}_C0_G0','probe':name,'input':str(p/(name+'.wav')),'reference':str(O/f'reference-{rate}'/f'F{f}_C0_G0'/(name+'.wav')),'initial':[.8,f/100,0.,.5],'anchor_control':anchors(rate)})
 dump(O/'RECORDS.json',records);paths.append(O/'RECORDS.json')
 dump(O/'PROTOCOL.json',{'hypothesis':'At unmeasured rates only, replace interpolated physical HP parameters with one nominal20/30Hz,Q2/3 Float RBJ design and Float DFI signal arithmetic. Preserve established44.1/48/96k paths exactly, and all Color, gain, limiter, dynamics and calibration paths. No fit or coefficient table.', 'motivation':'Established measured anchors support approximately20/30Hz,Q~2/3 and Float HP realization. Candidate asks whether that general law extrapolates better than physical anchor interpolation at88.2/192k. It changes HP design and precision jointly, so cannot isolate either cause.','prior_review':'Existing48/96 exact kernel work and prior rate-dynamics study reviewed; no admitted88.2/192 reference capture found. New independent known-selection quiet multisine and signed-step probes, fixed before reference, not reserved/offgrid heldout inputs.', 'rates':[48000,88200,96000,192000], 'settings':'F0/F50,C0,G0dB,Output0dB,B128;2sec stereo each;new reference blackbox.', 'primary':'Full raw stereo with prefixes/tails; no trim, alignment, gain fitting or normalization.','gate':'All finite. Established48/96k candidate and baseline words identical. Every off-anchor full RMS/peak must not regress and each off-anchor mean RMS must improve>=1%. Any failure rejects candidate; no variants or fitted retune.','limitation':'Native owned-DSP predictions versus fresh blackbox reference. No fresh actual-H2VST build, blind listening or independent validation. New data are selection data.'})
 paths.append(O/'PROTOCOL.json')
 for label in ['H0','H1']:
  p=O/'build'/label;p.mkdir(parents=True)
  shutil.copyfile(O/(label+'.cpp'),p/'model.cpp');shutil.copyfile(BRIDGE,p/'bridge.cpp')
  for name in ['FastApproxMath.h','FloatGainMapping.h']:shutil.copyfile(R/'plugins/Fatstack/src'/name,p/name)
  paths.extend(f for f in p.iterdir() if f.is_file())
 dump(O/'FROZEN-BEFORE.json',{'before_any_build_native_or_reference_audio':True,'files':{str(p):sha(p) for p in paths},'reference_binary':{'path':str(PLUGIN),'executable_sha256':sha(PLUGIN/'Contents/MacOS/SausageFattener')},'python':sys.executable})
def check():
 for p,h in json.loads((O/'FROZEN-BEFORE.json').read_text())['files'].items():assert sha(p)==h,p
def build():
 check();builds=[]
 for label in ['H0','H1']:
  p=O/'build'/label;cmd=['/Library/Developer/CommandLineTools/usr/bin/clang++','-std=c++17','-O3','-fno-fast-math','-ffp-contract=off','-fno-associative-math','-dynamiclib','-nostdinc++','-isysroot','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-I',str(S),'-I',str(S/'framework'),str(p/'bridge.cpp'),'-o',str(p/'render.dylib')]
  run=subprocess.run(cmd,text=True,capture_output=True);(p/'compile.log').write_text(run.stdout+run.stderr);assert run.returncode==0,run.stderr;builds.append({'model':label,'command':cmd,'library_sha256':sha(p/'render.dylib')})
 dump(O/'BUILD.json',builds)
def reference():
 check();runs=[]
 for rate in [48000,88200,96000,192000]:
  cmd=[str(HOST),'--plugin',str(PLUGIN),'--input',str(O/f'input-{rate}'),'--output',str(O/f'reference-{rate}'),'--plan',str(O/f'plan-reference-{rate}.json'),'--sample-rate',str(rate),'--block-size','128']
  result=subprocess.run(cmd,text=True,capture_output=True);(O/f'reference-{rate}.log').write_text(result.stdout+result.stderr);assert result.returncode==0,result.stderr
  runs.append({'command':cmd,'returncode':result.returncode,'files':{str(p.relative_to(O)):sha(p) for p in (O/f'reference-{rate}').rglob('*') if p.is_file()}})
 dump(O/'REFERENCE-PROVENANCE.json',runs)
def metric(y,r):
 e=y.astype(np.float64)-r.astype(np.float64);peak=float(np.max(abs(e)));return {'peak_FS':peak,'rms_FS':float(np.sqrt(np.mean(e*e))),'pass_1e_6':peak<=1e-6}
def evaluate():
 check();libs={};arr=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');inte=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
 for label in ['H0','H1']:
  lib=ctypes.CDLL(str(O/'build'/label/'render.dylib'));lib.render_schedule.argtypes=[ctypes.c_int,arr,arr,arr,ctypes.c_int,inte,arr,ctypes.c_int,ctypes.c_double];lib.render_schedule.restype=ctypes.c_int;libs[label]=lib
 rows=[]
 for r in json.loads((O/'RECORDS.json').read_text()):
  rate,x=wavfile.read(r['input']);sr,ref=wavfile.read(r['reference']);assert rate==sr==r['rate']
  x=np.ascontiguousarray(x,np.float32);row={'record':r,'models':{}};outputs={}
  for label in ['H0','H1']:
   y=np.empty_like(x);assert libs[label].render_schedule(len(x),x,y,np.array(r['initial'],np.float32),0,np.empty(0,np.int32),np.empty(0,np.float32),r['block'],float(rate))==0
   assert np.isfinite(y).all();p=O/'audio'/label;p.mkdir(parents=True,exist_ok=True);wavfile.write(p/f'{r["index"]:02d}.wav',rate,y)
   row['models'][label]={'full':metric(y,ref),'sha256_raw':hashlib.sha256(y.tobytes()).hexdigest()};outputs[label]=y
  row['candidate_baseline_words_exact']=outputs['H0'].tobytes()==outputs['H1'].tobytes()
  if r['anchor_control']:assert row['candidate_baseline_words_exact']
  rows.append(row)
 off=[r for r in rows if not r['record']['anchor_control']];groups=[]
 for rate in [48000,88200,96000,192000]:
  rr=[r for r in rows if r['record']['rate']==rate]
  groups.append({'rate':rate,'recordings':len(rr),'models':{label:{'mean_rms_FS':float(np.mean([r['models'][label]['full']['rms_FS'] for r in rr])),'worst_peak_FS':max(r['models'][label]['full']['peak_FS'] for r in rr),'passes':sum(r['models'][label]['full']['pass_1e_6'] for r in rr)} for label in ['H0','H1']},'rms_regressions':sum(r['models']['H1']['full']['rms_FS']>r['models']['H0']['full']['rms_FS'] for r in rr),'peak_regressions':sum(r['models']['H1']['full']['peak_FS']>r['models']['H0']['full']['peak_FS'] for r in rr)})
 nonreg=all(r['models']['H1']['full'][k]<=r['models']['H0']['full'][k] for r in off for k in ['rms_FS','peak_FS'])
 improve=all(g['models']['H1']['mean_rms_FS']<=.99*g['models']['H0']['mean_rms_FS'] for g in groups if not anchors(g['rate']))
 check();dump(O/'RESULTS.json',{'decision':'PASS_SELECTION_REQUIRES_VALIDATION' if nonreg and improve else 'REJECT_NO_PROMOTION','all_outputs_finite':True,'all_anchor_H0_H1_words_exact':True,'groups':groups,'rows':rows});print(json.dumps(groups,indent=2))
if __name__=='__main__':{'prepare':prepare,'build':build,'reference':reference,'evaluate':evaluate}[sys.argv[1]]()
