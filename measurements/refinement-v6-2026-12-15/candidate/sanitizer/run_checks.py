#!/usr/bin/env python3
"""Actual-source sanitizers, own-wake contracts and frozen public-audio fixtures."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import subprocess

import numpy as np

sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parent
PROJECT=ROOT.parents[3]
CANDIDATE=ROOT.parent/'Fatstack-v026.cpp'
EXPECTED='c6f67baa4009195b02f52ef749c23173df394e5e8076b35b53e7954ca5ac9167'
HEADER=PROJECT/'plugins/Fatstack/src/FastApproxMath.h'
HEADER_HASH='045045860b5fbb610c57577b8781e4450ddf5c80eace18657dce2f45b2df6ed4'

HELPERS=r'''
#include <fstream>
#include <string>
struct Wave { uint32_t rate=0;std::vector<float> audio; };
Wave loadWave(const char* path) {
 std::ifstream input(path,std::ios::binary);if(!input)throw std::runtime_error(std::string("Missing fixture ")+path);
 auto u32=[&](){uint32_t value=0;input.read(reinterpret_cast<char*>(&value),4);return value;};
 char marker[4];input.read(marker,4);require(std::memcmp(marker,"RIFF",4)==0,"Bad fixtureRIFF");u32();
 input.read(marker,4);require(std::memcmp(marker,"WAVE",4)==0,"Bad fixtureWAVE");
 Wave result;bool foundFormat=false,foundData=false;
 while(input && !foundData){
  input.read(marker,4);const uint32_t count=u32();if(!input)break;
  if(std::memcmp(marker,"fmt ",4)==0){
   require(count>=16,"Short fixture fmt");uint16_t format=0,channels=0,bits=0,alignment=0;
   input.read(reinterpret_cast<char*>(&format),2);input.read(reinterpret_cast<char*>(&channels),2);result.rate=u32();u32();
   input.read(reinterpret_cast<char*>(&alignment),2);input.read(reinterpret_cast<char*>(&bits),2);
   require(format==3 && channels==2 && bits==32 && alignment==8,"Expected stereo float32 fixture");
   if(count>16)input.seekg(count-16,std::ios::cur);foundFormat=true;
  }else if(std::memcmp(marker,"data",4)==0){
   require(foundFormat && count%8==0,"Bad fixture data");result.audio.resize(count/4);
   input.read(reinterpret_cast<char*>(result.audio.data()),count);require(bool(input),"Short fixture samples");foundData=true;
  }else input.seekg(count,std::ios::cur);
  if(count&1u)input.seekg(1,std::ios::cur);
 }
 require(foundData,"No fixture audio");return result;
}
'''

WAKE_CPP=r'''
  size_t wakeWitnessSamples=0,wakeWitnessCases=0,wakeResetAliasChecks=0,idleContractChecks=0;
  double wakeWitnessMax=0;
  // These bit patterns/first-feedthrough expectations were independently
  // recovered from public audio before this candidate existed.
  for(int delay:{1,7,31,32,33,63,64,65,79}) {
   Fatstack dsp;for(int k=0;k<4;++k)dsp.set(k,0);dsp.prepare(44100,1);
   const int length=delay+65;std::vector<float> expectedLeft(length),expectedRight(length);
   float firstB0=fatstackMath::fromBits(0x38529c89u);
   for(int phase=0;phase<std::min(delay,32);++phase)firstB0+=fatstackMath::fromBits(0x3cff7183u);
   const float expectedFirst=fatstackMath::fromBits(0x38529c89u)*(firstB0*std::ldexp(1.f,-5));
   for(int run=0;run<2;++run) {
    if(run)dsp.reset();
    for(int frame=0;frame<length;++frame){
     float left=frame==delay?std::ldexp(1.f,-5):0.f;
     float right=(frame+1)*std::ldexp(1.f,-16),outLeft=0,outRight=0;
     const float* inputs[]={&left,&right};float* outputs[]={run?&left:&outLeft,run?&right:&outRight};
     mpc::ProcessContext context;context.inputs=inputs;context.outputs=outputs;
     context.numInputs=context.numOutputs=2;context.numFrames=1;context.sampleRate=44100;
     if(frame==delay){auto empty=context;empty.inputs=nullptr;empty.outputs=nullptr;empty.numFrames=0;dsp.process(empty);}
     dsp.process(context);const float actualLeft=*outputs[0],actualRight=*outputs[1];
     require(std::isfinite(actualLeft)&&std::isfinite(actualRight),"Nonfinite own-wake witness");
     if(frame<delay){require(actualLeft==0,"Left own-wake witness not silent before pulse");
       require(std::abs(actualRight)<IdleGate::threshold,"Guard unexpectedly woke downstream before delayed pulse");}
     if(frame==delay){
      const double error=std::abs(double(actualLeft)-expectedFirst);wakeWitnessMax=std::max(wakeWitnessMax,error);
      require(actualLeft==expectedFirst,"HP2 first-wake clock advanced while that stage slept");++wakeWitnessSamples;
     }
     if(run){require(actualLeft==expectedLeft[frame]&&actualRight==expectedRight[frame],"Own-wake reset/in-place changed output");wakeResetAliasChecks+=2;}
     else{expectedLeft[frame]=actualLeft;expectedRight[frame]=actualRight;}
    }
   }
   ++wakeWitnessCases;
  }
  // Direct public activity-boundary contract, including final partial chunks
  // and an output tail that must keep its own stage awake.
  for(int count:{1,31,63,64,65}){
   std::vector<double> a(count,0),b(count,0),c(count,0),d(count,0);IdleGate gate,other;
   a.back()=IdleGate::threshold;require(!gate.begin(a.data(),b.data(),count),"Exact floor woke idle gate");++idleContractChecks;
   a.back()=std::nextafter(float(IdleGate::threshold),std::numeric_limits<float>::infinity());
   require(gate.begin(a.data(),b.data(),count),"Last sample above floor failed to wake gate");++idleContractChecks;
   require(!other.begin(c.data(),d.data(),count),"Independent idle stage woke without input");++idleContractChecks;
   a.back()=0;const auto before=gate.quiet;gate.end(a.data(),b.data(),c.data(),d.data(),0,8000);
   require(gate.quiet==before,"Zero frame gate update advanced timeout");++idleContractChecks;
   c.back()=2*IdleGate::threshold;gate.end(a.data(),b.data(),c.data(),d.data(),count,8000);
   require(gate.awake && gate.quiet==0,"Output tail did not keep own gate awake");++idleContractChecks;c.back()=0;
   int quiet=0;
   while(quiet<7999){int n=std::min(count,7999-quiet);gate.end(a.data(),b.data(),c.data(),d.data(),n,8000);quiet+=n;}
   require(gate.awake && gate.quiet==7999,"Gate slept before one-second boundary");++idleContractChecks;
   gate.end(a.data(),b.data(),c.data(),d.data(),1,8000);require(!gate.awake,"Gate did not sleep at one second");++idleContractChecks;
  }
  size_t fixtureCases=0,fixtureSampleChecks=0,fixtureExactSamples=0,fixtureAliasChecks=0;
  double fixtureMaximum=0,fixtureAliasMaximum=0;
  struct Fixture{const char* input;const char* reference;int block;int warmup;double tolerance;};
  const Fixture fixtures[]={FIXTURE_ROWS};
  for(const auto& fixture:fixtures){
   const Wave source=loadWave(fixture.input),reference=loadWave(fixture.reference);
   require(source.rate==reference.rate && source.audio.size()==reference.audio.size(),"Fixture rate/shape mismatch");
   const int frames=static_cast<int>(source.audio.size()/2);
   std::vector<float> left(frames),right(frames),outLeft(frames),outRight(frames),firstOutput(source.audio.size());
   for(int n=0;n<frames;++n){left[n]=source.audio[n*2];right[n]=source.audio[n*2+1];}
   Fatstack dsp;for(int k=0;k<4;++k)dsp.set(k,0);dsp.prepare(source.rate,fixture.block);
   for(int run=0;run<2;++run){
    if(run)dsp.reset();
    for(int cycle=0;cycle<=fixture.warmup;++cycle)for(int offset=0;offset<frames;offset+=fixture.block){
     const int count=std::min(fixture.block,frames-offset);
     std::vector<float> aliasLeft,aliasRight;
     if(run){aliasLeft.assign(left.begin()+offset,left.begin()+offset+count);aliasRight.assign(right.begin()+offset,right.begin()+offset+count);}
     const float* inputs[]={run?aliasLeft.data():left.data()+offset,run?aliasRight.data():right.data()+offset};
     float* outputs[]={run?aliasLeft.data():outLeft.data()+offset,run?aliasRight.data():outRight.data()+offset};
     mpc::ProcessContext context;context.inputs=inputs;context.outputs=outputs;context.numInputs=context.numOutputs=2;
     context.numFrames=count;context.sampleRate=source.rate;dsp.process(context);
     if(cycle==fixture.warmup)for(int n=0;n<count;++n)for(int channel=0;channel<2;++channel){
      const int index=(offset+n)*2+channel;const float actual=outputs[channel][n],expected=reference.audio[index];
      require(std::isfinite(actual),"Nonfinite complete public fixture output");
      const double error=std::abs(double(actual)-expected);fixtureMaximum=std::max(fixtureMaximum,error);
      require(error<=fixture.tolerance,"Actual source differs from frozen complete public-audio fixture");
      ++fixtureSampleChecks;if(actual==expected)++fixtureExactSamples;
      if(run){const double aliasError=std::abs(double(actual)-firstOutput[index]);fixtureAliasMaximum=std::max(fixtureAliasMaximum,aliasError);
       require(aliasError==0,"Fixture in-place replay differs from separate output");++fixtureAliasChecks;}
      else firstOutput[index]=actual;
     }
    }
   }
   ++fixtureCases;
  }
  std::cerr<<std::setprecision(16)<<"WAKE_JSON {\"own_wake_cases\":"<<wakeWitnessCases
    <<",\"first_wake_sample_checks\":"<<wakeWitnessSamples<<",\"first_wake_max_error\":"<<wakeWitnessMax
    <<",\"own_wake_reset_alias_sample_checks\":"<<wakeResetAliasChecks<<",\"idle_contract_checks\":"<<idleContractChecks
    <<",\"frozen_public_fixture_cases\":"<<fixtureCases<<",\"fixture_sample_checks\":"<<fixtureSampleChecks
    <<",\"fixture_exact_samples\":"<<fixtureExactSamples<<",\"fixture_max_raw_error\":"<<fixtureMaximum
    <<",\"fixture_alias_checks\":"<<fixtureAliasChecks<<",\"fixture_alias_max_error\":"<<fixtureAliasMaximum<<",\"status\":\"PASS\"}\n";
'''


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def dump(path,value):Path(path).write_text(json.dumps(value,indent=2,allow_nan=False)+'\n')
def imported(path,name):
    spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module


def fixtures():
    base=PROJECT/'measurements/refinement-v6-2026-12-15';records=[]
    for sub,input_dir,reference_dir,block,warmup,tolerance in [
      ('startup/hp44100-discriminator','full-model-unseen','full-model-unseen-reference-b1/F0',1,0,2e-18),
      ('startup/hp2-cold44100','fresh-input','fresh-reference/F0',1,0,2e-18)]:
        root=base/sub
        for path in sorted((root/input_dir).glob('*.wav')):
            records.append({'input':path,'reference':root/reference_dir/path.name,'block':block,'warmup':warmup,'tolerance':tolerance})
    for kind,case,block,warmup in [('hp1-isolation','F0_C0',1,0),('hp2-isolation','base',64,12)]:
        root=base/'hp-identification'/kind/'fresh'
        for rate in (48000,96000):
            for path in sorted((root/f'input-{rate}').glob('*.wav')):
                records.append({'input':path,'reference':root/f'reference-{rate}'/case/path.name,'block':block,'warmup':warmup,'tolerance':0})
    assert len(records)==32
    return records


def main():
    assert sha(CANDIDATE)==EXPECTED and sha(HEADER)==HEADER_HASH
    lock=ROOT.parent/'MODEL-LOCK.json';stability=ROOT.parent/'STABILITY.json';lock_hash=sha(lock);stability_hash=sha(stability)
    assert json.loads(lock.read_text())['source_sha256']==EXPECTED
    stable=json.loads(stability.read_text());assert stable['all_strict_jury_pass'] and len(stable['rows'])==70
    for row in stable['rows']:
        assert abs(row['a2'])<1 and 1+row['a1']+row['a2']>0 and 1-row['a1']+row['a2']>0
        assert np.max(abs(np.roots([1,row['a1'],row['a2']])))<1
    destination=ROOT/'results';destination.mkdir(exist_ok=False)
    source=destination/'Fatstack.cpp';source.write_bytes(CANDIDATE.read_bytes());(destination/'FastApproxMath.h').write_bytes(HEADER.read_bytes())
    (destination/'MODEL-LOCK.json').write_bytes(lock.read_bytes());(destination/'STABILITY.json').write_bytes(stability.read_bytes())
    original_path=PROJECT/'tools/test_model_v2.py';original=imported(original_path,'established_harness')
    prior_path=PROJECT/'measurements/refinement-v5-2026-12-15/native-candidate/run_checks.py';prior=imported(prior_path,'prior_edges')
    fixture_rows=fixtures();fixture_records=[]
    for row in fixture_rows:
        assert row['reference'].is_file()
        fixture_records.append({**{key:str(value) if isinstance(value,Path) else value for key,value in row.items()},
             'input_sha256':sha(row['input']),'reference_sha256':sha(row['reference'])})
    dump(destination/'FIXTURES.json',fixture_records)
    declarations={'source_sha256':EXPECTED,'header_sha256':HEADER_HASH,'model_lock_sha256':lock_hash,
       'stability_sha256':stability_hash,'independent_stability_rows':70,'established_harness_sha256':sha(original_path),
       'prior_edge_harness_sha256':sha(prior_path),'established_coverage':'Full unchanged3,726,800stress/304,920alias suite atO1 andO3.',
       'new_coverage':'Prior44rate-I/O edge matrix plus independent44.1HP2firstwake delays1/7/31/32/33/63/64/65/79, reset/inplace replay, strictfloor/quiettimeout/independentgate contracts, and32frozen public-audio fixtures atoriginalblocks/warmups. Every complete fixture sample compared; no mask.',
       'scope':'Actual frozen source snapshot only. No candidate/root/wrapper/skin/Git/device edits.'}
    dump(destination/'DECLARATION.json',declarations)
    rows=',\n'.join('{'+','.join([json.dumps(str(row['input'])),json.dumps(str(row['reference'])),str(row['block']),str(row['warmup']),repr(row['tolerance'])])+'}' for row in fixture_rows)
    replacement='  std::cout<<std::setprecision(16)<<';assert original.CPP.count(replacement)==1
    extended=original.CPP.replace('int main() {',HELPERS+'\nint main() {')
    extended=extended.replace(replacement,prior.EDGE_CPP+'\n'+WAKE_CPP.replace('FIXTURE_ROWS',rows)+'\n'+replacement)
    sdk=PROJECT.parent/'mpc-plugin-builder-sdk';common=['clang++','-std=c++17','-g','-ffp-contract=off','-fno-fast-math',
       '-fno-omit-frame-pointer','-fsanitize=address,undefined','-fno-sanitize-recover=all',
       '-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-I',str(sdk/'framework')]
    env=os.environ.copy();env['ASAN_OPTIONS']='detect_leaks=0:halt_on_error=1:abort_on_error=1';env['UBSAN_OPTIONS']='halt_on_error=1:print_stacktrace=1'
    reports={}
    for name,body,opt in [('baseline',original.CPP,'-O1'),('edge-and-own-wake',extended,'-O3')]:
        cpp=destination/(name+'.cpp');exe=destination/name;cpp.write_text(body.replace('FATSTACK_SOURCE_PATH',str(source)))
        command=[*common,opt,str(cpp),'-o',str(exe)];compiled=subprocess.run(command,text=True,capture_output=True)
        (destination/(name+'-compile.log')).write_text(compiled.stdout+compiled.stderr);dump(destination/(name+'-compile.json'),{'command':command,'returncode':compiled.returncode});compiled.check_returncode()
        result=subprocess.run([str(exe)],text=True,capture_output=True,env=env)
        (destination/(name+'.stdout.log')).write_text(result.stdout);(destination/(name+'.stderr.log')).write_text(result.stderr)
        dump(destination/(name+'-run.json'),{'returncode':result.returncode,'ASAN_OPTIONS':env['ASAN_OPTIONS'],'UBSAN_OPTIONS':env['UBSAN_OPTIONS']});result.check_returncode()
        report=json.loads(result.stdout);report.update(source_sha256=sha(source),header_sha256=sha(destination/'FastApproxMath.h'),
             harness_sha256=sha(cpp),binary_sha256=sha(exe),optimization=opt)
        extras={}
        for line in result.stderr.splitlines():
            if line.startswith('EDGE_JSON '):extras['edge']=json.loads(line[10:])
            elif line.startswith('WAKE_JSON '):extras['own_wake_and_fixtures']=json.loads(line[10:])
            elif line:raise RuntimeError('Unexpected sanitizer stderr:'+line)
        report.update(extras);dump(destination/(name+'-report.json'),report);reports[name]=report;print(name,json.dumps(report),flush=True)
    assert sha(CANDIDATE)==EXPECTED and sha(HEADER)==HEADER_HASH and sha(lock)==lock_hash and sha(stability)==stability_hash
    assert all(sha(row['input'])==record['input_sha256'] and sha(row['reference'])==record['reference_sha256'] for row,record in zip(fixture_rows,fixture_records))
    dump(destination/'SUMMARY.json',{'status':'PASS','source_sha256':EXPECTED,'header_sha256':HEADER_HASH,
         'frozen_inputs_unchanged':True,'independent_stability_rows':70,'reports':reports})
    files=[path for path in sorted(ROOT.rglob('*')) if path.is_file() and path.name!='MANIFEST.json']
    dump(ROOT/'MANIFEST.json',{'files':[{'path':str(path.relative_to(PROJECT)),'sha256':sha(path),'bytes':path.stat().st_size} for path in files]})


if __name__=='__main__':main()
