"""Frozen Float32 limiter arithmetic experiment, known data only."""
from pathlib import Path
import ctypes, difflib, hashlib, json, shutil, subprocess, sys
import numpy as np
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent
REPO = Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
DATA = Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc')
PREV = DATA/'measurements/refinement-v22-2026-12-16/color-raw-six-double-normalization'
SDK = DATA/'measurements/refinement-v19-2026-12-16/sleep-target-snap/source209'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x): Path(p).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')

def prepare():
    assert not (OUT/'FROZEN-BEFORE.json').exists()
    source = (REPO/'plugins/Fatstack/src/Fatstack.cpp').read_text()
    assert sha(REPO/'plugins/Fatstack/src/Fatstack.cpp') == '677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6'
    start = source.index('    double limit(double value, double normalizedKnee = .9) const {')
    end = source.index('\n    }\n};', start)+len('\n    }')
    old = source[start:end]
    replacement = """    double limit(double value, double normalizedKnee = .9) const {
        // Private Float32 scalar/table arithmetic hypothesis, unchanged table/law.
        const float x = measuredAudioFloat(value);
        const float cap = static_cast<float>(ceiling);
        const float start = cap * std::clamp(static_cast<float>(normalizedKnee), 0.f, 1.f);
        const float span = cap - start;
        if (span <= 0.f) return std::clamp(x, -cap, cap);
        const float magnitude = std::abs(x);
        if (magnitude <= start) return x;
        const float argument = (magnitude - start) / span;
        if (argument >= 8.f) return std::copysign(cap, x);
        const float position = argument * (float(tableSize) / 8.f);
        const auto index = static_cast<size_t>(position);
        const float fraction = position - float(index);
        const float low = static_cast<float>(tanhValues[index]);
        const float high = static_cast<float>(tanhValues[index + 1]);
        const float shaped = std::fma(fraction, high - low, low);
        return std::copysign(std::fma(span, shaped, start), x);
    }"""
    candidate = source[:start] + replacement + source[end:]
    (OUT/'H0.cpp').write_text(source); (OUT/'H1.cpp').write_text(candidate)
    (OUT/'H1.patch').write_text(''.join(difflib.unified_diff(source.splitlines(True),candidate.splitlines(True),fromfile='H2 baseline',tofile='Float32 limiter scalar and table arithmetic')))
    records = json.loads((PREV/'RECORDS.json').read_text())['records']
    dump(OUT/'RECORDS.json',records)
    dump(OUT/'PROTOCOL.json',{'hypothesis':'Evaluate limiter input projection, knee start/span, argument and existing4096 linear table interpolation in Float32, with Float32 FMA interpolation/output. Keep table grid, knee smoothing, ceiling, upstream graph and every other path unchanged.', 'basis':'Accepted measured module boundaries use Float32 samples but limiter internal scalar/table arithmetic is Double; single-precision module arithmetic is a distinct hypothesis from previously rejected analytical Double tanh.', 'prior':'V8 analytical Double tanh replacement already rejected; not repeated. No coefficient/control fit or table-grid change.', 'selection':'Six existing known V22 high-drive records, C25/C100, Fatness0/50/100,96kHz,Gain1. Selection only.', 'gate':'Baseline must reproduce accepted H2 cache words exactly. All outputs finite. Candidate must improve complete RMS >=1% on all three C25 records and not regress complete peak/RMS or numeric passes on any six. Failure stops screen. No promotion from selection alone.', 'primary':'Complete raw stereo; no alignment, fitted gain, normalization or trimming. Post100ms separate diagnostic.', 'not_claimed':'Independent validation, perceptual equality or identified private arithmetic.'})
    for model in ['H0','H1']:
        folder=OUT/'build'/model; folder.mkdir(parents=True)
        shutil.copyfile(OUT/(model+'.cpp'),folder/'model.cpp')
        shutil.copyfile(PREV/'models/baseline/bridge.cpp',folder/'bridge.cpp')
        for name in ['FastApproxMath.h','FloatGainMapping.h']:
            shutil.copyfile(REPO/'plugins/Fatstack/src'/name,folder/name)
    paths=[REPO/'plugins/Fatstack/src/Fatstack.cpp',PREV/'RECORDS.json',Path(__file__),OUT/'H0.cpp',OUT/'H1.cpp',OUT/'H1.patch',OUT/'PROTOCOL.json',OUT/'RECORDS.json']
    for r in records:
        paths.extend(Path(r['record'][key]) for key in ['input','reference'])
        paths.append(Path(r['accepted_H2_cache']['path']))
    paths += [p for p in (OUT/'build').rglob('*') if p.is_file()]
    dump(OUT/'FROZEN-BEFORE.json',{'before_build_or_native_audio':True,'files':{str(p):sha(p) for p in paths},'python':sys.executable,'compiler':subprocess.check_output(['clang++','--version'],text=True)})

