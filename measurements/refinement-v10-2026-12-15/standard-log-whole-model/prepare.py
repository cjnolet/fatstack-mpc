#!/usr/bin/env python3
"""Prepare one general whole-model hypothesis; no build/library load/audio."""
import ast,difflib,hashlib,json,shutil,sys
from pathlib import Path
sys.dont_write_bytecode=True
import numpy as np
from scipy.io import wavfile
OUT=Path(__file__).resolve().parent;V10=OUT.parent;BASE=OUT.parents[2]
RAW_SHA='094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def dump(p,x):
    data=json.dumps(x,indent=2,allow_nan=False)+'\n'
    with Path(p).open('x') as f:f.write(data)
def inventory(p):return {str(q):sha(q) for q in sorted(Path(p).rglob('*')) if q.is_file()}
def main():
    assert not (OUT/'RECORDS.json').exists() and not (OUT/'renders').exists()
    assert not (OUT/'ROOT-GO.json').exists()
    detector=V10/'detector-input-boundary';post=V10/'f0-key-post-warm'
    rows=[]
    for r in read(detector/'RECORDS.json'):
        row=dict(r);row.pop('golden_H2',None)
        row['golden_H0']=str(detector/'renders/H0'/(r['id']+'.wav'))
        row['golden_provenance']='Frozen detector study H0 raw209/H2; source,bridge,compile andoutput locks pinned. Detector-H1 is never a baseline.'
        rows.append(row)
    review=read(V10/'dynamics-planning/REVIEW.json')
    for r in review['color_static_controls']:
        rate,a=wavfile.read(r['input']);assert rate==r['rate'] and a.dtype==np.float32 and a.ndim==2 and a.shape[1]==2 and np.isfinite(a).all()
        rows.append({'id':'color/'+r['id'],'cohort':'color-legacy','original_cohort':r['cohort'],
          'family':'Color-static-control','rate':r['rate'],'block':r['block'],'frames':len(a),
          'case':r['case'],'input':r['input'],'reference':r['reference'],
          'golden_H0':None,'golden_provenance':'No raw209/H2 H0golden; new H0 output onlyafterGO.'})
    for j in read(post/'JOBS.json')['jobs']:
        for probe in j['probes']:
            key=j['name']+'/F0_C0/'+probe
            rows.append({'id':'postwarm/'+key,'cohort':'postwarm-identification','family':'F0-C0-pulse',
              'rate':j['rate'],'block':j['block'],'frames':j['frames'],'case':j['own_case'],
              'input':str(Path(j['input'])/probe),'reference':str(post/'renders/reference'/key),
              'golden_H0':str(V10/'f0-key-identification/renders/native-h2'/key),
              'golden_provenance':'Original locked raw209/H2 native audio; postwarmactualH2 verified allcompletewords exact. Originalcoldguardfailure retained.',
              'phase_windows':j['phase_windows'],'prefix_frames':j['prefix_frames']})
    assert len(rows)==88 and len({r['id'] for r in rows})==88
    assert sum(r['golden_H0'] is not None for r in rows)==79
    for r in rows:
        for key in ['input','reference','golden_H0']:
            if r.get(key):
                p=Path(r[key]);rate,a=wavfile.read(p)
                assert rate==r['rate'] and a.shape==(r['frames'],2) and a.dtype==np.float32 and np.isfinite(a).all(),(r['id'],key)
                r[key+'_sha256']=sha(p)
    dump(OUT/'RECORDS.json',rows)
    seed=BASE/'measurements/refinement-v9-2026-12-15/gain-parameter-candidate/native209-build'
    for role in ['H0','H1']:
        dst=OUT/'sources'/role;dst.mkdir(parents=True)
        for n in ['model.cpp','bridge.cpp','FastApproxMath.h','FloatGainMapping.h','LICENSE']:shutil.copy2(seed/n,dst/n)
        shutil.copytree(seed/'framework',dst/'framework')
    h0=(OUT/'sources/H0/model.cpp').read_text();assert sha(OUT/'sources/H0/model.cpp')==RAW_SHA
    old='fatstackMath::pow(static_cast<float>(std::min(ratio,double(std::numeric_limits<float>::max()))),-.9f)'
    new='fatstackMath::exp2(-.9f*std::log2(static_cast<float>(std::min(ratio,double(std::numeric_limits<float>::max())))))'
    assert h0.count(old)==1 and h0.count('info.version = 209;')==1
    h1=h0.replace(old,new).replace('info.version = 209;','info.version = 210;')
    (OUT/'sources/H1/model.cpp').write_text(h1)
    (OUT/'H1.patch').write_text(''.join(difflib.unified_diff(h0.splitlines(True),h1.splitlines(True),fromfile='raw209/H0',tofile='private-standard-log/H1')))
    for n in ['FastApproxMath.h','FloatGainMapping.h','bridge.cpp']:
        assert sha(OUT/'sources/H0'/n)==sha(OUT/'sources/H1'/n)
    mathdir=V10/'power-standard-log'
    names=['REPORT.md','RESULTS.json','FROZEN-BEFORE-BUILD.json','scalar.cpp','FastApproxMath.h',
           'DISTANCE-DIAGNOSTIC-REPORT.md','DISTANCE-DIAGNOSTIC.json','DISTANCE-DIAGNOSTIC-DECLARATION.json',
           'DISTANCE-DIAGNOSTIC-AUDIT.json','RATIO-EVALUATIONS.json']
    math_provenance={str(mathdir/n):sha(mathdir/n) for n in names}
    dump(OUT/'MATH-PROVENANCE.json',{'hypothesis':'ExactscalarH1 floatstdlog2 thenunchangedpublicexp2,appliedgenerallyonlytocompressorreduction.',
      'files':math_provenance,'selection_evidence_not_validation':True,
      'original_near_full_closure':'FAIL:74/1631originalfailuresclose,1557remain;2441to2515of4072compatible.',
      'post_primary_distance':'H1RMS2.945001299933144e-5to1.745947565766655e-5dimensionlessRdistance;1428improve/55regress/2589tie. NotaudioFS.',
      'standard_log_not_proven_reference_implementation':True})
    baseline=seed/'render.dylib'
    assert sha(baseline)=='4af1d673e8f003e7adc243eaef0119b3a8123c9a8f79d1cddf5a3a109bab02fc'
    provenance=[detector/n for n in ['FROZEN-BEFORE.json','COMPILED-BEFORE-AUDIO.json','OUTPUTS-FROZEN.json','RESULTS.json']]
    provenance += [post/n for n in ['FROZEN-BEFORE.json','REUSED-NATIVE-CONTROLS.json','RENDER-h2-arm64.json','RENDER-reference.json','OUTPUTS-FROZEN.json','RESULTS.json']]
    provenance += [V10/'f0-key-identification'/n for n in ['FROZEN-BEFORE.json','NATIVE-PREDICTIONS-FROZEN.json','NATIVE-FAILURE.json']]
    provenance += [V10/'dynamics-planning/REVIEW.json',BASE/'measurements/refinement-v9-2026-12-15/gain-parameter-candidate/ARTIFACT-LOCK.json',
      BASE/'measurements/refinement-v9-2026-12-15/gain-parameter-candidate/SOURCE-FROZEN-BEFORE-BUILD.json']
    dump(OUT/'ARTIFACT-BINDINGS.json',{'H0_library':str(baseline),'H0_library_sha256':sha(baseline),
      'raw_source_sha256':RAW_SHA,'H0_source_bridge_helper_framework':inventory(OUT/'sources/H0'),
      'H1_source_sha256':sha(OUT/'sources/H1/model.cpp'),'provenance_files':{str(q):sha(q) for q in provenance},
      'baseline_native_goldens':79,'new_H0_color_controls':9,'no_VST3_or_reference_build_or_render':True})
    for q in OUT.glob('*.py'):ast.parse(q.read_text(),filename=str(q))
    dump(OUT/'PREPARATION-REPORT.json',{'status':'88ROWS_PREPARED_NO_COMPILE_LOAD_OR_OUTPUT',
      'records':88,'reused_H0_native_goldens':79,'new_Color_H0_afterGO':9,'all_inputs_references_goldens_hash_shape_finite_verified':True,
      'only_source_deltas':['provisionalprivateversion209to210','compressorreductionlogarithmpublicfastlog2tofloatstdlog2'],
      'FastApproxMath_Gain_helper_detector_envelope_audio_constants_unchanged':True,'scripts_AST_parse':True})
    print('Prepared88rows,79goldens,onegeneralprivateH1source. Nocompile/load/output.')
if __name__=='__main__':main()

