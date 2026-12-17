#!/usr/bin/env python3
"""Root-gated six-known-record screen; no automatic alternatives or reference runs."""
from pathlib import Path
import argparse,os,subprocess,time,traceback
import prepare as p
OUT=p.OUT

def rows():return p.read(OUT/'RECORDS.json')['records']
def full_metric(score):
    if 'all'in score:return score['all']
    value=score['complete']
    return dict(peak_FS=value['max_FS'],rms_FS=value['RMS_FS'],reference_rms_FS=value['reference_RMS_FS'],
        bitwise_exact=value['byte_exact'],peak_pass=value['max_FS']<=1e-6)
def numeric_pass(metric):
    return metric['peak_pass'] and (metric['rms_FS']==0 or (metric['reference_rms_FS']>0 and metric['rms_FS']/metric['reference_rms_FS']<=1e-5))
def compile_receipt(model):
    return p.compile_receipt(model)

def build(stage):
    frozen,go=p.go(stage)
    model='baseline' if stage=='build-baseline' else 'callback-active-feedback-floor'
    commands=p.read(OUT/'BUILD-COMMANDS.json');command=commands['commands'][model]
    library=OUT/'models'/model/'render.dylib';assert not library.exists()
    log=OUT/('compile-'+model+'.log');assert not log.exists()
    environment=os.environ.copy();environment.update(commands['environment_override'])
    started=time.monotonic()
    completed=None;error=None
    try:
        with log.open('x')as stream:
            completed=subprocess.run(command,cwd=OUT,env=environment,stdout=stream,stderr=subprocess.STDOUT,timeout=180)
    except BaseException as caught:
        error=caught
    finally:
        receipt=dict(model=model,source_freeze_sha256=p.sha(OUT/'SOURCE-FROZEN.json'),root_GO_sha256=p.sha(OUT/('ROOT-GO-'+stage+'.json')),
            command=command,returncode=None if completed is None else completed.returncode,error=None if error is None else repr(error),
            timed_out=isinstance(error,subprocess.TimeoutExpired),elapsed_seconds=time.monotonic()-started,model_sha256=p.sha(OUT/'models'/model/'model.cpp'),
            bridge_sha256=p.sha(OUT/'models'/model/'bridge.cpp'),library=str(library),library_sha256=p.sha(library)if library.exists()else None,
            log=str(log),log_sha256=p.sha(log)if log.exists()else None,no_load_or_audio_render=True)
        p.dump(OUT/('COMPILE-'+model+'.json'),receipt)
    if error is not None:raise error
    assert completed.returncode==0,'Build failure retained; no automatic retry.'
    p.source_check()