def check():
    for p,h in json.loads((OUT/'FROZEN-BEFORE.json').read_text())['files'].items(): assert sha(p)==h,p
def build():
    check(); commands={}
    for model in ['H0','H1']:
        folder=OUT/'build'/model
        cmd=['/Library/Developer/CommandLineTools/usr/bin/clang++','-std=c++17','-O3','-fno-fast-math','-ffp-contract=off','-fno-associative-math','-dynamiclib','-nostdinc++','-isysroot','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-I',str(SDK),'-I',str(SDK/'framework'),str(folder/'bridge.cpp'),'-o',str(folder/'render.dylib')]
        run=subprocess.run(cmd,text=True,capture_output=True);(folder/'compile.log').write_text(run.stdout+run.stderr)
        assert run.returncode==0,run.stderr
        commands[model]={'command':cmd,'library_sha256':sha(folder/'render.dylib')}
    dump(OUT/'BUILD.json',commands)

def metric(y,ref):
    e=y.astype(np.float64)-ref.astype(np.float64)
    return {'peak_FS':float(np.max(abs(e))),'rms_FS':float(np.sqrt(np.mean(e*e))),'pass_1e_6':bool(np.max(abs(e))<=1e-6)}
def evaluate():
    check(); rows=[]; libs={}
    arr=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS'); ints=np.ctypeslib.ndpointer(dtype=np.int32,flags='C_CONTIGUOUS')
    for model in ['H0','H1']:
        libs[model]=ctypes.CDLL(str(OUT/'build'/model/'render.dylib'))
        libs[model].render_schedule.argtypes=[ctypes.c_int,arr,arr,arr,ctypes.c_int,ints,arr,ctypes.c_int,ctypes.c_double]
        libs[model].render_schedule.restype=ctypes.c_int
    for i,old in enumerate(json.loads((OUT/'RECORDS.json').read_text())):
        r=old['record']; rate,x=wavfile.read(r['input']); rr,ref=wavfile.read(r['reference']); _,cache=wavfile.read(old['accepted_H2_cache']['path'])
        assert rate==rr==r['rate'] and x.shape==ref.shape==cache.shape
        x=np.ascontiguousarray(x,np.float32); initial=np.array(r['initial'],np.float32)
        events=r['events']; assert not events
        row={'key':r['key'],'C25_target':old['C25_target'],'frames':len(x),'rate':rate,'models':{}}
        for model in ['H0','H1']:
            output=np.empty_like(x)
            status=libs[model].render_schedule(len(x),x,output,initial,0,np.empty(0,np.int32),np.empty(0,np.float32),r['block'],float(rate)); assert status==0
            assert np.isfinite(output).all()
            if model=='H0': assert output.tobytes()==cache.tobytes(),r['key']
            dest=OUT/'audio'/model;dest.mkdir(parents=True,exist_ok=True);wavfile.write(dest/(str(i)+'.wav'),rate,output)
            row['models'][model]={'full':metric(output,ref),'post100ms':metric(output[rate//10:],ref[rate//10:]),'sha256_raw':hashlib.sha256(output.tobytes()).hexdigest(),'H2_words_exact':bool(output.tobytes()==cache.tobytes())}
        b=row['models']['H0']['full']; c=row['models']['H1']['full']
        row['peak_improvement_percent']=100*(1-c['peak_FS']/b['peak_FS']);row['rms_improvement_percent']=100*(1-c['rms_FS']/b['rms_FS'])
        row['target_gate']=not row['C25_target'] or (c['peak_FS']<=.99*b['peak_FS'] and c['rms_FS']<=.99*b['rms_FS'])
        row['nonregression_gate']=c['peak_FS']<=b['peak_FS'] and c['rms_FS']<=b['rms_FS'] and (not b['pass_1e_6'] or c['pass_1e_6'])
        rows.append(row);print(json.dumps(row),flush=True)
    result={'baseline_all_cache_words_exact':all(r['models']['H0']['H2_words_exact'] for r in rows),'rows':rows,'screen_pass':all(r['target_gate'] and r['nonregression_gate'] for r in rows),'selection_only':True,'all_outputs_finite':True}
    check();dump(OUT/'RESULTS.json',result)

if __name__=='__main__':
    {'prepare':prepare,'build':build,'evaluate':evaluate}[sys.argv[1]]()
