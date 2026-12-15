#!/usr/bin/env python3
"""Bounded post-hoc public scalar arithmetic; never process audio or build DSP."""
import hashlib
import json
import math
from pathlib import Path
import subprocess

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
PUBLIC=ROOT.parent/'fastapprox/fastapprox'
MEASURED=OUT.parent/'high-color-silent-first/RESULTS.json'


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path):return json.loads(path.read_text())
def dump(path,value):
    with path.open('x') as stream:stream.write(json.dumps(value,indent=2,allow_nan=False)+'\n')
def run(command):
    result=subprocess.run(command,capture_output=True,text=True);result.check_returncode()
    return {'command':command,'returncode':result.returncode,'stdout':result.stdout,'stderr':result.stderr}


def main():
    assert not (OUT/'FROZEN-BEFORE-PROBE.json').exists()
    assert sha(MEASURED)=='303fe71b64a8929fc6eee1a6b9b4ef69063f089c2d5e7fa6125a9cac5c3d7d5e'
    public_dir=OUT/'public';public_dir.mkdir()
    dependencies={}
    for name in ['fastpow.h','fastlog.h','fastexp.h','sse.h','cast.h']:
        source=PUBLIC/'src'/name;target=public_dir/name
        target.write_bytes(source.read_bytes());dependencies[str(source)]=sha(source)
    (public_dir/'COPYING').write_bytes((PUBLIC/'COPYING').read_bytes())
    adapted=OUT/'adapted';adapted.mkdir()
    header=ROOT/'plugins/Fatstack/src/FastApproxMath.h'
    assert sha(header)=='045045860b5fbb610c57577b8781e4450ddf5c80eace18657dce2f45b2df6ed4'
    (adapted/'FastApproxMath.h').write_bytes(header.read_bytes())
    prior=[ROOT/'tools/research_sample_linear_v3.py',
           ROOT/'tools/analyze_color_target_constraints_v6.py',
           ROOT/'measurements/refinement-v6-2026-12-15/color-target-constraints/FINDINGS.md']
    dump(OUT/'DECLARATION.json',{
        'status':'POST_HOC_SOURCE_ONLY_SCALAR_PROBE_FROZEN_BEFORE_THIS_PROBE_EXECUTION',
        'motivation':'Root already observed related scalar temporaries and inferred amplitude/BW systematics from the closed high-Color fits. This is a reproducibility/graph distinction, not unseen validation.',
        'nodes':['Upstream scalar fastlog2(2) and fastlog(2) with implicit contraction off.',
                 'Owned explicit-FMA log2(2), and float.69314718*thatlog2 as natural-log wrapper.',
                 'Upstream strict fastpow(10,float(.2*Color)), adapted-FMA pow with same exponent, old-v3 adaptedpow(10,(8*Color)*.025), adapteddecibels(4*Color), standarddouble amplitude, Colors.5/.75/1.'],
        'source_semantics':'Upstream fastlog is .69314718f*fastlog2. The separate direct-bit formula in the public header is called fasterlog; it is not substituted here. No scalar/SIMD equivalence assumed.',
        'old_work':'V3 already tested adaptedpow amplitude in a cold/history arithmetic grid; V6 conditional bounds compared stdpow/publicdb/sqrtpublicdb and hyperbolic alternatives. Neither establishes the new joint strict-public-node interpretation of the high-Color silent-first fits.',
        'projection':'Only algebraically project existing free-fit theta to A=sqrt(n1/(2*zeta)) and BW=2/log(2)*asinh(zeta*A)*sin(w)/w. Compare scalar-node amplitudes and nominal1.893*publicln2/log(2), without fitting any constants or coefficients.',
        'limits':'A/BW projections assume RBJ structure and do not identify intended targets, update law, literal coefficients, stage arithmetic or proprietary math. Keep n0/n2 departures and cold/baseline fits visible.',
        'no_audio_or_candidate':'No WAV read, fitting, waveform generation, DSP/plugin/native predictor load, source candidate or product edit; only standalone scalar public functions.'})
    sdk=run(['/usr/bin/xcrun','--show-sdk-path'])['stdout'].strip()
    command=['/usr/bin/clang++','-std=c++17','-O3','-ffp-contract=off','-fno-fast-math','-arch','arm64',
             '-isysroot',sdk,'-isystem',sdk+'/usr/include/c++/v1',str(OUT/'nodes.cpp'),'-o',str(OUT/'nodes')]
    dependencies.update({str(path):sha(path) for path in [Path(__file__),OUT/'nodes.cpp',OUT/'DECLARATION.json',header,MEASURED,PUBLIC/'COPYING']+prior})
    dependencies.update({str(path):sha(path) for path in OUT.rglob('*') if path.is_file()})
    dump(OUT/'FROZEN-BEFORE-PROBE.json',{'files':dependencies,'compile_command':command,
        'compiler':run(['/usr/bin/clang++','--version']),'compiler_sha256':sha('/usr/bin/clang++'),
        'not_a_blind_or_unseen_test':True,'before_standalone_scalar_execution':True})
    compiled=run(command)
    observed=run([str(OUT/'nodes')]);nodes=json.loads(observed['stdout'])
    logs=nodes['log_nodes']
    log_predictions={'upstream_strict':1.893*logs['upstream_strict_natural_log_2']/math.log(2),
                     'adapted_FMA':1.893*logs['adapted_FMA_natural_log_2']/math.log(2)}
    rows=[]
    for fit in read(MEASURED)['fits']:
        theta=fit['free_fit']['theta'];fp,zeta=math.exp(theta[0]),math.exp(theta[1]);A=math.sqrt(theta[3]/(2*zeta))
        w=2*math.pi*fp/fit['rate'];bandwidth=2/math.log(2)*math.asinh(zeta*A)*math.sin(w)/w
        amplitude=next(row for row in nodes['colors'] if row['color']==fit['color'])
        rows.append({key:fit[key] for key in ['product','suite','rate','color']}|{
            'conditional_RBJ_amplitude':A,'conditional_gain_db':40*math.log10(A),
            'conditional_standard_sinh_BW':bandwidth,'fitted_n0_minus1':theta[2]-1,'fitted_n2_minus1':theta[4]-1,
            'strict_pow_amplitude_error':amplitude['upstream_strict_pow10']-A,
            'adapted_pow_amplitude_error':amplitude['adapted_FMA_pow10']-A,
            'adapted_db_amplitude_error':amplitude['adapted_db_half_gain']-A,
            'strict_ln2_nominal_BW_error':log_predictions['upstream_strict']-bandwidth,
            'adapted_ln2_nominal_BW_error':log_predictions['adapted_FMA']-bandwidth})
    for path,digest in dependencies.items():assert sha(path)==digest,path
    dump(OUT/'RESULTS.json',{'scope':'Post-hoc scalar nodes and algebraic projection of already frozen fits; no audio or target-law selection.',
        'frozen_before_probe_sha256':sha(OUT/'FROZEN-BEFORE-PROBE.json'),'scalar_nodes':nodes,
        'nominal1p893_effective_standard_BW_from_log_node':log_predictions,'projected_fit_rows':rows,
        'compile':compiled,'scalar_executable_sha256':sha(OUT/'nodes'),'no_constant_coefficient_or_source_fit':True})
    print(json.dumps({'results_sha256':sha(OUT/'RESULTS.json'),'scalar_nodes':nodes,
                      'nominal1p893_effective_standard_BW':log_predictions},indent=2))


if __name__=='__main__':main()
