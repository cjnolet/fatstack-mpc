from pathlib import Path
import hashlib,json,subprocess,sys
import numpy as np
O=Path(__file__).resolve().parent;R=O.parents[1];SDK=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk/framework')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,d):p.write_text(json.dumps(d,indent=2,allow_nan=False)+'\n')
FLAGS=['/Library/Developer/CommandLineTools/usr/bin/clang++','-std=c++17','-O3','-fno-fast-math','-ffp-contract=off','-fno-associative-math','-nostdinc++','-isysroot','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-I'+str(SDK)]
assert sha(O/'H0/model.cpp')=='bebedec73e662b133d753cf9fd158788d7734a311f5c66e1614b392fe77102dd'
assert sha(O/'H1/model.cpp')=='c655edd3a7a0c4687ef8408e7b8e6c51e4543b8b76605ec5af94f9e021452be6'
assert not (O/'FROZEN-BEFORE.json').exists()
dump(O/'PROTOCOL.json',{'source_fixed':'Main H0bebede + final H1c655; no fourth graph, no compiler/instruction retuning. Existing actual-SDK ABI harness pattern adapted to exactly earlier scalar schedule.','scope':'Native actual SDK VST2 ABI processReplacing, real hoststub processlevel2. Includes SDK wrapper/internalProcess but not JUCE, oversampling or MPC hardware.','schedule':'25conditions rates44100/48000/96000/192000/384000 x prefixes.005/.02/.08/.25/.75s floored to32frames, block32;7pairedreps, alternating H0/H1 order; freshplugin each observation. InitialOutput0dB/F0/C0/G0, positive-zero quiet prefix, F100/G+12 immediately before firsthot constantL.137/R-.193. No additional posttargetquietcallback.','gate_before_metrics':'All350 retained full timed stereo32frame arrays must equal corresponding scalarcpu/audio.npy words. Exact readbacks, allfinite, actualABI,zero declaredlatency required. If containment fails, reportBLOCKED and no deadline metrics.','timing_gate':'After exact containment only: all7maxima per25candidate conditions <=32/rate nominaldeadline. No half-headroom gate declared. Every rawobservation/output retained, no pruning or retries.','limits':'One frozen run only. Finite sampled native ABI performance screen, no scheduling robustness, exhaustive realtime, JUCE/wrapper-oversampling/MPC safety or product promotion.'})
files=[p for p in O.rglob('*') if p.is_file()]+list(SDK.rglob('*.h'))+[R/'cpu/audio.npy',R/'cpu/RESULTS.json']
dump(O/'FROZEN-BEFORE.json',{'before_compilation_or_execution':True,'files':{str(p):sha(p) for p in files},'flags':FLAGS})
build=[]
for label in ['H0','H1']:
 cmd=FLAGS+['-fvisibility=hidden','-dynamiclib',str(O/label/'model.cpp'),'-o',str(O/label/'plugin.dylib')];q=subprocess.run(cmd,text=True,capture_output=True);(O/label/'compile.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr;build.append({'label':label,'command':cmd,'sha256':sha(O/label/'plugin.dylib')})
cmd=FLAGS+[str(O/'benchmark.cpp'),'-o',str(O/'benchmark')];q=subprocess.run(cmd,text=True,capture_output=True);(O/'harness-compile.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr;dump(O/'BUILD.json',{'models':build,'harness_command':cmd,'harness_sha256':sha(O/'benchmark')})
cmd=[str(O/'benchmark'),str(O/'H0/plugin.dylib'),str(O/'H1/plugin.dylib'),str(O/'timed-output.f32')]
with (O/'CAPTURES.json').open('w') as f:q=subprocess.run(cmd,text=True,stdout=f,stderr=subprocess.PIPE)
(O/'execution.log').write_text(q.stderr);assert q.returncode==0,q.stderr
for p,h in json.loads((O/'FROZEN-BEFORE.json').read_text())['files'].items():assert sha(p)==h,p
capture=json.loads((O/'CAPTURES.json').read_text());calls=capture['calls'];assert len(calls)==350 and len(capture['runs'])==350
raw=np.fromfile(O/'timed-output.f32',np.float32);assert len(raw)==capture['timed_output_words'] and np.isfinite(raw).all()
scalar=np.load(R/'cpu/audio.npy');scalarrows=json.loads((R/'cpu/RESULTS.json').read_text())['runs'];lookup={(r['rate'],r['prefix'],r['repeat'],r['label']):r['index'] for r in scalarrows}
parity=[];audio=[]
for r in calls:
 y=raw[r['output_word_offset']:r['output_word_offset']+64].reshape(2,32).T.copy();index=lookup[(r['rate'],r['prefix'],r['repeat'],r['model'])];eq=y.tobytes()==scalar[index].tobytes();audio.append(y);parity.append({'rate':r['rate'],'prefix':r['prefix'],'repeat':r['repeat'],'model':r['model'],'scalar_index':index,'word_exact':eq,'max_difference_FS':float(np.max(abs(y.astype(float)-scalar[index].astype(float))))})
np.save(O/'audio.npy',np.stack(audio));exact=all(r['word_exact'] for r in parity);zero=all(r['declared_latency']==0 for r in capture['runs']);dump(O/'PARITY-BEFORE-METRICS.json',{'all350exact':exact,'zero_declared_latency':zero,'actual_sdk_vst_abi':capture['actual_sdk_vst_abi'],'rows':parity})
if not exact or not zero:
 dump(O/'RESULTS.json',{'decision':'BLOCKED_ABI_SCALAR_CONTAINMENT_NO_TIMING_INTERPRETATION','failed_word_arrays':sum(not r['word_exact'] for r in parity),'zero_declared_latency':zero,'all_observations_retained':True});print((O/'RESULTS.json').read_text());sys.exit(0)
summary=[]
for rate in [44100,48000,96000,192000,384000]:
 for seconds in [.005,.02,.08,.25,.75]:
  prefix=32*int(rate*seconds/32);rows=[r for r in calls if r['rate']==rate and r['prefix']==prefix];deadline=32/rate*1e9;maxima={label:max(r['nanoseconds'] for r in rows if r['model']==label) for label in ['H0','H1']};summary.append({'rate':rate,'prefix':prefix,'deadline_ns':deadline,'maximum_ns':maxima,'candidate_deadline_pass':maxima['H1']<=deadline})
fail=[r for r in calls if r['nanoseconds']>32/r['rate']*1e9];result={'decision':'PASS_BOUNDED_NATIVE_ACTUAL_SDK_ABI' if all(r['candidate_deadline_pass'] for r in summary) else 'FAIL_BOUNDED_NATIVE_ACTUAL_SDK_ABI','all350arrays_wordexact_to_scalar':True,'all_outputs_finite':True,'observations':350,'conditions':25,'candidate_conditions_pass':sum(r['candidate_deadline_pass'] for r in summary),'no_retries_or_pruning':True,'hardware_claim':False,'summary':summary,'all_deadline_failures':fail};dump(O/'RESULTS.json',result);print(json.dumps(result))
