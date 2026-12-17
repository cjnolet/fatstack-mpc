"""Frozen final normalized-coefficient Float storage experiment, known data only."""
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
    start = source.index('Coefficients colorFilter(')
    end = source.index('\ndouble db(',start)
    old = source[start:end]
    point = '    return {std::fma(alpha, amplitude, 1.0) * scale, -2 * cosine * scale,\n            std::fma(-alpha, amplitude, 1.0) * scale, -2 * cosine * scale, (1 - alpha / amplitude) * scale};'
    assert old.count(point) == 1
    replacement = '''    // Private experiment: double target arithmetic, Float32 stored endpoint.
    const Coefficients raw{std::fma(alpha, amplitude, 1.0) * scale, -2 * cosine * scale,
            std::fma(-alpha, amplitude, 1.0) * scale, -2 * cosine * scale, (1 - alpha / amplitude) * scale};
    return {float(raw.b0), float(raw.b1), float(raw.b2), float(raw.a1), float(raw.a2)};'''
    candidate = source[:start] + old.replace(point,replacement) + source[end:]
    (OUT/'H0.cpp').write_text(source); (OUT/'H1.cpp').write_text(candidate)
    (OUT/'H1.patch').write_text(''.join(difflib.unified_diff(source.splitlines(True),candidate.splitlines(True),fromfile='H2 baseline',tofile='Float-stored final Color endpoint')))
    records = json.loads((PREV/'RECORDS.json').read_text())['records']
    dump(OUT/'RECORDS.json',records)
    dump(OUT/'PROTOCOL.json',{'hypothesis':'Store final five normalized Color target coefficients in Float32 after unchanged Double RBJ calculation, retaining absolute Double interpolation and Double audio kernel. No arithmetic/control/ramp sweep or fit.', 'basis':'Mixed precision final coefficient storage can perturb low-frequency pole and zero cancellation without adopting the rejected all-Float target calculation or accumulated endpoint graph.', 'selection':'Six existing known V22 records, C25/C100, Fatness0/50/100, 96kHz, Gain1. These are selection data.', 'gate':'H0 must reproduce every accepted H2 cached Float32 word. All three C25 complete peak and RMS must improve >=1%. No complete peak/RMS or numeric pass regression in any of six cases. All outputs finite. Failed screen ends evaluation; no promotion.', 'primary':'Complete raw stereo WAV frames, no alignment, normalization, fitted gain or trim. Post100ms is separately labeled diagnostic only.', 'not_claimed':'Independent validation, perceptual/sonic identity, private coefficient extraction or production readiness.'})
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
