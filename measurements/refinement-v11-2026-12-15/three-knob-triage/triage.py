#!/usr/bin/env python3
"""Read-only existing-data triage. No model/plugin/host load or holdout tuning."""
import argparse, hashlib, json, math, sys
from pathlib import Path
sys.dont_write_bytecode=True
import numpy as np
from scipy.io import wavfile
OUT=Path(__file__).resolve().parent
DATA=Path('/Users/cnolet/Documents/New project 2/FATSTACK-three-knob-benchmark-20261215-01a27bbe')
SOURCE=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK/plugins/Fatstack/src/Fatstack.cpp')
SELECTED=['grid_F4_C1_G4','grid_F4_C1_G3','grid_F4_C0_G4','grid_F4_C2_G4',
          'grid_F0_C1_G4','grid_F2_C1_G4','grid_F4_C1_G2','grid_F0_C0_G2',
          'automation_jumps','automation_extremes_return','automation_interaction_loop']
AUTOMATION=SELECTED[-3:]
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def read(p):return json.loads(Path(p).read_text())
def dump(p,x):
    with Path(p).open('x') as f:f.write(json.dumps(x,indent=2,allow_nan=False)+'\n')
def verify(files):
    for p,h in files.items():assert sha(p)==h,p
def selected_jobs():
    # Filter names/families before any result calculations. Holdout rows are never analyzed.
    result=[]
    for j in read(DATA/'JOBS.json'):
        allowed=SELECTED if j['kind']=='main' else AUTOMATION if j['kind']=='odd-block' else []
        cases=[c for c in j['cases'] if c['family'] in ['grid','automation'] and c['name'] in allowed]
        if cases:result.append(({k:v for k,v in j.items() if k!='cases'},cases))
    return result
def wavpath(role,job,case):return DATA/'renders'/role/job['key']/case/'probe.wav'
def freeze():
    assert not (OUT/'FROZEN-BEFORE.json').exists() and not (OUT/'RESULTS.json').exists()
    protocol={'purpose':'Coarse causal localization from retained grid/automation only; not DSP fitting or proof of mechanism.',
      'benchmark_commit_as_handed_off':'bd746486e69636740600146e968adc0b4ec8069c',
      'training_selection':'All existing grid/automation main scores; no offgrid holdout row or WAV is used in calculations.',
      'fixed_raw_cases':SELECTED,'raw_contexts':'All3rates×2histories main; three selected automation cases also at block63.',
      'all_primary_scores_preserved':'Existing complete raw primary metrics remain primary; new time partitions are diagnostics only.',
      'cohort_summaries':['family/rate/history','gridFatness','gridColor','gridGain','gridF0_vspositive','gridC0_vspositive'],
      'raw_partition_live_seconds':[['startup',0,.1],['quiet_sweep_after_startup',.1,1.5],
        ['level_steps',1.5,2.5],['right_key',2.5,3.25],['key_gap',3.25,3.4],['left_key',3.4,4.15],
        ['pre_hot_gap',4.15,4.3],['hot_fullband',4.3,5.45],['release_and_tail',5.45,6.5]],
      'raw_diagnostics':['Complete scores reproduced','nonoverlapping partition errorenergy shares/max/RMS',
        'first/last/number errors>1e-6,1e-3,.01,.1,.5FS','first100ms and later score separately',
        'peak liveframe/input/output/currentrequestedcontrols/nearestprecedingevent','nineframe neighborhood',
        'output abs>=.98FS counts as saturationproximity diagnostic, not clippingproof',
        'withinproduct immediate/delayed suffix intervention','withinproduct block128/63 whole comparisons'],
      'rules':['No audio alignment/scaling/normalization/output fit or omitted startup/tails.',
        'No new model/source/audio/host/plugin/Git/device work.','No bound/level/event retuning based onholdout.',
        'Read/report all public control and manifest context; do not infer proprietary internalstate from waveform alone.',
        'Freeze script/protocol/source/retained data before any derived computations.'],
      'exposure_note':'Parent supplied existing REPORT/PROTOCOL and largestfailures. Their published holdout aggregates/selectedrow text were visible; no holdout values enter thisscript analysis or candidate selection.'}
    dump(OUT/'PROTOCOL.json',protocol)
    files={str(Path(__file__)):sha(__file__),str(OUT/'PROTOCOL.json'):sha(OUT/'PROTOCOL.json'),str(SOURCE):sha(SOURCE)}
    for name in ['REPORT.md','PROTOCOL.json','RESULTS.json','JOBS.json','FROZEN-BEFORE.json','OUTPUT-HASHES.json',
                 'benchmark.py','audit_scores.py','SCORE-AUDIT.json','PLAN-INPUT-AUDIT.json',
                 'fatstack-description.json','reference-description.json','CLOSEOUT.json']:
        files[str(DATA/name)]=sha(DATA/name)
    original=read(DATA/'FROZEN-BEFORE.json');verify(original['files'])
    for bundle in original['bundles'].values():verify(bundle);files.update(bundle)
    files[original['host']]=sha(original['host'])
    output_hashes=read(DATA/'OUTPUT-HASHES.json');selected=[]
    for job,cases in selected_jobs():
        for role in ['fatstack','reference']:
            plan=DATA/'plans'/(job['key']+'-'+role+'.json');files[str(plan)]=sha(plan)
        inp=Path(job['inputs'])/'probe.wav';files[str(inp)]=sha(inp)
        for case in cases:
            assert case['family'] in ['grid','automation'] and not case['name'].startswith('holdout')
            for role in ['fatstack','reference']:
                wav=wavpath(role,job,case['name']);assert sha(wav)==output_hashes[str(wav)]
                files[str(wav)]=output_hashes[str(wav)]
                meta=wav.parent/'manifest.json';files[str(meta)]=sha(meta)
            selected.append({'job':job['key'],'case':case['name'],'kind':job['kind'],'rate':job['rate'],'history':job['history']})
    dump(OUT/'FROZEN-BEFORE.json',{'status':'FROZEN_BEFORE_DERIVED_CALCULATIONS_EXISTING_DATA_ONLY',
      'files':files,'selected_raw_pairs':selected,'holdout_WAVs_selected':0,
      'no_new_DSP_or_reference_outputs':True,'no_models_or_Git_actions':True})
    print('FreezeSHA',sha(OUT/'FROZEN-BEFORE.json'),'pins',len(files),'rawpairs',len(selected))
