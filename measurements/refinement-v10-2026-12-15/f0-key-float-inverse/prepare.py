#!/usr/bin/env python3
"""Prepare owned visibility-only instrumentation and exact-float inverse protocol.

No DSP load, trace, inverse result, audio render or production edit is permitted
here. The later final freeze binds new post-warm captures after they are closed.
"""
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys

sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent
V10=OUT.parent
OLD=V10/'f0-key-identification'
POST=V10/'f0-key-post-warm'
COMPILER=Path('/Library/Developer/CommandLineTools/usr/bin/clang++')
SDK=Path('/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk')


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def inventory(p):return {str(q):sha(q) for q in sorted(Path(p).rglob('*')) if q.is_file()}
def dump(p,v):
    s=json.dumps(v,indent=2,allow_nan=False)+'\n'
    with Path(p).open('x') as f:f.write(s)


TRACE_SIGNATURE='''int block, double rate,
    int traceCapacity, int* traceCount, int* traceFrames,
    double* traceEnvelope, float* traceThreshold, float* traceReduction,
    int* traceActivated, int* traceCompAwake) {'''


def strip_bridge(text):
    text=re.sub(r'^    // TRACE_[A-Z_]+_BEGIN\n.*?^    // TRACE_[A-Z_]+_END\n','',text,flags=re.M|re.S)
    text=text.replace(TRACE_SIGNATURE,'int block, double rate) {',1)
    return text.replace('render_schedule_trace(','render_schedule(',1)


