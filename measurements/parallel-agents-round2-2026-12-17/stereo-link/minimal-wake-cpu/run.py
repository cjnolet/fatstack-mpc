from pathlib import Path
import hashlib,json,subprocess,shutil,sys,statistics
import numpy as np
O=Path(__file__).resolve().parent
M=O.parents[1]/'main-core/minimal-wake'
ROOT=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build')
SDK=ROOT/'mpc-plugin-builder-sdk/framework'
CANON=Path('/Users/cnolet/.codex/worktrees/fatstack-five-agent-research/fatstack-mpc')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
FLAGS=['/Library/Developer/CommandLineTools/usr/bin/clang++','-std=c++17','-O3','-fno-fast-math','-ffp-contract=off','-fno-associative-math','-nostdinc++','-isysroot','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-I'+str(SDK)]
def prepare():
 assert not (O/'FROZEN-BEFORE.json').exists()
 assert sha(M/'H0.cpp')=='9c72481e63c43d46464f505d1c66c8c77d53a969e8f23e757bda0c4c999a6812'
 assert sha(M/'H1.cpp')=='bebedec73e662b133d753cf9fd158788d7734a311f5c66e1614b392fe77102dd'
 for label in ['H0','H1']:
  p=O/label;p.mkdir(exist_ok=True);shutil.copyfile(M/(label+'.cpp'),p/'model.cpp');shutil.copyfile(CANON/'plugins/Fatstack/src/FastApproxMath.h',p/'FastApproxMath.h')
 protocol={'scope':'Native ARM Mac raw SDK VST2 ABI processReplacing benchmark, not helper, JUCE or MPC hardware timing. Fresh plugin instance per condition/repetition; standard host stub with realtime process level2, sample rate/block/time and callback counter.',
 'schedule':'5rates44100/48000/96000/192000/384000 × actualframes32/128 ×7paired repetitions. Pair orderH0,H1 at even repeats andH1,H0 at odd repeats.140modelruns. InitialOutput0dB,Gain0dB,Color0,Fatness0. Genuinepositivezero input for ceil(1.25*rate/block) completecallbacks; setFatness100; one more zero callback; then16timed hot callbacks (firstwake+15fixedactive), no reset between prefix and hot.',
 'timing':'Clock steady_clock immediately brackets actual effect->processReplacing, including SDK wrapper and real hoststub. Input preparation, output copying/finiteness/hash checks, prefix setup, allocation, plugin initialization and file IO untimed. Every timed duration retained, no outlier removal, no baseline subtraction or added delay allowance.',
 'gates':'All candidate timed callbacks must be <= actualframes/rate. Additionally per rate/block,phase maximum candidate cost must retain at least half baseline observed headroom: candidateMax <= D-.5*(D-baselineMax). Every baseline deadline failure retained. No source/graph adjustment after results. Finite outputs and sourcehashes mandatory.',
 'evidence':'Retain planar2channel Float32 output words for all2240timedcallbacks, run hashes and actual percallframecounts/hostcalls. Untimed prefix outputs scannedfinite and hashed, but not retained as PCM. Declaredlatency recorded; no signal transport compensation.',
 'limits':'Seven repetitions on nativeMac under current scheduling, no exhaustive deadlines, hardwareclaim or productpromotion. No reference audio or DSP fitting.'}
 dump(O/'PROTOCOL.json',protocol)
 paths=[O/'benchmark.cpp',O/'run.py',O/'PROTOCOL.json',M/'H0.cpp',M/'H1.cpp',M/'H1.patch']+list(SDK.rglob('*.h'))+list((O/'H0').glob('*'))+list((O/'H1').glob('*'))
 dump(O/'FROZEN-BEFORE.json',{'before_compilation_or_timing':True,'files':{str(p):sha(p) for p in paths},'compiler':subprocess.check_output([FLAGS[0],'--version'],text=True),'flags':FLAGS})
def check():
 for p,h in json.loads((O/'FROZEN-BEFORE.json').read_text())['files'].items():assert sha(p)==h,p
