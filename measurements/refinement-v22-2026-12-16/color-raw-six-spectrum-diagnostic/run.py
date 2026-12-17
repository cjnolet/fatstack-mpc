#!/usr/bin/env python3
"""Root-gated existing-data diagnostic; fixed libraries, no build or acceptance."""
from pathlib import Path
import argparse,traceback
import prepare as p
OUT=p.OUT

def receipt_fields():return dict(source_lock_sha256=p.sha(OUT/'SOURCE-LOCK.json'),source_freeze_sha256=p.sha(OUT/'FROZEN-BEFORE.json'),diagnostic_only=True,prior_strict_six_screen_pass=False,acceptance_or_promotion_authorized=False)
def numeric_pass(metric):return metric['peak_pass']and(metric['rms_FS']==0 or(metric['reference_rms_FS']>0 and metric['rms_FS']/metric['reference_rms_FS']<=1e-5))
def render(role):
    receipt=p.compiled(role);p.verify(p.read(OUT/'DATA-PINS.json')['files'])
    assert not(OUT/'renders'/role).exists()
    import shared_metrics as m
    library,function=m.api(receipt['library']);results=[];files={};item=None
    try:
        for number,item in enumerate(p.rows()):
            row=item['record'];samples=m.load(row['input'],row);reference=m.load(row['reference'],row);cache=m.load(item['accepted_H2_cache']['path'],row)
            result=m.render(function,row,samples,failure_dir=OUT/'renders'/('failed-'+role),stage='bookkeeping-parity'if role=='baseline'else'candidate930')
            output=Path(item['outputs'][role]);m.save(output,row,result);files[str(output)]=p.sha(output)
            score=m.score(result,reference,row);old=item['accepted_H2_score']
            entry=dict(key=row['key'],rate=row['rate'],history=row['history'],color=row['color'],level=row['level'],kind=row['kind'],output=str(output),sha256=p.sha(output),raw_audio_sha256=m.rawsha(result),
                before=old,after=score,full_words_exact_H2_cache=result.tobytes()==cache.tobytes(),original_score_exact=score==old,
                strict_full_peak_regression=score['all']['peak_FS']>old['all']['peak_FS'],strict_full_RMS_regression=score['all']['rms_FS']>old['all']['rms_FS'],
                old_exact_lost=old['all']['bitwise_exact']and not score['all']['bitwise_exact'],old_numeric_pass_lost=numeric_pass(old['all'])and not numeric_pass(score['all']),
                regressions_are_retained_diagnostics_not_a_new_acceptance_gate=True)
            results.append(entry)
            if(number+1)%6==0:print(role,number+1,'/',p.COUNT,flush=True)
        assert len(results)==p.COUNT
        p.verify(p.read(OUT/'DATA-PINS.json')['files']);p.compiled(role)
        value=dict(**receipt_fields(),records=p.COUNT,rows=results,files=files,compiled_receipt_sha256=p.sha(p.read(OUT/'REFERENCES.json')['compiled'][role]['compile_receipt']['path']))
        if role=='baseline':
            value.update(all84_full_words_exact_current_H2_cache=all(row['full_words_exact_H2_cache']for row in results),all84_original_scores_exact=all(row['original_score_exact']for row in results))
            value['all_pass']=value['all84_full_words_exact_current_H2_cache']and value['all84_original_scores_exact']
        else:
            raw=dict(**receipt_fields(),records=p.COUNT,rows=results,all_assigned_records_completed=True,scientific_screen_reinterpreted=False)
            p.dump(OUT/'RAW-RESULTS.json',raw);files[str(OUT/'RAW-RESULTS.json')]=p.sha(OUT/'RAW-RESULTS.json')
            value.update(all_pass=True,acquisition_complete_not_scientific_acceptance=True,raw_results_sha256=p.sha(OUT/'RAW-RESULTS.json'))
        return value
    except BaseException as caught:
        path=OUT/('RENDER-FAILURE-'+role+'.json')
        if not path.exists():p.dump(path,dict(error=repr(caught),current_record=None if item is None else item['record']['key'],completed_rows=results,completed_output_files=files,all_partial_outputs_and_failed_buffers_retained=True,no_retry_or_variant=True))
        raise

def analyze():
    p.verify(p.read(OUT/'DATA-PINS.json')['files'])
    import v14_spectral as spectral
    go=OUT/'ROOT-GO-analysis.json'
    spectral.synthetic(go);spectral.analyze(go)
    import reference_errors
    files=reference_errors.compare_tables()
    files[str(OUT/'analysis-synthetic.json')]=p.sha(OUT/'analysis-synthetic.json')
    p.verify(p.read(OUT/'DATA-PINS.json')['files'])
    return dict(**receipt_fields(),all_pass=True,analysis_completed_not_scientific_acceptance=True,files=files,all84_raw_scores_file=str(OUT/'RAW-RESULTS.json'),all84_raw_scores_sha256=p.sha(OUT/'RAW-RESULTS.json'))

def execute(stage):
    before=None;error=None;trace=None;post_error=None;value=None
    try:
        p.authorize(stage);before=p.environment_check()
        with(OUT/('AUTHORIZATION-'+stage+'.json')).open('xb')as stream:stream.write((OUT/('ROOT-GO-'+stage+'.json')).read_bytes())
        value=render(stage)if stage in p.ROLES else analyze()
        value['authorization_sha256']=p.sha(OUT/('AUTHORIZATION-'+stage+'.json'))
        p.dump(OUT/('RECEIPT-'+stage+'.json'),value)
        assert value['all_pass']is True,'Diagnostic data-control failure; later stages blocked.'
    except BaseException as caught:error=repr(caught);trace=traceback.format_exc()
    finally:
        try:p.environment_finish(stage,before,error)
        except BaseException as caught:post_error=repr(caught)
        if error is not None or post_error is not None:
            path=OUT/('FAILURE-'+stage+'.json')
            if not path.exists():p.dump(path,dict(**receipt_fields(),stage=stage,call_error=error,traceback=trace,post_error=post_error,retained_outputs=p.inventory(OUT/'renders'),retained_analysis=p.inventory(OUT/'analysis'),no_automatic_retry_or_gate_change=True))
    if error is not None or post_error is not None:raise RuntimeError((stage,error,post_error))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=('baseline','candidate','analysis'));execute(parser.parse_args().stage)
