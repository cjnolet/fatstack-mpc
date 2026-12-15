#!/usr/bin/env python3
"""Equation-grounded local float coefficient recovery; no gain fit or product edits."""
import argparse
import ctypes
import hashlib
import json
from pathlib import Path
import subprocess

import numpy as np
from scipy.io import wavfile

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[3]
PREV=OUT.parent/'impulse-study'
ENDPOINTS={'C1':(240000,''),'C004':(408000,''),'C0':(408000,'C0_')}
N=16384


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.write_text(json.dumps(d,indent=2,allow_nan=False)+'\n')
def bits(x):return int(np.float32(x).view(np.uint32))
def value(i):return np.array(i,np.uint32).view(np.float32).item()
def offset(x,n):return value(bits(x)+n)
def read(endpoint,scalar,probe):
    onset,prefix=ENDPOINTS[endpoint];p=PREV/'reference'/(prefix+scalar)/(probe+'.wav');sr,x=wavfile.read(p)
    assert sr==96000 and x.dtype==np.float32 and x.shape[1]==2
    return x[onset:onset+N,0]


def odd(endpoint,scale):
    # Exact known power-of-two de-embedding, not a fitted gain or C0 proxy.
    yp=read(endpoint,'quarter','positive_'+scale).astype(float)*4
    yn=read(endpoint,'quarter','negative_'+scale).astype(float)*4
    return (yp-yn)/2


def stable(c):return min(1+c[3]+c[4],1-c[3]+c[4],1-abs(c[4]))>0


def declare():
    if (OUT/'DECLARATION.json').exists():raise FileExistsError('Already declared')
    sets={};derivation=[]
    for endpoint in ENDPOINTS:
        observations=[odd(endpoint,scale) for scale in ['full','half']];amps=[2.**-17,2.**-18]
        b0s=[bits(y[0]/a) for y,a in zip(observations,amps)]
        assert len(set(b0s))==1
        b0=value(b0s[0]);centers=[float(y[1]/(a-y[0])) for y,a in zip(observations,amps)]
        a1center=np.float32(np.median(centers));candidates=[]
        for d1 in range(-4,5):
            a1=offset(a1center,d1)
            a2centers=[(float(np.float32(-np.float32(a1)*np.float32(y[2])))-y[3])/y[1] for y in observations]
            a2center=np.float32(np.median(a2centers))
            for d2 in range(-8,9):
                a2=offset(a2center,d2)
                b2centers=[(y[2]+a2*y[0]+a1*y[1])/a for y,a in zip(observations,amps)]
                b2center=np.float32(np.median(b2centers))
                for db in range(-2,3):
                    b2=offset(b2center,db);c=[b0,a1,b2,a1,a2]
                    if stable(c):candidates.append({'id':len(candidates),'coefficients':c,'bits':list(map(bits,c)),
                        'd1':d1,'d2':d2,'db':db,'a2_center_bits':bits(a2center),'b2_center_bits':bits(b2center)})
        sets[endpoint]=candidates
        derivation.append({'endpoint':endpoint,'b0_bits':b0s[0],'b0':b0,'a1_raw_centers':centers,
            'a1_center_bits':bits(a1center),'a1_center':float(a1center),'stable_candidates':len(candidates),
            'odd_first4_full':observations[0][:4].tolist(),'odd_first4_half':observations[1][:4].tolist(),
            'matched_zero_peak_Color_coordinates':float(np.max(abs(read(endpoint,'quarter','zero').astype(float)*4)))})
    write(OUT/'NEIGHBORHOOD.json',sets)
    write(OUT/'DECLARATION.json',{'scope':'New bounded float kernel/bit recovery from existing isolated traces. Independent of completed FIR/AR2 study; no output-gain fit, product change or parameter law lookup.',
        'kernel':'Float DFI with chained FMAs: fma(-a2,y2,fma(-a1,y1,fma(b2,x2,fma(b1,x1,b0*x)))). First test only this HP-supported form; b1=a1 is a hypothesis.',
        'bounds':'b0 pinned by all signed binary feedthroughs; a1 +/-4ULP about median paired-odd n1 equation. For eacha1, a2 +/-8ULP about median full/half n3 equation with rounded -a1*y2. For eachpair,b2 +/-2ULP about median n2 inversion. Strictly stable candidates only; no AR-centered or widened search.',
        'equations':{'a1':'odd_y1/(delta-odd_y0)','a2':'(float(-a1*odd_y2)-odd_y3)/odd_y1','b2':'(odd_y2+a2*odd_y0+a1*odd_y1)/delta'},
        'derivation':derivation,'scoring':'All16384 samples of both full/half odd responses. Rank max raw Color-coordinate residual, then RMS, then candidateid; retain every score. Full zero/positive/negative raw outputs and even components are separate diagnostics, never masked or gain corrected.',
        'denormal':'Signal kernel starts with zero state, literal input, no injected forcing. Paired odd response reduces shared zero-history bias for bit identification only. Keep complete raw zero/even errors, and separately report fixed training-zero additive prediction; neither is an exact forcing recovery.',
        'selection':'Select stable lexicographic minimum per endpoint, retain primary ties and neighborhood-edge flags. Freeze before NEW independent waveform generation; do not infer original bits from selection alone.',
        'fresh_seed':2026121573,'fresh_scope':'New sustained nonzero multisine/noise, chirp and multilevelbinary signals; full16384-sample endpoints at original positions and both exact scalar settings. No startup trimming, gain fit or post-validation coefficient change.'})
    dependencies=[Path(__file__),OUT/'kernel.cpp',OUT/'DECLARATION.json',OUT/'NEIGHBORHOOD.json',
        PREV/'MODEL-LOCK.json',PREV/'DECLARATION.json',PREV/'plan.json',ROOT/'plugins/Fatstack/src/Fatstack.cpp',ROOT/'plugins/Fatstack/src/FastApproxMath.h']
    dependencies += list((PREV/'reference').glob('*/*.wav'))
    write(OUT/'frozen-before.json',{'files':{str(p):sha(p) for p in dependencies}})
    print('Declared',[(r['endpoint'],r['stable_candidates']) for r in derivation])