def render(stage):
    frozen,go=p.go(stage)
    model='baseline' if stage=='baseline' else 'callback-active-feedback-floor'
    receipt=compile_receipt(model)
    assert go['compile_receipt_sha256']==p.sha(OUT/('COMPILE-'+model+'.json'))
    p.verify(p.read(OUT/'DATA-PINS.json')['files'])
    assert not (OUT/'renders'/stage).exists()
    results=[];outputs={};item=None
    try:
        # Numeric/runtime and ctypes imports occur only after Root GO and complete pin checks.
        import shared_metrics as m
        import fresh_metrics as fresh
        library,function=m.api(receipt['library'])
        for item in rows():
            row=item['record'];samples=m.load(row['input'],row)
            reference=m.load(row['reference'],row)
            cache=m.load(item['accepted_H2_cache']['path'],row)
            result=m.render(function,row,samples,failure_dir=OUT/'renders'/('failed-'+stage),stage='bookkeeping-parity'if stage=='baseline'else'candidate930')
            output=OUT/'renders'/stage/row['key'];m.save(output,row,result);outputs[str(output)]=p.sha(output)
            actual=fresh.comparisons(result,reference)if item['score_schema']=='fresh_polarity_complete'else m.score(result,reference,row);old=item['accepted_H2_score']
            scored=dict(key=row['key'],C0_target=item['C0_target'],output=str(output),sha256=p.sha(output),raw_audio_sha256=m.rawsha(result),cache_raw_audio_sha256=m.rawsha(cache),before=old,after=actual,
                full_words_exact_H2_cache=result.tobytes()==cache.tobytes(),original_score_exact=actual==old)
            if stage=='candidate':
                previous=full_metric(old);new=full_metric(actual)
                scored['gates']=dict(no_strict_full_peak_regression=new['peak_FS']<=previous['peak_FS'],no_strict_full_RMS_regression=new['rms_FS']<=previous['rms_FS'],
                    no_old_exact_loss=not previous['bitwise_exact']or new['bitwise_exact'],no_old_numeric_pass_loss=not numeric_pass(previous)or numeric_pass(new),
                    no_old_peak_pass_loss=not previous['peak_pass']or new['peak_pass'])
                if item['C0_target']:
                    scored['gates'].update(C0_full_peak_at_least_one_percent_improved=new['peak_FS']<=.99*previous['peak_FS'],C0_full_RMS_at_least_one_percent_improved=new['rms_FS']<=.99*previous['rms_FS'])
            results.append(scored)
        p.source_check();compile_receipt(model);p.verify(p.read(OUT/'DATA-PINS.json')['files'])
        if stage=='baseline':
            value=dict(source_freeze_sha256=p.sha(OUT/'SOURCE-FROZEN.json'),compile_receipt_sha256=p.sha(OUT/('COMPILE-'+model+'.json')),root_GO_sha256=p.sha(OUT/'ROOT-GO-baseline.json'),records=12,rows=results,outputs=outputs,
                all_twelve_full_words_exact_H2_cache=all(x['full_words_exact_H2_cache']for x in results),all_twelve_original_scores_exact=all(x['original_score_exact']for x in results))
            p.dump(OUT/'BASELINE-PARITY.json',value)
            assert value['all_twelve_full_words_exact_H2_cache']and value['all_twelve_original_scores_exact'],'Baseline mismatch; candidate blocked.'
        else:
            passed=all(all(x['gates'].values())for x in results)
            p.dump(OUT/'SCREEN-RESULTS.json',dict(source_freeze_sha256=p.sha(OUT/'SOURCE-FROZEN.json'),compile_receipt_sha256=p.sha(OUT/('COMPILE-'+model+'.json')),
                baseline_parity_sha256=p.sha(OUT/'BASELINE-PARITY.json'),records=12,rows=results,outputs=outputs,all_fixed_screen_gates_pass=passed,known_selection_data_not_unseen_validation=True,
                no_new_reference_or_projection=True,promotion_authorized=False,sonic_identity_established=False))
            assert passed,'Screen failure ends this isolated graph; no variants or relaxed gates.'
    except BaseException as error:
        path=OUT/(stage+'-FAILURE.json')
        if not path.exists():p.dump(path,dict(error=repr(error),current_record=None if item is None else item['record']['key'],completed_rows=results,completed_output_files=outputs,
            all_completed_or_failed_buffers_retained=True,no_automatic_retry_or_variant=True))
        raise

def execute(stage):
    # One attempt per stage. Preserve all errors and audit again even after guard,
    # compiler, loader, input or metric failure. No retry/repair is performed.
    audit_path=OUT/('STAGE-AUDIT-'+stage+'.json')
    assert not audit_path.exists(),'Stage already attempted; no automatic retry.'
    error=None;error_trace=None;audit_error=None;audit_trace=None
    try:
        if stage.startswith('build-'):build(stage)
        else:render(stage)
    except BaseException as caught:
        error=caught;error_trace=traceback.format_exc()
    finally:
        try:p.source_check()
        except BaseException as caught:
            audit_error=caught;audit_trace=traceback.format_exc()
        evidence=dict(stage=stage,source_freeze_sha256=p.sha(OUT/'SOURCE-FROZEN.json'),
            original_stage_error=None if error is None else repr(error),original_stage_traceback=error_trace,
            final_source_runtime_audit_passed=audit_error is None,final_audit_error=None if audit_error is None else repr(audit_error),
            final_audit_traceback=audit_trace,no_automatic_retry_variant_or_gate_change=True)
        p.dump(audit_path,evidence)
        if error is not None or audit_error is not None:
            p.dump(OUT/('STAGE-FAILURE-'+stage+'.json'),dict(**evidence,stage_audit_sha256=p.sha(audit_path)))
    if error is not None:raise error
    if audit_error is not None:raise audit_error

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['build-baseline','baseline','build-candidate','candidate']);args=parser.parse_args()
    execute(args.stage)