def build():
 check();records=[]
 for label in ['H0','H1']:
  p=O/label;cmd=FLAGS+['-fvisibility=hidden','-dynamiclib',str(p/'model.cpp'),'-o',str(p/'plugin.dylib')]
  r=subprocess.run(cmd,text=True,capture_output=True);(p/'compile.log').write_text(r.stdout+r.stderr);assert r.returncode==0,r.stderr;records.append({'label':label,'command':cmd,'library_sha256':sha(p/'plugin.dylib')})
 cmd=FLAGS+[str(O/'benchmark.cpp'),'-o',str(O/'benchmark')];r=subprocess.run(cmd,text=True,capture_output=True);(O/'harness-compile.log').write_text(r.stdout+r.stderr);assert r.returncode==0,r.stderr
 dump(O/'BUILD.json',{'models':records,'harness_command':cmd,'harness_sha256':sha(O/'benchmark')})
def run():
 check();assert not (O/'CAPTURES.json').exists()
 cmd=[str(O/'benchmark'),str(O/'H0/plugin.dylib'),str(O/'H1/plugin.dylib'),str(O/'timed-output.f32')]
 with (O/'CAPTURES.json').open('w') as f:
  r=subprocess.run(cmd,text=True,stdout=f,stderr=subprocess.PIPE);(O/'execution.log').write_text(r.stderr);assert r.returncode==0,r.stderr
 check();data=json.loads((O/'CAPTURES.json').read_text());assert len(data['calls'])==2240 and len(data['runs'])==140
 words=np.fromfile(O/'timed-output.f32',np.float32);assert np.isfinite(words).all() and len(words)==data['timed_output_words']
 for row in data['calls']:assert row['output_word_offset']+2*row['frames']<=len(words)
 summary=[]
 for rate in [44100,48000,96000,192000,384000]:
  for frames in [32,128]:
   for phase in ['first_wake','active']:
    rows=[r for r in data['calls'] if r['rate']==rate and r['frames']==frames and r['phase']==phase];D=frames/rate*1e9
    models={label:{'calls':sum(r['model']==label for r in rows),'max_ns':max(r['nanoseconds'] for r in rows if r['model']==label),'median_ns':statistics.median(r['nanoseconds'] for r in rows if r['model']==label),'deadline_failures':sum(r['nanoseconds']>D for r in rows if r['model']==label)} for label in ['H0','H1']}
    bound=D-.5*(D-models['H0']['max_ns']);summary.append({'rate':rate,'frames':frames,'phase':phase,'deadline_ns':D,'models':models,'candidate_deadline_pass':models['H1']['deadline_failures']==0,'candidate_half_baseline_headroom_pass':models['H1']['max_ns']<=bound,'half_headroom_max_cost_ns':bound})
 fail=[r for r in data['calls'] if r['nanoseconds']>r['frames']/r['rate']*1e9]
 passed=all(r['candidate_deadline_pass'] and r['candidate_half_baseline_headroom_pass'] for r in summary)
 dump(O/'RESULTS.json',{'decision':'PASS_BOUNDED_NATIVE_RAW_CPU_SCREEN' if passed else 'FAIL_CPU_SCREEN_NO_PROMOTION','all_candidate_deadlines_pass':all(r['candidate_deadline_pass'] for r in summary),'all_half_headroom_conditions_pass':all(r['candidate_half_baseline_headroom_pass'] for r in summary),'all_outputs_finite':True,'all_sources_unchanged':True,'actual_sdk_vst_abi':True,'callback_observations':2240,'candidate_callbacks':1120,'model_runs':140,'timed_output_sha256':sha(O/'timed-output.f32'),'summary':summary,'all_deadline_failures':fail,'all_declared_raw_latency_zero':all(r['declared_latency']==0 for r in data['runs'])})
 print(json.dumps({k:v for k,v in json.loads((O/'RESULTS.json').read_text()).items() if k not in ['summary','all_deadline_failures']},indent=2))
if __name__=='__main__':{'prepare':prepare,'build':build,'run':run}[sys.argv[1]]()