def load(path,job):
    rate,x=wavfile.read(path)
    assert rate==job['rate'] and x.dtype==np.float32 and x.shape==(job['frames'],2) and np.isfinite(x).all()
    return x
def metric(a,b):
    d=a.astype(np.float64)-b.astype(np.float64);sse=float(np.sum(d*d));v=np.abs(d)
    rr=float(np.sqrt(np.mean(b.astype(np.float64)**2)));rms=math.sqrt(sse/a.size)
    return {'peak_FS':float(v.max()),'rms_FS':rms,'reference_rms_FS':rr,
      'relative_rms_db':20*math.log10(rms/rr) if rms and rr else None,'error_energy':sse,
      'words':int(a.size),'equal_words':int(np.count_nonzero(a.view(np.uint32)==b.view(np.uint32))),
      'peak_at_frame_channel':list(map(int,np.unravel_index(np.argmax(v),v.shape)))}
def summarize(rows):
    if not rows:return {'records':0}
    return {'records':len(rows),'peak_passes':sum(r['metrics']['peak_pass'] for r in rows),
      'mean_record_RMS_FS':float(np.mean([r['metrics']['rms_FS'] for r in rows])),
      'median_record_RMS_FS':float(np.median([r['metrics']['rms_FS'] for r in rows])),
      'worst_peak_FS':max(r['metrics']['peak_FS'] for r in rows),
      'cases_peak_gt_point001':sum(r['metrics']['peak_FS']>1e-3 for r in rows),
      'cases_peak_gt_point01':sum(r['metrics']['peak_FS']>.01 for r in rows),
      'cases_peak_gt_point1':sum(r['metrics']['peak_FS']>.1 for r in rows)}
