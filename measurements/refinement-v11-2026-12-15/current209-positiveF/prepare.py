#!/usr/bin/env python3
"""Freeze owned per-frame visibility replay; never loads a DSP library."""
import argparse,hashlib,json,re,shutil,subprocess,sys
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
ACTIVE=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
V8=ROOT/'measurements/refinement-v8-2026-12-15/precision-witness'
BASE=ROOT/'measurements/refinement-v9-2026-12-15/gain-parameter-candidate/native209-build'
CANONICAL='094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b'
FIELDS={'envelope':'double','level':'double','threshold':'float','reduction':'float','makeup':'float',
 'input_gain':'double','output_gain':'double','branch':'int','awake':'int','activated':'int'}
SIGNATURE='''int block, double rate,
    int traceCapacity, int* traceCount,
    double* envelope, double* level, float* threshold, float* reduction,
    float* makeup, double* inputGain, double* outputGain,
    int* branch, int* awake, int* activated) {'''
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def dump(p,x):
 with Path(p).open('x') as f:f.write(json.dumps(x,indent=2,allow_nan=False)+'\n')
def inventory(p):return {str(q):sha(q) for q in sorted(Path(p).rglob('*')) if q.is_file()}
def strip(text):return re.sub(r'^[ \t]*// TRACE_[A-Z_]+_BEGIN\n.*?^[ \t]*// TRACE_[A-Z_]+_END\n','',text,flags=re.M|re.S)
def strip_bridge(text):return strip(text).replace(SIGNATURE,'int block, double rate) {',1).replace('render_schedule_trace(','render_schedule(',1)
def command():
 sdk=Path('/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk')
 return ['/usr/bin/clang++','-std=c++17','-O3','-fno-fast-math','-ffp-contract=off','-dynamiclib',
  '-isysroot',str(sdk),'-isystem',str(sdk/'usr/include/c++/v1'),'-I',str(OUT/'instrument/framework'),
  str(OUT/'instrument/bridge.cpp'),'-o',str(OUT/'trace.dylib')]

