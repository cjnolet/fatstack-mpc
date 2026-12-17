"""Only 108 original latency recordings / 54 pairs; no reference process."""
import argparse
import subprocess
import common as c


def native():
    assert not(c.OUT/'renders').exists()and not(c.OUT/'workers').exists()
    attempts=c.OUT/'attempts';attempts.mkdir(exist_ok=False);results=[];files={}
    for group in dict.fromkeys(r['group']for r in c.rows()):
        command=[c.PYTHON,'-B',str(c.OUT/'worker.py'),'--role','h3','--group',group]
        log=attempts/(group+'.log');code=error=None
        try:
            with log.open('x')as f:code=subprocess.run(command,stdout=f,stderr=subprocess.STDOUT,cwd=c.OUT,timeout=c.TIMEOUT).returncode
        except BaseException as caught:error=repr(caught)
        finally:c.dump(log.with_suffix('.json'),{'command':command,'returncode':code,'error':error,
            'log_sha256':c.sha(log),'partial_files_preserved_no_retry':True})
        assert code==0 and error is None,(group,code,error)
        path=c.OUT/'workers/h3'/group/'WORKER-RECEIPT.json';value=c.read(path)
        assert value['all_pass']is True and value['call_error']is None
        assert value['source_freeze_sha256']==c.sha(c.OUT/'SOURCE-FROZEN.json');c.verify(value['files'])
        results+=value['rows'];files.update(value['files']);files[str(path)]=c.sha(path)
        print('H3 latency records',len(results),'/108',flush=True)
    assert len(results)==108 and {r['key']for r in results}=={r['key']for r in c.rows()}
    files.update({str(p):c.sha(p)for p in attempts.iterdir()if p.is_file()})
    c.dump(c.receipt('native-h3'),{'stage':'native-h3','records':108,'rows':results,'files':files,
        'source_freeze_sha256':c.sha(c.OUT/'SOURCE-FROZEN.json'),'all_pass':all(r['all_pass']for r in results),
        'no_reference_process_new_input_new_host_or_other_guard_suite':True})


def analyze():
    import numpy as np
    import metrics as m
    rows=c.rows();h2={r['key']:r for r in c.read(c.OUT/'H2-ADOPTION.json')['recordings']}
    adopted={r['pair']:r for r in c.read(c.OUT/'H2-ADOPTION.json')['complete_original_54_diagnostics']}
    output=[]
    def load(path,row):
        x=np.load(path,mmap_mode='r',allow_pickle=False)
        assert x.dtype==np.float32 and x.shape==(row['frames'],2)and np.isfinite(x).all();return x
    for key in sorted({r['pair_key']for r in rows}):
        pair=[r for r in rows if r['pair_key']==key]
        assert len(pair)==2 and {r['probe']for r in pair}=={'probe.wav','control.wav'}
        probe=next(r for r in pair if r['probe']=='probe.wav');control=next(r for r in pair if r['probe']=='control.wav')
        old=m.pair_diagnostic(load(h2[probe['key']]['path'],probe),load(h2[control['key']]['path'],control),probe)
        new=m.pair_diagnostic(load(c.output_path('h3',probe),probe),load(c.output_path('h3',control),control),probe)
        old_exact=old==adopted[key]['roles']['h2']
        def delta(field):
            return None if old[field]is None or new[field]is None else new[field]-old[field]
        output.append({'pair':key,'historical_all_roles_diagnostics_adopted_unchanged':adopted[key],
            'H2_recomputed':old,'H3':new,'H2_diagnostic_exact_original':old_exact,
            'H3_significant_onset_at_known_input_frame':new['significant_causal_onset_offset']==0,
            'H3_minus_H2_significant_onset_samples':delta('first_significant_difference_frame'),
            'H3_minus_H2_first_exact_word_samples':delta('first_exact_word_difference_frame'),
            'peak_location_not_interpreted_as_transport_delay':True})
    assert len(output)==54
    gates={'all54_H2_recomputed_diagnostics_exact_original':all(r['H2_diagnostic_exact_original']for r in output),
           'all54_H3_significant_onsets_at_known_input_frame':all(r['H3_significant_onset_at_known_input_frame']for r in output)}
    c.verify(c.read(c.OUT/'AUDIO-PINS.json')['files'])
    folder=c.OUT/'analysis';folder.mkdir(exist_ok=False);path=folder/'ONSET-RESULTS.json'
    c.dump(path,{'pairs':output,'gates':gates,'all_pass':all(gates.values()),
        'unchanged_pair_diagnostic_threshold_and_all_fields_retained':True,
        'no_alignment_gain_fit_shift_threshold_search_or_new_reference':True,
        'native_API_does_not_expose_reported_latency':True,
        'not_error_peak_EQ_phase_CPU_deadline_or_device_IO_measurement':True})
    c.dump(c.receipt('analyze'),{'stage':'analyze','source_freeze_sha256':c.sha(c.OUT/'SOURCE-FROZEN.json'),
        'files':{str(path):c.sha(path)},'all_pass':all(gates.values()),'gates':gates})
    assert all(gates.values()),gates


def main(stage):
    assert not c.receipt(stage).exists();before=c.go(stage,snapshot=True);error=None
    try:native()if stage=='native-h3'else analyze()
    except BaseException as caught:
        error=repr(caught)
        partial={str(p):c.sha(p)for root in('renders','workers','attempts','analysis')for p in(c.OUT/root).rglob('*')if p.is_file()}
        c.dump(c.OUT/('FAILURE-'+stage+'.json'),{'error':error,'partial_files':partial,'no_retry_or_fallback':True})
        raise
    finally:c.finish_runtime(stage,before,c.OUT/('RUNTIME-'+stage+'.json'),error)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=c.STAGES);main(parser.parse_args().stage)
