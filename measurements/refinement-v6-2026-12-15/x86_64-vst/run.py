#!/usr/bin/env python3
"""Frozen Intel VST3 verification; no reference rendering, rebuilding, or fitting."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import numpy as np
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent
PROJECT = OUT.parents[2]
FRESH = OUT.parent / 'unseen-full-plugin'
BUNDLE = PROJECT / 'dist/0.2.6/FATSTACK.vst3'
BINARY = BUNDLE / 'Contents/MacOS/FATSTACK'
HOST = FRESH / 'frozen-host/FatstackRender'
EXPECTED_BINARY = '0a162d987e0995a6db562529514728681937e189944463c2c4b5874569120e24'
EXPECTED_HOST = '245ccd388752bd79bbe64f10119592878f562d112175e264897fb1668b3ab341'

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def dump(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False)+'\n')
def records():
    return [r for r in json.loads((FRESH/'NATIVE-PROVENANCE.json').read_text())['records'] if r['model']=='candidate']
def key(r): return tuple(r[k] for k in ('suite','rate','block','case','probe'))
def arm_path(r):
    return FRESH/'actual-vst/generated-renders'/f'candidate-fresh-{r["suite"]}-{r["rate"]}-b{r["block"]}'/r['case']/r['probe']
def reference_path(r):
    return FRESH/f'reference-{r["suite"]}-{r["rate"]}-b{r["block"]}'/r['case']/r['probe']
def output_path(r):
    return OUT/'generated-renders'/f'candidate-fresh-{r["suite"]}-{r["rate"]}-b{r["block"]}'/r['case']/r['probe']
def jobs():
    return [{'suite':suite,'rate':rate,'block':block,
        'name':f'candidate-fresh-{suite}-{rate}-b{block}',
        'input':str(FRESH/f'input-{rate}'),
        'plan':str(FRESH/f'plan-native-{"odd-" if suite=="odd" else ""}{rate}.json')}
        for rate in (44100,48000,96000) for suite,block in (('main',128),('odd',63),('odd',65))]
def freeze():
    if (OUT/'FROZEN-BEFORE.json').exists(): raise FileExistsError('Already frozen')
    assert sha(BINARY)==EXPECTED_BINARY
    assert sha(HOST)==EXPECTED_HOST
    rr=records(); assert len(rr)==243
    files={}
    def add(p): files[str(p)]=sha(p)
    for p in [Path(__file__),HOST,PROJECT/'dist/0.2.6/SOURCE-SHA256.json',PROJECT/'dist/0.2.6/SHA256.json',
        OUT.parent/'candidate/Fatstack-v026.cpp',FRESH/'FROZEN-BEFORE.json',FRESH/'PREPARED.json',
        FRESH/'NATIVE-PROVENANCE.json',FRESH/'RESULTS.json',FRESH/'actual-vst/PROOF.json',
        FRESH/'actual-vst/RENDER-PROVENANCE.json',FRESH/'actual-vst/FROZEN-BEFORE.json',
        FRESH/'actual-vst/FINAL-HASH-AUDIT.json']:
        add(p)
    for p in sorted(BUNDLE.rglob('*')):
        if p.is_file(): add(p)
    for r in rr:
        for p in [FRESH/r['input'],FRESH/r['file'],arm_path(r),reference_path(r)]: add(p)
        assert sha(FRESH/r['file'])==r['sha256']
    for j in jobs(): add(Path(j['plan']))
    commands=[['/usr/bin/uname','-m'],['/usr/bin/arch','-x86_64','/usr/bin/uname','-m'],
        ['/usr/bin/lipo','-archs',str(HOST)],['/usr/bin/lipo','-archs',str(BINARY)],
        ['/usr/bin/file',str(HOST),str(BINARY)]]
    metadata=[]
    for command in commands:
        r=subprocess.run(command,capture_output=True,text=True)
        metadata.append({'command':command,'returncode':r.returncode,'stdout':r.stdout,'stderr':r.stderr})
        assert r.returncode==0
    assert metadata[1]['stdout'].strip()=='x86_64'
    dump(OUT/'FROZEN-BEFORE.json',{'scope':'Only the existing candidate fresh243, Intel slice of frozen universal host and v0.2.6 VST3. No new reference, input, plan, model, fitting, build, or artifact edits.',
        'candidate_binary_sha256':EXPECTED_BINARY,'host_sha256':EXPECTED_HOST,
        'architecture':metadata,'files':files,'jobs':jobs(),'recordings':243})
    print('Frozen Intel verification dependencies:',len(files),flush=True)
def check():
    pin=json.loads((OUT/'FROZEN-BEFORE.json').read_text())
    for p,digest in pin['files'].items(): assert sha(p)==digest,p
    return pin
def render():
    pin=check()
    # Pre-create shared parents, job destinations, and case directories serially.
    for r in records(): output_path(r).parent.mkdir(parents=True,exist_ok=True)
    for j in pin['jobs']:
        assert not (OUT/'generated-renders'/j['name']/'manifest.json').exists()
    def one(j):
        command=['/usr/bin/arch','-x86_64',str(HOST),'--plugin',str(BUNDLE),'--input',j['input'],
            '--output',str(OUT/'generated-renders'/j['name']),'--plan',j['plan'],
            '--sample-rate',str(j['rate']),'--block-size',str(j['block'])]
        log=OUT/(j['name']+'.log')
        with log.open('w') as stream:
            run=subprocess.run(command,stdout=stream,stderr=subprocess.STDOUT)
        return {**j,'command':command,'returncode':run.returncode,'log_sha256':sha(log),
            'outputs':{str(p.relative_to(OUT)):sha(p) for p in sorted((OUT/'generated-renders'/j['name']).rglob('*')) if p.is_file()}}
    with ThreadPoolExecutor(max_workers=3) as pool: runs=list(pool.map(one,pin['jobs']))
    check()
    dump(OUT/'RENDER-PROVENANCE.json',{'frozen_before_sha256':sha(OUT/'FROZEN-BEFORE.json'),'runs':runs})
    print('Intel jobs completed:',len(runs),'failures:',sum(r['returncode']!=0 for r in runs),flush=True)
def pair(a,b):
    diff=a.astype(np.float64)-b.astype(np.float64)
    equal=a.view(np.uint32)==b.view(np.uint32)
    return {'max_abs_error':float(np.max(np.abs(diff))),'rmse':float(np.sqrt(np.mean(diff*diff))),
        'equal_raw_samples':int(np.count_nonzero(equal)),'total_raw_samples':int(a.size),
        'audio_bytes_equal':a.tobytes()==b.tobytes()}
def metrics(a,b):
    diff=a.astype(np.float64)-b.astype(np.float64)
    maximum=float(np.max(np.abs(diff)));rms=float(np.sqrt(np.mean(diff*diff)))
    ref=float(np.sqrt(np.mean(b.astype(np.float64)**2)))
    return {'max_abs_error':maximum,'rmse':rms,'relative_rms_db':float(20*np.log10(max(rms,1e-20)/max(ref,1e-20))),
        'passes_1e_minus6':maximum<=1e-6,'samples_over_tolerance':int(np.count_nonzero(np.abs(diff)>1e-6))}
def verify():
    pin=check();provenance=json.loads((OUT/'RENDER-PROVENANCE.json').read_text())
    assert provenance['frozen_before_sha256']==sha(OUT/'FROZEN-BEFORE.json')
    assert all(r['returncode']==0 for r in provenance['runs'])
    for run in provenance['runs']:
        for p,digest in run['outputs'].items(): assert sha(OUT/p)==digest,p
    expected={key(r):r['candidate'] for r in json.loads((FRESH/'RESULTS.json').read_text())['rows']}
    rows=[]
    for r in records():
        paths={'intel':output_path(r),'native':FRESH/r['file'],'arm_actual':arm_path(r),'reference':reference_path(r)}
        audios={};hashes={}
        for label,path in paths.items():
            rate,a=wavfile.read(path)
            assert rate==r['rate'] and a.dtype==np.float32 and a.ndim==2 and a.shape[1]==2 and np.isfinite(a).all(),str(path)
            audios[label]=a
            hashes[label]={'path':str(path),'wav_sha256':sha(path),'audio_sha256':hashlib.sha256(a.tobytes()).hexdigest()}
        assert len({a.shape for a in audios.values()})==1
        assert hashes['native']['audio_sha256']==r['audio_sha256']
        m=metrics(audios['intel'],audios['reference']);em=expected.get(key(r))
        rows.append({**{k:r[k] for k in ('suite','rate','block','case','probe','role')},'frames':len(audios['intel']),
            'hashes':hashes,'intel_vs_native':pair(audios['intel'],audios['native']),
            'intel_vs_arm_actual':pair(audios['intel'],audios['arm_actual']),
            'intel_reference_metrics':m,'frozen_candidate_reference_metrics':em,
            'reference_metrics_equal':None if em is None else m==em,
            'reference_max_error_delta':None if em is None else m['max_abs_error']-em['max_abs_error'],
            'reference_rms_error_delta':None if em is None else m['rmse']-em['rmse']})
    assert len(rows)==243
    summary={'recordings':len(rows),'audio_recordings':sum(r['role']=='audio' for r in rows),'silence_controls':sum(r['role']=='silence' for r in rows)}
    for comparison in ('intel_vs_native','intel_vs_arm_actual'):
        summary[comparison]={'bitwise_equal_recordings':sum(r[comparison]['audio_bytes_equal'] for r in rows),
            'total_raw_samples':sum(r[comparison]['total_raw_samples'] for r in rows),
            'equal_raw_samples':sum(r[comparison]['equal_raw_samples'] for r in rows),
            'max_abs_error':max(r[comparison]['max_abs_error'] for r in rows),
            'mean_recording_rmse':float(np.mean([r[comparison]['rmse'] for r in rows]))}
    summary['reference_metric_equal_audio_recordings']=sum(r['reference_metrics_equal'] is True for r in rows)
    summary['reference_max_abs_error_delta']=max(abs(r['reference_max_error_delta']) for r in rows if r['reference_max_error_delta'] is not None)
    summary['reference_max_rmse_delta']=max(abs(r['reference_rms_error_delta']) for r in rows if r['reference_rms_error_delta'] is not None)
    dump(OUT/'RESULTS.json',{'frozen_before_sha256':sha(OUT/'FROZEN-BEFORE.json'),'summary':summary,'records':rows,
        'limitation':'Architecture agreement does not establish equality to Sausage Fattener. Full unaligned/unscaled raw recordings, including startup, are compared. All discrepancies are retained.'})
    with (OUT/'RESULTS.csv').open('w',newline='') as stream:
        names=['suite','rate','block','case','probe','role','frames','intel_audio_sha256','native_audio_sha256','arm_actual_audio_sha256',
            'native_bitwise_equal','native_max_abs_error','native_rmse','arm_bitwise_equal','arm_max_abs_error','arm_rmse',
            'reference_max_abs_error','reference_rmse','reference_metrics_equal']
        w=csv.DictWriter(stream,fieldnames=names);w.writeheader()
        for r in rows:
            w.writerow({**{k:r[k] for k in names[:7]},**{f'{l}_audio_sha256':r['hashes'][l]['audio_sha256'] for l in ('intel','native','arm_actual')},
                **{f'{label}_{k}':r[comparison][v] for label,comparison in [('native','intel_vs_native'),('arm','intel_vs_arm_actual')] for k,v in [('bitwise_equal','audio_bytes_equal'),('max_abs_error','max_abs_error'),('rmse','rmse')]},
                'reference_max_abs_error':r['intel_reference_metrics']['max_abs_error'],'reference_rmse':r['intel_reference_metrics']['rmse'],
                'reference_metrics_equal':r['reference_metrics_equal']})
    check()
    outputs={str(p.relative_to(OUT)):sha(p) for p in sorted(OUT.rglob('*')) if p.is_file() and p.name!='FINAL-HASH-AUDIT.json'}
    dump(OUT/'FINAL-HASH-AUDIT.json',{'all_frozen_dependencies_unchanged':True,'frozen_dependency_count':len(pin['files']),
        'frozen_before_sha256':sha(OUT/'FROZEN-BEFORE.json'),'outputs':outputs})
    print(json.dumps(summary,indent=2),flush=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('stage',choices=('freeze','render','verify'))
    globals()[parser.parse_args().stage]()