def prepare():
 assert not (OUT/'SOURCE-FROZEN-BEFORE-BUILD.json').exists() and not (OUT/'ROOT-GO.json').exists()
 assert sha(ACTIVE/'plugins/Fatstack/src/Fatstack.cpp')==sha(BASE/'model.cpp')==CANONICAL
 assert sha(BASE/'render.dylib')=='4af1d673e8f003e7adc243eaef0119b3a8123c9a8f79d1cddf5a3a109bab02fc'
 assert sha(BASE/'bridge.cpp')=='cb6e63770045f65b4cbe4b551c151840b9006af7799c85cfddd9302585e734f9'
 assert sha(BASE/'FloatGainMapping.h')=='04ab6e7f012c8677919fbc17dac1b23def030954ed98313dda9c5cd18d37a54c'
 target=OUT/'instrument';shutil.copytree(BASE,target,ignore=shutil.ignore_patterns('*.dylib'))
 model=(target/'model.cpp').read_text()
 needle='''                    ?fatstackMath::pow(static_cast<float>(std::min(ratio,double(std::numeric_limits<float>::max()))),-.9f):1;
'''
 assert model.count(needle)==1
 trace='''                // TRACE_SAMPLE_BEGIN
                if(fsTraceEnvelope && fsTraceIndex<fsTraceCapacity) {
                    const int i=fsTraceIndex++;
                    fsTraceEnvelope[i]=envelope;
                    fsTraceLevel[i]=level;
                    fsTraceThreshold[i]=p[n].threshold;
                    fsTraceReduction[i]=static_cast<float>(reduction);
                    fsTraceMakeup[i]=static_cast<float>(p[n].rawMakeup);
                    fsTraceInputGain[i]=p[n].inGain;
                    fsTraceOutputGain[i]=p[n].outGain;
                    fsTraceBranch[i]=activated && ratio>1 ? 1 : 0;
                    fsTraceAwake[i]=compAwake ? 1 : 0;
                    fsTraceActivated[i]=activated ? 1 : 0;
                }
                // TRACE_SAMPLE_END
'''
 changed=model.replace(needle,needle+trace);assert strip(changed)==model
 (target/'model.cpp').write_text(changed)
 original=(target/'bridge.cpp').read_text()
 globals_='''// TRACE_GLOBALS_BEGIN
static int fsTraceIndex=0,fsTraceCapacity=0;
static double *fsTraceEnvelope=nullptr,*fsTraceLevel=nullptr,*fsTraceInputGain=nullptr,*fsTraceOutputGain=nullptr;
static float *fsTraceThreshold=nullptr,*fsTraceReduction=nullptr,*fsTraceMakeup=nullptr;
static int *fsTraceBranch=nullptr,*fsTraceAwake=nullptr,*fsTraceActivated=nullptr;
// TRACE_GLOBALS_END
'''
 bridge=original.replace('#include "model.cpp"\n',globals_+'#include "model.cpp"\n',1)
 bridge=bridge.replace('render_schedule(','render_schedule_trace(',1).replace('int block, double rate) {',SIGNATURE,1)
 init='''    // TRACE_INIT_BEGIN
    if(traceCapacity<count || !traceCount || !envelope || !level || !threshold || !reduction
        || !makeup || !inputGain || !outputGain || !branch || !awake || !activated) return 4;
    fsTraceIndex=0;fsTraceCapacity=traceCapacity;
    fsTraceEnvelope=envelope;fsTraceLevel=level;fsTraceThreshold=threshold;fsTraceReduction=reduction;
    fsTraceMakeup=makeup;fsTraceInputGain=inputGain;fsTraceOutputGain=outputGain;
    fsTraceBranch=branch;fsTraceAwake=awake;fsTraceActivated=activated;
    // TRACE_INIT_END
'''
 bridge=bridge.replace('    mpc::ScopedDenormalsOff denormals;',init+'    mpc::ScopedDenormalsOff denormals;',1)
 done='''    // TRACE_DONE_BEGIN
    *traceCount=fsTraceIndex;
    fsTraceEnvelope=fsTraceLevel=fsTraceInputGain=fsTraceOutputGain=nullptr;
    fsTraceThreshold=fsTraceReduction=fsTraceMakeup=nullptr;
    fsTraceBranch=fsTraceAwake=fsTraceActivated=nullptr;
    // TRACE_DONE_END
'''
 bridge=bridge.replace('    return 0;\n',done+'    return 0;\n',1)
 assert strip_bridge(bridge)==original
 (target/'bridge.cpp').write_text(bridge)
 dump(OUT/'STRIP-AUDIT.json',{'canonical_source_sha256':CANONICAL,'instrument_source_sha256':sha(target/'model.cpp'),
  'source_strips_byte_exact_to_canonical':True,'baseline_bridge_sha256':sha(BASE/'bridge.cpp'),
  'instrument_bridge_sha256':sha(target/'bridge.cpp'),'bridge_strips_byte_exact_to_H2_baseline':True,
  'same_process_calls_lifecycle_sync_and_audio_arithmetic':True})
 oldref=read(V8/'plan-reference.json')['cases'];oldown=read(V8/'plan-fatstack.json')['cases'];jobs=[]
 for case in ['F0','F100','F0_to100']:
  ref=next(c for c in oldref if c['name']==case);own=next(c for c in oldown if c['name']==case)
  assert ref['parameters']=={'0':1. if case=='F100' else 0.,'1':0.,'2':.5}
  initial=[.8,ref['parameters']['0'],0.,.5]
  assert own['parameters']==dict(zip(['Output','Fatness','Color','Gain'],initial))
  events=[] if case!='F0_to100' else [{'frame':24000,'normalized':[.8,1.,0.,.5]}]
  manifest=read(V8/'renders/reference'/case/'manifest.json')
  assert manifest['normalized_parameters']==ref['parameters']
  assert manifest['buffer_size']==64 and manifest['sample_rate']==96000 and manifest['warmup_cycles']==0
  assert manifest['plugin_version']=='1.4.1.0' and not manifest['latency_compensation']
  requested=ref.get('events',[])
  assert manifest['automation_events']==requested
  for probe in ['w9','w11','w13']:
   assert next(f for f in manifest['files'] if f['file']==probe+'.wav')['frames']==96017
   jobs.append({'key':case+'/'+probe,'case':case,'probe':probe,'rate':96000,'frames':96017,'block':64,
    'initial_normalized_Output_Fatness_Color_Gain':initial,'events':events,
    'input':str(V8/'input-96000'/(probe+'.wav')),
    'reference':str(V8/'renders/reference'/case/(probe+'.wav')),
    'reference_manifest':str(V8/'renders/reference'/case/'manifest.json')})
 dump(OUT/'JOBS.json',{'jobs':jobs,'same_plain_reference_controls':True,'no_Gain_or_Output_events':True})
 points=read(V8/'CONSTRAINT-POINTS.json')['points'];assert len(points)==888 and 24011 in points and 24027 in points
 dump(OUT/'PROTOCOL.json',{'rate':96000,'frames':96017,'block':64,'jobs':9,'reference_rerender':False,
  'mapping':{'reference_order':'Fatness,Color,Gain','own_order':'Output,Fatness,Color,Gain',
   'own_Output_normalized':.8,'own_Output_plain':'exact0dBanchor','reference_Gain_normalized':.5,
   'reference_Gain_plain_dB':0,'own_Gain_normalized':.5,'own_Gain_plain_dB':0,
   'Gain_adapter':'Unchanged current209 H2 fma plain decode then gainNormalised exact-preimage helper, not old SDK inverse.',
   'Fatness_cases':'F0,F100,F0→100at24000; exactsame public normalized Fatness/Color/Gain timeline'},
  'trace_fields':FIELDS,'trace_clock':'Every original compressor-loop sample, after reduction; unchanged64frame calls/eventsplit.',
  'queries':points,'query_count_per_case':len(points),'historical_conflict_frames':[24011,24027],
  'baseline_guard':'All9 complete instrumented arrays must match freshly locked uninstrumented current209 H2 outputs byte-for-byte; no state interpretation or inverse until all pass.',
  'later_guards':['all9tracesfinite/count96017','sourceInputGain/OutputGainexact1','activation/compawake at query points',
    'all3witnessE/T/R/makeupidentical percase/query','rawMakeupmatches pinned888pointpublicpredictions',
    'current/reference F0left nonzero and linear/headroom/sign checks','every own tracedR survives exact allfloat inverse before reference inference'],
  'later_inverse':{'Q':'binary32 round-to-nearest ties-to-even','B':1.1219635009765625,'L':1.011566162109375,'C':.9885520935058594,
   'base':'Q(Q(Q(X*B)*L)*C)','processed':'Q(Q(Q(Q(X*R)*D)*L)*C)',
   'X':'Every positivefloat X baselinepreimage, no fittedlatentword; commonpath conditional.',
   'D':'Actual unchanged-source rawMakeup trace checked against pinned public trajectory; not a fitted makeup value.',
   'R_domain':'Allnonnegativebinary32words<=real1.0001; retain exactunity and possiblepublicovershoot. This separate screen does not rewrite old[0,1] H4 results.',
   'algorithm':'Complete monotone float stage preimages; enumerate everyX, invert everyR interval, mergeonlyadjacent/overlap; intersect all3 witness unions. No publiclatticefilter or hull widening.',
   'executor_status':'Not prepared/executed in capture freeze; any later executor must be separately frozen and root authorized.'},
  'stages':['sourcefreeze','compileonly','rootreviews mapping and exactfreeze/artifact lock','rootGO baseline','lockall9baseline','rootGO trace','all9audio parity','separatelyfrozen inverse/analysis'],
  'no_candidate_retune_fit_or_product_Git_UI_device_action':True})
 metadata={'compiler':subprocess.check_output(['/usr/bin/clang++','--version'],text=True),
  'baseline_exports':subprocess.check_output(['/usr/bin/nm','-gU',str(BASE/'render.dylib')],text=True),
  'baseline_API':'render_schedule(int,constfloat*,float*,constfloat*,int,constint*,constfloat*,int,double)',
  'trace_API':SIGNATURE,'baseline_library':str(BASE/'render.dylib'),'baseline_library_sha256':sha(BASE/'render.dylib')}
 assert '_render_schedule' in metadata['baseline_exports']
 dump(OUT/'TOOLCHAIN-AND-ABI.json',metadata)
 paths=[Path(__file__),OUT/'runner.py',OUT/'README.md',ACTIVE/'plugins/Fatstack/src/Fatstack.cpp',
  V8/'CONSTRAINT-POINTS.json',V8/'PUBLIC-MAKEUP-PREDICTIONS.json',V8/'FROZEN-BEFORE.json',V8/'FINAL-AUDIT.json',
  V8/'plan-reference.json',V8/'plan-fatstack.json',V8/'post-primary/reduction-first/CONSTRAINTS.json',
  V8/'post-primary/reduction-first/HYPOTHESIS-BEFORE.json',
  ROOT/'measurements/refinement-v10-2026-12-15/f0-key-float-inverse/inverse_float.py',
  OUT.parent/'compressor-law-feasibility/RESULTS.json',OUT.parent/'compressor-law-feasibility/INDEPENDENT-AUDIT.json',
  Path('/usr/bin/clang++')]
 files=inventory(OUT)|inventory(BASE)
 for p in paths:files[str(p)]=sha(p)
 for job in jobs:
  for field in ['input','reference','reference_manifest']:files[job[field]]=sha(job[field])
 dump(OUT/'SOURCE-FROZEN-BEFORE-BUILD.json',{'status':'PREPARED_NO_LIBRARY_LOAD_OR_NEW_AUDIO',
  'canonical_source_sha256':CANONICAL,'root_authorized_compile_only_after_this_source_freeze':True,
  'root_GO_required_before_baseline_or_trace_audio':True,'build_command':command(),'files':files,
  'mapping_review':str(OUT/'README.md'),'protocol':str(OUT/'PROTOCOL.json')})
 print('SOURCE_FROZEN',sha(OUT/'SOURCE-FROZEN-BEFORE-BUILD.json'),'no newaudio/trace',flush=True)

