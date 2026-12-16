#!/usr/bin/env python3
"""Independent read-only audio/hash/scoring audit; never loads or renders DSP."""
import hashlib,json,sys
from pathlib import Path
sys.dont_write_bytecode=True
import numpy as np
from scipy.io import wavfile
OUT=Path(__file__).resolve().parent
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def wave(p,row):
    rate,a=wavfile.read(p)
    assert rate==row['rate'] and a.shape==(row['frames'],2) and a.dtype==np.float32 and np.isfinite(a).all(),str(p)
    return a
def metric(a,b):
    d=a.astype(np.float64)-b.astype(np.float64);v=np.abs(d);different=int(np.count_nonzero(a.view(np.uint32)!=b.view(np.uint32)))
    return {'max_abs_error_fs':float(v.max()),'rmse_fs':float(np.sqrt(np.mean(d*d))),
      'different_words':different,'channel_words':int(a.size),'byte_exact':different==0,
      'passes_1e_minus6':bool(v.max()<=1e-6),
      'maximum_frame_channel':list(map(int,np.unravel_index(v.argmax(),v.shape)))}
def main():
    freeze=read(OUT/'FROZEN-BEFORE-BUILD.json');compiled=read(OUT/'COMPILED-BEFORE-OUTPUT.json')
    original=read(OUT/'RESULTS.json');records=read(OUT/'RECORDS.json')
    for p,h in freeze['files'].items():assert sha(p)==h,p
    assert sha(OUT/'H1.dylib')==compiled['H1_library_sha256']
    assert sha(compiled['H0_reused_library'])==compiled['H0_reused_library_sha256']
    assert sha(OUT/'H1-compile.log')==compiled['log_sha256']
    assert compiled['source_freeze_sha256']==sha(OUT/'FROZEN-BEFORE-BUILD.json')
    receipts={role:read(OUT/('RENDER-'+role+'.json')) for role in ['H0','H1']}
    for role,r in receipts.items():
        assert len(r['records'])==88 and r['source_freeze_sha256']==sha(OUT/'FROZEN-BEFORE-BUILD.json')
        assert r['compiled_lock_sha256']==sha(OUT/'COMPILED-BEFORE-OUTPUT.json')
        assert sha(r['library'])==r['library_sha256']
        for p,h in r['files'].items():assert sha(p)==h,p
    assert receipts['H1']['H0_receipt_sha256']==sha(OUT/'RENDER-H0.json')
    rows=[];goldens=0;goldwords=0;words=0;metric_groups=0;held_groups=0;changed_words=0;maximum_H1_H0=0.
    for row in records:
        a=wave(OUT/'renders/H0'/(row['id']+'.wav'),row)
        b=wave(OUT/'renders/H1'/(row['id']+'.wav'),row)
        reference=wave(row['reference'],row)
        for role,v in [('H0',a),('H1',b)]:
            q=next(r for r in receipts[role]['records'] if r['id']==row['id'])
            assert hashlib.sha256(v.tobytes()).hexdigest()==q['raw_audio_sha256']
        x={'id':row['id'],'cohort':row['cohort'],'family':row['family'],'rate':row['rate'],
           'H0_reference':metric(a,reference),'H1_reference':metric(b,reference),'H1_H0':metric(b,a)}
        metric_groups+=3
        if row.get('golden_H0'):
            assert a.tobytes()==wave(row['golden_H0'],row).tobytes(),row['id'];goldens+=1;goldwords+=a.size
        if row['cohort']=='v9-confirmation':
            lo=row['prefix_frames']+round(1.25*row['rate']);hi=row['prefix_frames']+round(2.25*row['rate'])
            x['held_H1_H0']=metric(b[lo:hi],a[lo:hi]);held_groups+=1
        old,new=x['H0_reference'],x['H1_reference']
        x['regression']={'RMS':new['rmse_fs']>old['rmse_fs'],
          'maximum':new['max_abs_error_fs']>old['max_abs_error_fs'],
          'word_mismatch_count':new['different_words']>old['different_words'],
          'lost_complete_1e_minus6':old['passes_1e_minus6'] and not new['passes_1e_minus6']}
        assert x==next(r for r in original['rows'] if r['id']==row['id']),row['id']
        rows.append(x);words+=a.size;changed_words+=x['H1_H0']['different_words']
        maximum_H1_H0=max(maximum_H1_H0,x['H1_H0']['max_abs_error_fs'])
    cells=[]
    for cohort,rate in sorted({(r['cohort'],r['rate']) for r in rows}):
        cell={'cohort':cohort,'rate':rate,'recordings':sum(r['cohort']==cohort and r['rate']==rate for r in rows)}
        for role in ['H0_reference','H1_reference']:
            cell[role]=float(np.mean([r[role]['rmse_fs'] for r in rows if r['cohort']==cohort and r['rate']==rate]))
        cell['passes_plus_1e_minus8']=cell['H1_reference']<=cell['H0_reference']+1e-8;cells.append(cell)
    hot={str(rate):{role:float(np.mean([r[role]['rmse_fs'] for r in rows if r['family']=='hot-events' and r['rate']==rate]))
      for role in ['H0_reference','H1_reference']} for rate in [48000,96000]}
    target=next(r for r in rows if r['id']=='confirmation/r44100/G4/full.wav')
    gates={'all79_H0_goldens_exact':goldens==79,'all176_outputs_finite':True,
      'ten_static_two_quiet_audit_exact_H0':all(r['H1_H0']['byte_exact'] for r in rows if r['cohort']=='v9-gain-audit' and r['family'] in ['static','quiet-events']),
      'all42_confirmation_held_windows_exact_H0':all(r['held_H1_H0']['byte_exact'] for r in rows if 'held_H1_H0'in r),
      'targeted_startup_max_RMS_strictly_improve':all(target['H1_reference'][k]<target['H0_reference'][k] for k in ['max_abs_error_fs','rmse_fs']),
      'each_hot_rate_mean_RMS_strictly_improves':all(v['H1_reference']<v['H0_reference'] for v in hot.values()),
      'each_cohort_rate_mean_RMS_at_most_H0_plus_1e_minus8':all(c['passes_plus_1e_minus8'] for c in cells),
      'no_individual_maximum_increase_above_1e_minus6':all(r['H1_reference']['max_abs_error_fs']<=r['H0_reference']['max_abs_error_fs']+1e-6 for r in rows),
      'no_lost_complete_1e_minus6_pass':not any(r['regression']['lost_complete_1e_minus6'] for r in rows)}
    summary={role:{'recordings':88,'passes_1e_minus6':sum(r[role]['passes_1e_minus6'] for r in rows),
      'whole_record_exact':sum(r[role]['byte_exact'] for r in rows),
      'mean_recording_RMS_fs':float(np.mean([r[role]['rmse_fs'] for r in rows])),
      'worst_maximum_fs':max(r[role]['max_abs_error_fs'] for r in rows)} for role in ['H0_reference','H1_reference']}
    regressions=[r for r in rows if any(r['regression'].values())]
    assert cells==original['cohort_rate_cells'] and hot==original['hot_means']
    assert gates==original['gates'] and summary==original['summary'] and regressions==original['regressions']
    assert all(gates.values())==original['all_partial_gates_pass']
    result={'status':'INDEPENDENT_RECOMPUTATION_PASS_CANDIDATE_REJECTED',
      'source_freeze_sha256':sha(OUT/'FROZEN-BEFORE-BUILD.json'),'compiled_lock_sha256':sha(OUT/'COMPILED-BEFORE-OUTPUT.json'),
      'results_sha256':sha(OUT/'RESULTS.json'),'frozen_dependencies_unchanged':len(freeze['files']),
      'complete_pairwise_metric_groups':metric_groups,'held_metric_groups':held_groups,'output_files_verified':176,
      'H0goldens_exact':goldens,'H0golden_channel_words':goldwords,'channel_words_per_model':words,
      'H1_H0_changed_words':changed_words,'H1_H0_maximum_fs':maximum_H1_H0,
      'all_complete_held_cell_gate_summary_regression_values_equal_original':True,
      'gates':gates,'summary':summary,'cohort_rate_cells':cells,'hot_means':hot,
      'regression_counts':{k:sum(r['regression'][k] for r in rows) for k in ['RMS','maximum','word_mismatch_count','lost_complete_1e_minus6']},
      'RMS_improvements':sum(r['H1_reference']['rmse_fs']<r['H0_reference']['rmse_fs'] for r in rows),
      'RMS_ties':sum(r['H1_reference']['rmse_fs']==r['H0_reference']['rmse_fs'] for r in rows),
      'regression_record_ids':[r['id'] for r in regressions],
      'maximum_above_plus_1e_minus6_ids':[r['id'] for r in rows if r['H1_reference']['max_abs_error_fs']>r['H0_reference']['max_abs_error_fs']+1e-6],
      'source_or_threshold_changed':False,'no_new_DSP_output_or_test':True}
    text=json.dumps(result,indent=2,allow_nan=False)+'\n'
    with (OUT/'INDEPENDENT-AUDIT.json').open('x') as f:f.write(text)
    print('Independent complete/held/cell/gate/regression/hash auditPASS; trialREJECTED. AuditSHA',sha(OUT/'INDEPENDENT-AUDIT.json'))
if __name__=='__main__':main()