def analyze():
    f=read(OUT/'FROZEN-BEFORE.json');verify(f['files']);assert not(OUT/'RESULTS.json').exists()
    prior=read(DATA/'RESULTS.json')
    rows=[r for r in prior['records'] if r['family'] in ['grid','automation']]
    assert all(not r['case'].startswith('holdout') for r in rows)
    primary=[r for r in rows if r['kind']=='main']
    cohorts={}
    for family in ['grid','automation']:
        for rate in [44100,48000,96000]:
            for hist in ['immediate','delayed']:
                cohort=[r for r in primary if r['family']==family and r['rate']==rate and r['history']==hist]
                cohorts[f'{family}/r{rate}/{hist}']=summarize(cohort)
    grid=[r for r in primary if r['family']=='grid']
    slices={}
    for axis,label in enumerate(['Fatness','Color','Gain']):
        for level in [0.,.25,.5,.75,1.]:
            slices[f'{label}={level}']=summarize([r for r in grid if r['initial'][axis]==level])
    for axis,label in [(0,'Fatness'),(1,'Color')]:
        for cond,name in [(lambda x:x==0.,'zero'),(lambda x:x>0.,'positive')]:
            slices[label+'_'+name]=summarize([r for r in grid if cond(r['initial'][axis])])
    phase_cohorts={}
    phase_names=list(primary[0]['phases'])
    for family in ['grid','automation']:
        for name in phase_names:
            cohort=[r for r in primary if r['family']==family]
            phase_cohorts[family+'/'+name]={'records':len(cohort),
              'mean_RMS_FS':float(np.mean([r['phases'][name]['rms_FS'] for r in cohort])),
              'worst_peak_FS':max(r['phases'][name]['peak_FS'] for r in cohort),
              'cases_peak_gt_point01':sum(r['phases'][name]['peak_FS']>.01 for r in cohort)}
    raw=[];arrays={};metadata=[]
    for job,cases in selected_jobs():
        rate,prefix=job['rate'],job['prefix'];inp=load(Path(job['inputs'])/'probe.wav',job)
        for case in cases:
            name=case['name'];a=load(wavpath('fatstack',job,name),job);b=load(wavpath('reference',job,name),job)
            arrays[job['key'],name]=(a,b,job,case)
            whole=metric(a,b);record=next(r for r in rows if r['key']==job['key'] and r['case']==name)
            assert whole['peak_FS']==record['metrics']['peak_FS']
            assert math.isclose(whole['rms_FS'],record['metrics']['rms_FS'],rel_tol=1e-12,abs_tol=1e-18)
            for role in ['fatstack','reference']:
                path=wavpath(role,job,name).parent/'manifest.json';meta=read(path)
                plan=read(DATA/'plans'/(job['key']+'-'+role+'.json'))
                expected=next(c for c in plan['cases'] if c['name']==name)
                assert meta['sample_rate']==rate and meta['buffer_size']==job['block'] and meta['warmup_cycles']==0
                assert meta['latency_compensation'] is False
                assert set(meta['normalized_parameters'])==set(expected['parameters'])
                assert all(np.float32(meta['normalized_parameters'][k]).tobytes()==np.float32(v).tobytes() for k,v in expected['parameters'].items())
                assert len(meta['automation_events'])==len(expected['events'])
                for got,want in zip(meta['automation_events'],expected['events']):
                    assert got['frame']==want['frame'] and set(got['parameters'])==set(want['parameters'])
                    assert all(np.float32(got['parameters'][k]).tobytes()==np.float32(v).tobytes() for k,v in want['parameters'].items())
                metadata.append({'job':job['key'],'case':name,'role':role,'path':str(path),'sha256':sha(path),
                  'plugin_name':meta['plugin_name'],'plugin_version':meta['plugin_version'],'host':meta['host'],
                  'normalized_parameters':meta['normalized_parameters'],'actual_parameters':meta['actual_parameters'],
                  'automation_events':meta['automation_events'],'metadata_verified':True})
            windows=[('prefix',0,prefix)] if prefix else []
            for label,lo,hi in read(OUT/'PROTOCOL.json')['raw_partition_live_seconds']:
                windows.append((label,prefix+round(lo*rate),prefix+round(hi*rate)))
            partition=[]
            for label,lo,hi in windows:
                if hi<=lo:continue
                m=metric(a[lo:hi],b[lo:hi]);m.update(name=label,frames=[lo,hi],
                  error_energy_fraction=m['error_energy']/whole['error_energy'] if whole['error_energy'] else 0.)
                partition.append(m)
            assert sum(x['words'] for x in partition)==a.size
            energy=sum(x['error_energy'] for x in partition)
            assert math.isclose(energy,whole['error_energy'],rel_tol=1e-12,abs_tol=1e-25)
            v=np.max(np.abs(a.astype(np.float64)-b.astype(np.float64)),axis=1);timing=[]
            for threshold in [1e-6,1e-3,.01,.1,.5]:
                indices=np.flatnonzero(v>threshold)
                timing.append({'threshold_FS':threshold,'frames_above':len(indices),
                  'first_live_frame':int(indices[0]-prefix) if len(indices) else None,
                  'last_live_frame':int(indices[-1]-prefix) if len(indices) else None})
            frame,channel=whole['peak_at_frame_channel'];events=[e for e in case['events'] if e['frame']<=frame]
            preceding=events[-1] if events else None
            current=preceding['values'] if preceding else case['initial']
            peak={'frame':frame,'live_frame':frame-prefix,'live_seconds':(frame-prefix)/rate,'channel':channel,
              'input_stereo':inp[frame].tolist(),'fatstack_stereo':a[frame].tolist(),'reference_stereo':b[frame].tolist(),
              'current_requested_normalized_F_C_G':current,'preceding_event':preceding,
              'frames_after_preceding_event':frame-preceding['frame'] if preceding else None,
              'neighbors':[{'live_frame':n-prefix,'input':inp[n].tolist(),'fatstack':a[n].tolist(),'reference':b[n].tolist()}
                for n in range(max(0,frame-4),min(len(a),frame+5))]}
            raw.append({'job':job['key'],'case':name,'rate':rate,'history':job['history'],'block':job['block'],
              'initial':case['initial'],'whole':whole,'partition':partition,'threshold_timing':timing,'peak':peak,
              'abs_output_atleast_point98_words':{'fatstack':int(np.count_nonzero(np.abs(a)>=.98)),
                                                 'reference':int(np.count_nonzero(np.abs(b)>=.98))},
              'after_first100ms':metric(a[prefix+round(.1*rate):],b[prefix+round(.1*rate):])})
    history=[];block=[]
    for rate in [44100,48000,96000]:
        for case in SELECTED:
            ki,kd=f'main-r{rate}-immediate',f'main-r{rate}-delayed'
            a0,b0,j0,c0=arrays[ki,case];ad,bd,jd,cd=arrays[kd,case]
            assert ad[jd['prefix']:].shape==a0.shape
            history.append({'rate':rate,'case':case,'planned_live_suffix_intervention':True,
              'fatstack':metric(ad[jd['prefix']:],a0),'reference':metric(bd[jd['prefix']:],b0)})
        for hist in ['immediate','delayed']:
            for case in AUTOMATION:
                a,b,j,c=arrays[f'main-r{rate}-{hist}',case]
                aa,bb,jj,cc=arrays[f'odd-block-r{rate}-{hist}',case]
                block.append({'rate':rate,'history':hist,'case':case,'fatstack':metric(aa,a),'reference':metric(bb,b)})
    result={'freeze_sha256':sha(OUT/'FROZEN-BEFORE.json'),'holdout_rows_used':0,'holdout_WAVs_opened':0,
      'main_grid_and_automation_rows':len(primary),'all_cohorts':cohorts,'control_slices':slices,
      'existing_phase_aggregates':phase_cohorts,'raw_selected':raw,'metadata':metadata,
      'within_product_history_interventions':history,'within_product_block_comparisons':block,
      'top20_grid_or_automation_existing_primary':sorted(primary,key=lambda r:r['metrics']['peak_FS'],reverse=True)[:20],
      'limits':'Descriptive localization only. No model rerun/tuning/internalstate inference; allrecorded main scores and prefix/tails retained.'}
    verify(f['files']);dump(OUT/'RESULTS.json',result)
    print(json.dumps({'raw_pairs_recomputed':len(raw),'main_grid_automation_rows':len(primary),
      'holdout_used':0,'all_selected_full_metrics_reproduce':True}))
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['freeze','analyze']);a=parser.parse_args()
    freeze() if a.stage=='freeze' else analyze()