def compile_():
 lock=read(OUT/'SOURCE-FROZEN-BEFORE-BUILD.json')
 for p,h in lock['files'].items():assert sha(p)==h,p
 assert not (OUT/'trace.dylib').exists() and not (OUT/'COMPILED-BEFORE-OUTPUT.json').exists()
 r=subprocess.run(command(),text=True,capture_output=True);(OUT/'compile.log').write_text(r.stdout+r.stderr)
 dump(OUT/'BUILD.json',{'command':command(),'returncode':r.returncode,'log_sha256':sha(OUT/'compile.log')})
 r.check_returncode()
 for p,h in lock['files'].items():assert sha(p)==h,p
 dump(OUT/'COMPILED-BEFORE-OUTPUT.json',{'source_freeze_sha256':sha(OUT/'SOURCE-FROZEN-BEFORE-BUILD.json'),
  'files':{str(OUT/n):sha(OUT/n) for n in ['trace.dylib','compile.log','BUILD.json']},
  'no_library_load_or_new_audio_yet':True,'root_GO_required_before_output':True})
 print('COMPILED',sha(OUT/'COMPILED-BEFORE-OUTPUT.json'),'awaitrootGO',flush=True)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('stage',choices=['prepare','compile']);a=p.parse_args()
 {'prepare':prepare,'compile':compile_}[a.stage]()
