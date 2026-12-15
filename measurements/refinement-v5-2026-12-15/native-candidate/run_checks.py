#!/usr/bin/env python3
"""Isolated actual-source sanitizer checks of the frozen private v0.2.5 candidate."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[2]
CANDIDATE = PROJECT/'measurements/refinement-v5-2026-12-15/idle/candidate/Fatstack-v025.cpp'
HEADER = PROJECT/'plugins/Fatstack/src/FastApproxMath.h'
BASE_HARNESS = PROJECT/'tools/test_model_v2.py'
EXPECTED_SOURCE = '6fd286c1f4768fdfc87805a5164559564360b8c59b7d6a594540f39715e1b1ee'
EXPECTED_HEADER = '045045860b5fbb610c57577b8781e4450ddf5c80eace18657dce2f45b2df6ed4'

EDGE_CPP = r'''
  // Keep the complete established table, 3.7M-sample stress, alias, rate,
  // nonfinite and negative-gain-settling checks above unchanged.
  // This extension targets the candidate's fixed 64-frame stack buffers.
  size_t edgeFrames=0,edgeCalls=0,edgeSamples=0,edgeGuardChecks=0;
  size_t zeroFrameCalls=0,monoToStereoChecks=0,edgeRateCases=0;
  double edgeAliasError=0;
  const int edgeSequence[]={0,1,31,63,64,65,3,5,17,33,67,127,129,157,511,513,1025};
  const double edgeRates[]={8000.,44100.,48000.,96000.,192000.,384000.,0.,-1.,
      std::numeric_limits<double>::quiet_NaN(),std::numeric_limits<double>::infinity(),
      -std::numeric_limits<double>::infinity()};
  constexpr int guard=8;
  constexpr float canary=12345.625f;
  std::mt19937 edgeRandom(202612151923u);
  std::normal_distribution<float> edgeInput(0,.3f);
  auto guardCheck=[&](const std::vector<float>& buffer,int block) {
    for(int n=0;n<guard;++n) {
      require(buffer[n]==canary && buffer[guard+block+n]==canary,
              "Buffer guard overwritten by edge processing");
      edgeGuardChecks+=2;
    }
  };
  for(double rate:edgeRates) for(int numInputs:{1,2}) for(int numOutputs:{1,2}) {
    ++edgeRateCases;
    Fatstack separate,shared;
    separate.prepare(rate,1);shared.prepare(rate,1);
    auto blockCheck=[&](int block,int phase,int pass) {
      const size_t size=static_cast<size_t>(block+2*guard);
      std::vector<float> left(size,canary),right(size,canary),outLeft(size,canary),outRight(size,canary),
          aliasLeft(size,canary),aliasRight(size,canary);
      for(int n=0;n<block;++n) {
        float a=0,b=0;
        if(phase==0) {
          if(pass%7==0) {a=std::ldexp(1.f,-20);b=-a;}
          else if(pass%7==1) {a=static_cast<float>(IdleGate::threshold);b=-a;}
          else if(pass%7==2) {a=std::nextafter(static_cast<float>(IdleGate::threshold),1.f);b=-a;}
          else if(pass%7==3) {a=edgeInput(edgeRandom);b=edgeInput(edgeRandom);}
          else if(pass%7==4 && n==block/2) {a=.75f;b=-.5f;}
          else if(pass%7==5) {a=1e-20f;b=-2e-20f;}
        } else if(phase==2 && n==0) {a=.5f;b=-.25f;}
        left[guard+n]=aliasLeft[guard+n]=a;
        right[guard+n]=aliasRight[guard+n]=b;
      }
      const auto inputLeft=left,inputRight=right;
      const float* in[]={left.data()+guard,right.data()+guard};
      float* out[]={outLeft.data()+guard,outRight.data()+guard};
      const float* aliasIn[]={aliasLeft.data()+guard,aliasRight.data()+guard};
      float* aliasOut[]={aliasLeft.data()+guard,aliasRight.data()+guard};
      mpc::ProcessContext a;a.inputs=in;a.outputs=out;a.numInputs=numInputs;a.numOutputs=numOutputs;
      a.numFrames=block;a.sampleRate=rate;
      mpc::ProcessContext b=a;b.inputs=aliasIn;b.outputs=aliasOut;
      // A zero-frame call must neither dereference buffers nor advance state.
      // Only the separate processor gets the null-pointer call; exact comparison
      // on every later nonzero block tests that it is a state no-op as well.
      if(block==0) {
        a.inputs=nullptr;a.outputs=nullptr;separate.process(a);
        ++zeroFrameCalls; ++edgeCalls;
      } else {
        separate.process(a);shared.process(b);edgeCalls+=2;
      }
      require(left==inputLeft && right==inputRight,"Out-of-place edge processing mutated input");
      for(int n=0;n<block;++n) {
        for(int ch=0;ch<numOutputs;++ch) {
          const float expected=out[ch][n],actual=aliasOut[ch][n];
          require(std::isfinite(expected)&&std::isfinite(actual),"Nonfinite edge output");
          require(std::abs(expected)<=2.f,"Edge output exceeds limiter plus 6dB");
          edgeAliasError=std::max(edgeAliasError,std::abs(double(expected)-actual));
          require(expected==actual,"Edge in-place processing differs at a sample");
          ++edgeSamples;
        }
        if(numInputs==1 && numOutputs==2) {
          require(out[0][n]==out[1][n],"Mono input produced asymmetric stereo output");
          ++monoToStereoChecks;
        }
        if(numOutputs==1) {
          require(outRight[guard+n]==canary,"Mono output wrote inactive output channel");
          require(aliasRight[guard+n]==inputRight[guard+n],"Mono alias output wrote inactive channel");
        }
      }
      for(const auto* buffer:{&left,&right,&outLeft,&outRight,&aliasLeft,&aliasRight})
        guardCheck(*buffer,block);
      edgeFrames+=static_cast<size_t>(block);
    };
    // Exercise zero and partial final chunks while controls move and state resets.
    for(int pass=0;pass<170;++pass) {
      if(pass%11==0) {
        const float presets[][4]={{0,0,0,0},{6,100,100,24},{-24,0,0,-24},{-1,75,40,3}};
        const auto& settings=presets[(pass/11)%4];
        for(int i=0;i<4;++i) {separate.set(i,settings[i]);shared.set(i,settings[i]);}
      }
      if(pass%37==0) {separate.reset();shared.reset();}
      blockCheck(edgeSequence[pass%17],0,pass);
    }
    // Independently enter, exhaust and wake the one-second idle timers while
    // preserving identical state across separate and in-place buffer layouts.
    for(int parameter=0;parameter<4;++parameter) {separate.set(parameter,0);shared.set(parameter,0);}
    blockCheck(65,2,0);
    const double effectiveRate=std::isfinite(rate)?std::clamp(rate,8000.,384000.):44100.;
    int quietRemaining=static_cast<int>(effectiveRate)+129;
    int pass=0;
    while(quietRemaining>0) {
      const int wanted=edgeSequence[1+pass%16];
      const int block=std::min(wanted,quietRemaining);
      blockCheck(block,1,pass++);quietRemaining-=block;
    }
    for(int pass=0;pass<17;++pass)blockCheck(edgeSequence[pass],2,pass);
  }
  require(edgeAliasError==0,"Edge alias comparisons were not bitwise exact");
  std::cerr<<std::setprecision(16)<<"EDGE_JSON {\"edge_frames\":"<<edgeFrames
      <<",\"edge_process_calls\":"<<edgeCalls<<",\"edge_sample_comparisons\":"<<edgeSamples
      <<",\"edge_guard_checks\":"<<edgeGuardChecks<<",\"zero_frame_null_buffer_calls\":"<<zeroFrameCalls
      <<",\"mono_to_stereo_sample_checks\":"<<monoToStereoChecks<<",\"rate_io_cases\":"<<edgeRateCases
      <<",\"edge_inplace_maximum_absolute_error\":"<<edgeAliasError<<",\"status\":\"PASS\"}\n";
'''


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path,value):
    Path(path).write_text(json.dumps(value,indent=2,allow_nan=False)+'\n')


def main():
    assert sha(CANDIDATE)==EXPECTED_SOURCE
    assert sha(HEADER)==EXPECTED_HEADER
    destination=ROOT/'results'
    destination.mkdir(exist_ok=False)
    snapshot=destination/'Fatstack.cpp'
    snapshot.write_bytes(CANDIDATE.read_bytes())
    (destination/'FastApproxMath.h').write_bytes(HEADER.read_bytes())
    harness_copy=destination/'test_model_v2.py'
    harness_copy.write_bytes(BASE_HARNESS.read_bytes())
    spec=importlib.util.spec_from_file_location('frozen_native_harness',harness_copy)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    replacement='  std::cout<<std::setprecision(16)<<'
    assert module.CPP.count(replacement)==1
    extended=module.CPP.replace(replacement,EDGE_CPP+'\n'+replacement)
    sdk=PROJECT.parent/'mpc-plugin-builder-sdk'
    common=['clang++','-std=c++17','-g','-fno-omit-frame-pointer',
            '-fsanitize=address,undefined','-fno-sanitize-recover=all',
            '-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1',
            '-I',str(sdk.resolve()/'framework')]
    declaration={
        'candidate':str(CANDIDATE),'candidate_sha256':sha(CANDIDATE),
        'unchanged_header':str(HEADER),'header_sha256':sha(HEADER),
        'established_harness':str(BASE_HARNESS),'established_harness_sha256':sha(BASE_HARNESS),
        'baseline':{'cpp_unchanged':True,'optimization':'O1','full_existing_coverage_retained':True},
        'edge':{'full_existing_cpp_retained':True,'optimization':'O3',
                'frames':[0,1,31,63,64,65,3,5,17,33,67,127,129,157,511,513,1025],
                'rates':[8000,44100,48000,96000,192000,384000,0,-1,'NaN','+Inf','-Inf'],
                'input_output_counts':[[1,1],[1,2],[2,1],[2,2]],
                'checks':['separate/inplace exactness','buffer canaries','null buffers with zero frames',
                          'zero-frame state no-op','mono to stereo symmetry','inactive output preservation',
                          'one-second idle timer exhaust and reentry','moving controls and resets']},
        'compile_common':common,
        'scope':'Actual frozen candidate snapshot plus unchanged header only; no candidate, product, Git, or device writes.'}
    dump(destination/'DECLARATION.json',declaration)
    environment=os.environ.copy()
    # macOS ASan rejects detect_leaks=1 before main; memory bounds and undefined
    # behavior remain enabled. Preserve that initial launcher failure separately.
    environment['ASAN_OPTIONS']='detect_leaks=0:halt_on_error=1:abort_on_error=1'
    environment['UBSAN_OPTIONS']='halt_on_error=1:print_stacktrace=1'
    reports={}
    for label,body,opt in [('baseline',module.CPP,'-O1'),('edge',extended,'-O3')]:
        cpp=destination/f'{label}-check.cpp';exe=destination/f'{label}-check'
        cpp.write_text(body.replace('FATSTACK_SOURCE_PATH',str(snapshot)))
        command=[*common,opt,str(cpp),'-o',str(exe)]
        compile_result=subprocess.run(command,text=True,capture_output=True)
        (destination/f'{label}-compile.stdout.log').write_text(compile_result.stdout)
        (destination/f'{label}-compile.stderr.log').write_text(compile_result.stderr)
        dump(destination/f'{label}-compile.json',{'command':command,'returncode':compile_result.returncode})
        compile_result.check_returncode()
        result=subprocess.run([str(exe)],text=True,capture_output=True,env=environment)
        (destination/f'{label}.stdout.log').write_text(result.stdout)
        (destination/f'{label}.stderr.log').write_text(result.stderr)
        dump(destination/f'{label}-run.json',{'returncode':result.returncode,'environment':{
            'ASAN_OPTIONS':environment['ASAN_OPTIONS'],'UBSAN_OPTIONS':environment['UBSAN_OPTIONS']}})
        result.check_returncode()
        report=json.loads(result.stdout)
        report.update(source_sha256=sha(snapshot),header_sha256={'FastApproxMath.h':sha(destination/'FastApproxMath.h')},
                      harness_cpp_sha256=sha(cpp),binary_sha256=sha(exe),optimization=opt,
                      fastapprox_float_golden_checks=7,color_limiter_cases=100005,
                      negative_gain_zero_settle_rates=3,tiny_negative_db_endpoint_checks=6,
                      nonfinite_parameter_reset_regression=True,nonfinite_sample_rate_regression=True)
        if label=='edge':
            lines=[line.removeprefix('EDGE_JSON ') for line in result.stderr.splitlines() if line.startswith('EDGE_JSON ')]
            assert len(lines)==1
            report['edge_checks']=json.loads(lines[0])
            assert not any(line and not line.startswith('EDGE_JSON ') for line in result.stderr.splitlines())
        else:assert not result.stderr
        dump(destination/f'{label}-report.json',report);reports[label]=report
        print(label,json.dumps(report),flush=True)
    assert sha(CANDIDATE)==EXPECTED_SOURCE and sha(HEADER)==EXPECTED_HEADER
    assert sha(BASE_HARNESS)==declaration['established_harness_sha256']
    dump(destination/'SUMMARY.json',{'status':'PASS','source_sha256':EXPECTED_SOURCE,
          'header_sha256':EXPECTED_HEADER,'frozen_originals_unchanged':True,'reports':reports})
    # Exclude this manifest itself; include all source, executable, log and report
    # artifacts so the exact run is reviewable without temporary-file recovery.
    files=[p for p in sorted(ROOT.rglob('*')) if p.is_file() and p.name!='MANIFEST.json']
    dump(ROOT/'MANIFEST.json',{'files':[{'path':str(p.relative_to(PROJECT)),
          'bytes':p.stat().st_size,'sha256':sha(p)} for p in files]})


if __name__=='__main__':main()