def check():
    d=json.loads((OUT/'frozen-before.json').read_text())
    for name,h in d['files'].items():assert sha(Path(name))==h,name
    return d


def library():
    lib=ctypes.CDLL(str(OUT/'kernel.dylib'));floats=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');doubles=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
    lib.score.argtypes=[ctypes.c_int,ctypes.c_int,floats,doubles,floats,doubles];lib.score.restype=None
    lib.render.argtypes=[ctypes.c_int,floats,floats,floats];lib.render.restype=None
    return lib


def render_signal(lib,x,c):
    x=np.ascontiguousarray(x,np.float32);y=np.empty_like(x);lib.render(len(x),x,y,np.ascontiguousarray(c,np.float32));return y


def fit():
    check()
    if (OUT/'MODEL-LOCK.json').exists():raise FileExistsError('No refitting')
    command=['clang++','-std=c++17','-O3','-ffp-contract=off','-fno-fast-math','-shared','-dynamiclib','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1',str(OUT/'kernel.cpp'),'-o',str(OUT/'kernel.dylib')]
    subprocess.run(command,check=True);lib=library();sets=json.loads((OUT/'NEIGHBORHOOD.json').read_text());selected={};reports={};raw=[]
    for endpoint,candidates in sets.items():
        coefficients=np.ascontiguousarray([c['coefficients'] for c in candidates],np.float32)
        targets=np.ascontiguousarray([odd(endpoint,'full'),odd(endpoint,'half')],np.float64);scores=np.empty((len(candidates),2),np.float64)
        lib.score(len(candidates),N,coefficients,targets,np.array([2.**-17,2.**-18],np.float32),scores)
        ranked=sorted(range(len(candidates)),key=lambda i:(scores[i,0],scores[i,1],i));winner=ranked[0]
        best={**candidates[winner],'odd_max_error':float(scores[winner,0]),'odd_rms_error':float(scores[winner,1]),
              'primary_max_ties':sum(scores[:,0]==scores[winner,0]),'max_and_rms_ties':sum(np.all(scores==scores[winner],axis=1)),
              'on_declared_edge':bool(abs(candidates[winner]['d1'])==4 or abs(candidates[winner]['d2'])==8 or abs(candidates[winner]['db'])==2)}
        # Convert NumPy reduction scalars explicitly for frozen JSON metadata.
        best['primary_max_ties']=int(best['primary_max_ties']);best['max_and_rms_ties']=int(best['max_and_rms_ties'])
        selected[endpoint]=best
        reports[endpoint]={'selected':best,'scores':[{'id':i,'max_error':float(s[0]),'rms_error':float(s[1])} for i,s in enumerate(scores)]}
        for scalar,gain in [('quarter',.25),('eighth',.125)]:
            zero=read(endpoint,scalar,'zero')
            for probe,amplitude in [('zero',0.),('positive_full',2.**-17),('negative_full',-2.**-17),('positive_half',2.**-18),('negative_half',-2.**-18)]:
                x=np.zeros(N,np.float32);x[0]=amplitude;signal=render_signal(lib,x,best['coefficients']);actual=read(endpoint,scalar,probe)
                for mode,bias in [('zero_state_no_forcing',0.),('fixed_training_zero_additive_diagnostic',zero.astype(float))]:
                    predicted=(gain*signal.astype(float)+bias).astype(np.float32);e=predicted.astype(float)-actual.astype(float)
                    raw.append({'endpoint':endpoint,'scalar':scalar,'probe':probe,'mode':mode,'max_error':float(np.max(abs(e))),
                        'rms_error':float(np.sqrt(np.mean(e*e))),'audio_bits_equal':bool(np.array_equal(predicted.view(np.uint32),actual.view(np.uint32))),
                        'equal_samples':int(np.count_nonzero(predicted.view(np.uint32)==actual.view(np.uint32))),'samples':N})
    write(OUT/'search-results.json',{'endpoints':reports,'raw_diagnostics':raw,'no_gain_fit':True,'kernel_sha256':sha(OUT/'kernel.cpp'),'compile':command})
    check()
    write(OUT/'MODEL-LOCK.json',{'scope':'Selected bounded chained-FMA hypotheses; no original-bit/exactness claim before fresh data. Full raw zero-history residuals retained.',
        'selected':selected,'source_sha256':sha(Path(__file__)),'kernel_sha256':sha(OUT/'kernel.cpp'),'library_sha256':sha(OUT/'kernel.dylib'),
        'search_results_sha256':sha(OUT/'search-results.json'),'declaration_sha256':sha(OUT/'DECLARATION.json'),'fresh_seed':2026121573})
    print(json.dumps(selected,indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('command',choices=['declare','fit']);a=p.parse_args();globals()[a.command]()