def main():
    assert not (OUT/'SOURCE-FROZEN-BEFORE-BUILD.json').exists()
    assert not (OUT/'ROOT-GO.json').exists() and not (OUT/'traces').exists()
    assert sha(OLD/'FROZEN-BEFORE.json')=='28fa04338b192e344f2c12b110f6c2234a6a4fa27bc58268ed57dafff0848d2c'
    assert sha(POST/'FROZEN-BEFORE.json')=='62626be05851b95101b1174b521ebb5b7fe8c1d2c889de85a159b4c131f9be81'
    baseline=OUT/'baseline';instrument=OUT/'instrument'
    shutil.copytree(OLD/'source-snapshot',baseline)
    shutil.copytree(baseline,instrument)
    model=(baseline/'model.cpp').read_text();assert model.count('\nprivate:\n')==1
    changed=model.replace('\nprivate:\n','\npublic:\n',1)
    (instrument/'model.cpp').write_text(changed)
    original=(baseline/'bridge.cpp').read_text()
    bridge=original.replace('render_schedule(','render_schedule_trace(',1)
    assert 'int block, double rate) {' in bridge
    bridge=bridge.replace('int block, double rate) {',TRACE_SIGNATURE,1)
    init='''    // TRACE_INIT_BEGIN
    if (eventCount != 0 || traceCapacity < (count + block - 1) / block
        || !traceCount || !traceFrames || !traceEnvelope || !traceThreshold
        || !traceReduction || !traceActivated || !traceCompAwake) return 4;
    int traceNumber = 0;
    // TRACE_INIT_END
'''
    bridge=bridge.replace('    mpc::ScopedDenormalsOff denormals;',init+'    mpc::ScopedDenormalsOff denormals;',1)
    copy='''    // TRACE_COPY_BEGIN
        traceFrames[traceNumber] = end - 1;
        traceEnvelope[traceNumber] = dsp.envelope;
        traceThreshold[traceNumber] = dsp.thresholdState;
        const double tracedRatio = dsp.envelope / (double(dsp.thresholdState) * detectorNormalization);
        traceReduction[traceNumber] = dsp.activated && tracedRatio > 1
            ? fatstackMath::pow(static_cast<float>(std::min(tracedRatio,
                double(std::numeric_limits<float>::max()))), -.9f) : 1.f;
        traceActivated[traceNumber] = dsp.activated ? 1 : 0;
        traceCompAwake[traceNumber] = dsp.idleGates[4].awake ? 1 : 0;
        ++traceNumber;
    // TRACE_COPY_END
'''
    bridge=bridge.replace('        dsp.process(context);\n','        dsp.process(context);\n'+copy,1)
    done='''    // TRACE_DONE_BEGIN
    *traceCount = traceNumber;
    // TRACE_DONE_END
'''
    bridge=bridge.replace('    return 0;\n',done+'    return 0;\n',1)
    assert strip_bridge(bridge)==original
    visibility_offset=model.index('\nprivate:\n')
    assert changed[:visibility_offset]+'\nprivate:\n'+changed[visibility_offset+len('\npublic:\n'):]==model
    (instrument/'bridge.cpp').write_text(bridge)
    jobs=read(POST/'JOBS.json')['jobs']
    query_jobs=[]
    for j in jobs:
        lo=j['prefix_frames']+round(.3*j['rate']);hi=j['prefix_frames']+j['live_frames']
        query=[n for n in range(127,j['frames'],128) if lo<=n<hi]
        assert query and all((n+1)%128==0 for n in query)
        query_jobs.append({'job':j['name'],'rate':j['rate'],'query_global_frames':query,
            'query_live_frames':[n-j['prefix_frames'] for n in query],
            'conditional_frames':[lo,hi],'query_count':len(query)})
    dump(OUT/'QUERYSET.json',{'new_query_set':'Every original128-frame call end in live.3..2s; separate from original32fixed event offsets.',
        'host_call_ends_are_global_frame_127_mod128':True,'jobs':query_jobs})
    protocol={
        'status':'PREPARE_ONLY_NO_TRACE_OR_INVERSE_RESULTS',
        'purpose':'Conditional exact all-float reduction-word constraints on retained F0/C0 identification recordings; not candidate validation.',
        'old_failed_study':{'root':str(OLD),'freeze_sha256':sha(OLD/'FROZEN-BEFORE.json'),
            'native_failure_sha256':sha(OLD/'NATIVE-FAILURE.json'),'result':'Original complete-cold instrument remains FAILED.'},
        'postwarm_capture':{'root':str(POST),'freeze_sha256':sha(POST/'FROZEN-BEFORE.json'),
            'raw_source_version':209,'raw_source_sha256':sha(baseline/'model.cpp'),
            'new_capture_binding':'Final freeze must bind completed H2/reference receipts, outputs, all metadata and guards. No trace/inverse before root GO on that freeze.'},
        'float_graph':{'Q':'IEEEbinary32 round-to-nearest ties-to-even. Use measured normal quiet-left samples; no interval widening.',
            'X':'Unobserved positive magnitude of float sample AFTER Gain cast; common strong/low path is a conditional assumption.',
            'low':'Q(Q(Q(X*B)*L)*C)',
            'strong':'Q(Q(Q(Q(X*R)*B)*L)*C)',
            'B':1.1219635009765625,'L':1.011566162109375,'C':.9885520935058594,
            'R_domain_real':[0,1.0001],
            'R_domain_float_rule':'All nonnegative finite binary32 words <= the real upper endpoint1.0001; use greatest binary32 value not exceeding that endpoint.',
            'reason_above_unity':'Public negative-power approximation may slightly exceed1 just above threshold; do not assume R<=1.'},
        'inverse':'Invert complete positive-float X preimage of low word using monotone binary search; enumerate EVERY admissible X word. For each X invert complete R float-word interval through the strong graph. Merge only overlapping/adjacent integer-word intervals; retain exact unions/counts and every incompatibility. No fitted X,R, gain correction or analytic final-round-only shortcut.',
        'query_set':'QUERYSET.json fixed before trace/inverse; every original128-frame call end in live.3..2s, alljobs/roles. Not original32queries.',
        'guards':'Bind existing postwarm low/quiet-left headroom/denominator/matched-left/right32x checks separately per native,H2,reference pair. Failed guards retain query rows as invalid, without widening. SharedLeft/uncompressedlow remain reference-conditional.',
        'owned_instrument':{'changes':['Exactly one model private: becomes public:; no process arithmetic edit.',
            'Bridge retains the same lifecycle, parameter syncing, process calls and audio copy; only renamed ABI, capacity checks and post-process scalar copies are added. Stripping the marked blocks/signature/name must reconstruct baseline bridge byte-for-byte.'],
            'trace_fields':['global last frame of each original hostcall','dsp.envelope','dsp.thresholdState',
                'derived currentR from unchanged envelope/(threshold*detectorNormalization), same activated/ratio branch/publicpower',
                'activated','compressor awake after call'],
            'limitation':'These are owned-source states, not observed reference states. Fixed F0/C0 postwarm domain makes block-end threshold/envelope sufficient for the last applied reduction.',
            'no_trace_interpretation_until':'Every one of12 complete instrumented native audio arrays equals old saved native AND new actual H2 recording bit-for-bit. Stop on first mismatch, preserve failed audio/traces.',
            'positive_controls':'At every native/H2 query, low trace R must be exactly1, activated/compawake true, and strong traced R must belong to inferred exact union. Verify every own control before reference inversion.'},
        'retention':'All complete raw recordings/primaryscores and originalcoldfailures stay unchanged. No new reference renders, no product/source/Git/device/network action. Traces/inverses are local identification only.',
        'stage_order':['prepare/sourcefreeze','owned helper compile only','pin helper+completed capture artifacts in final freeze','root final GO','trace12 with full audio parity guard','native/H2 exactinverse positive controls','reference exactinverse conditional rows'],
        'stop_rules':['No CDLL/DSP load or exactinverse before root GO binds finalfreeze and stage.',
            'No candidate or proprietary binary inspection; installed reference is only hashed/read through prior authorized recordings.',
            'Any parity/own graph failure stops before reference inference and preserves all artifacts.',
            'Keep every query, including empty unions, zero/sign incompatibilities, guardfailed and >1 compatible words. No interval widening or source retune.']}
    dump(OUT/'PROTOCOL.json',protocol)
    dump(OUT/'STRIP-AUDIT.json',{'baseline_model_sha256':sha(baseline/'model.cpp'),
        'instrument_model_sha256':sha(instrument/'model.cpp'),'one_visibility_keyword_only':True,
        'baseline_bridge_sha256':sha(baseline/'bridge.cpp'),'instrument_bridge_sha256':sha(instrument/'bridge.cpp'),
        'stripped_instrument_bridge_sha256':hashlib.sha256(strip_bridge(bridge).encode()).hexdigest(),
        'stripped_bridge_equals_baseline':True,'no_process_audio_arithmetic_delta':True})
    command=[str(COMPILER),'-std=c++17','-O3','-fno-fast-math','-ffp-contract=off','-dynamiclib',
        '-isysroot',str(SDK),'-isystem',str(SDK/'usr/include/c++/v1'),'-I',str(instrument/'framework'),
        str(instrument/'bridge.cpp'),'-o',str(OUT/'trace.dylib')]
    files=inventory(OUT)|{str(COMPILER):sha(COMPILER)}
    for p in [OLD/'FROZEN-BEFORE.json',OLD/'NATIVE-PREDICTIONS-FROZEN.json',OLD/'NATIVE-FAILURE.json',POST/'FROZEN-BEFORE.json',POST/'REUSED-NATIVE-CONTROLS.json',POST/'JOBS.json']:
        files[str(p)]=sha(p)
    files|=read(OLD/'NATIVE-PREDICTIONS-FROZEN.json')['files']
    for j in jobs:
        for probe in ['strong.wav','low.wav']:
            p=Path(j['input'])/probe;files[str(p)]=sha(p)
    dump(OUT/'SOURCE-FROZEN-BEFORE-BUILD.json',{'status':'SOURCE_PREPARED_NO_TRACE_OR_INVERSE_OUTPUT',
        'files':files,'build_command':command,'raw_baseline_sha256':sha(baseline/'model.cpp'),
        'source_rollback':'Only these owned snapshots are changed; original/root/skin/capture sources untouched.',
        'future_final_freeze_requires':['tracebinaryhash/compile receipt','completed postwarm H2/reference capture receipts, metadata,24 WAVs','all guards and native exact parity'],
        'root_final_GO_before_any_DSP_trace_or_inverse':True})
    print('Prepared sourcefreeze',sha(OUT/'SOURCE-FROZEN-BEFORE-BUILD.json'),'no trace/inverse/audio output.')


if __name__=='__main__':main()
