"""Thin independently gated compile/witness/timing runner. No work on import."""
from pathlib import Path
import argparse
import hashlib
import importlib.metadata
import json
import os
import platform
import shutil
import statistics
import struct
import subprocess
import sys

sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent


def read(p):return json.loads(Path(p).read_text())
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for block in iter(lambda:f.read(1<<20),b''):h.update(block)
    return h.hexdigest()
def dump(p,obj):
    with Path(p).open('x') as f:f.write(json.dumps(obj,indent=2,allow_nan=False)+'\n')
def verify(files):
    for p,h in files.items():assert sha(p)==h,p
def inventory(folder):return {str(p):sha(p) for p in sorted(Path(folder).rglob('*')) if p.is_file()}
def header(stage):return {'stage':stage,'source_lock_sha256':sha(OUT/'SOURCE-LOCK.json'),'source_freeze_sha256':sha(OUT/'FROZEN-BEFORE.json'),'policy_sha256':sha(OUT/'ACCEPTED-POLICY.json')}


def sources():
    assert not sys.flags.optimize
    verify(read(OUT/'SOURCE-LOCK.json')['files'])
    binding=read(OUT/'BINDINGS.json')
    assert sha(binding['post_sync']['path'])==binding['post_sync']['sha256']
    verify(read(binding['post_sync']['path'])['files'])
    assert sha(binding['policy']['path'])==binding['policy']['sha256']==sha(OUT/'ACCEPTED-POLICY.json')
    frozen=read(OUT/'FROZEN-BEFORE.json')
    assert frozen['source_lock_sha256']==sha(OUT/'SOURCE-LOCK.json')
    assert frozen['policy_sha256']==sha(OUT/'ACCEPTED-POLICY.json')
    assert frozen['post_sync_sha256']==binding['post_sync']['sha256']
    assert frozen['native_policy_accepted_before_any_timing'] is True
    review=frozen['independent_review'];assert sha(review['path'])==review['sha256']
    r=read(review['path']);assert r['all_required_source_controls_pass'] is True
    assert r['source_lock_sha256']==sha(OUT/'SOURCE-LOCK.json')
    return binding


def runtime():
    binding=sources();pin=binding['python_runtime_manifest']
    verify(read(OUT/'TOOLCHAIN-PINS.json')['files'])
    assert sha(pin['path'])==pin['sha256']
    r=read(pin['path']);verify(r['files'])
    identity={'executable':str(Path(sys.executable).resolve()),'version':sys.version,
              'machine':platform.machine(),'pointer_bits':struct.calcsize('P')*8,
              'numpy_version':importlib.metadata.version('numpy'),'scipy_version':importlib.metadata.version('scipy')}
    assert identity==r['identity'] and identity['machine']=='arm64'
    for folder,expected in r['package_file_sets'].items():
        actual=sorted(str(p.resolve()) for p in Path(folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc')
        assert actual==expected,folder
    return {'identity':identity,'manifest_sha256':pin['sha256'],'files_verified':len(r['files'])}


def passed(stage):
    result=read(OUT/('RECEIPT-'+stage+'.json'));r=read(OUT/('RUNTIME-'+stage+'.json'))
    assert result['all_pass'] is True
    assert all(result[k]==v for k,v in header(stage).items())
    assert r['all_pass'] is True and r['call_error'] is None and r['post_error'] is None
    assert all(r[k]==v for k,v in header(stage).items())
    verify(result['files']);return result


def authorize(stage):
    binding=sources();go=read(OUT/('ROOT-GO-'+stage+'.json'))
    assert go['stage']==stage and go['authorized'] is True
    assert all(go[k]==v for k,v in header(stage).items())
    for file in ['RECEIPT-'+stage+'.json','RUNTIME-'+stage+'.json','FAILURE-'+stage+'.json']:
        assert not (OUT/file).exists(),file
    prereqs={'build_native':[],'build_arm':[],'witness':['build_native'],
             'timing':['build_native','witness'],'assess':['build_native','witness','timing']}[stage]
    assert set(go['prerequisites'])==set(prereqs)
    for name in prereqs:
        assert go['prerequisites'][name]=={'receipt_sha256':sha(OUT/('RECEIPT-'+name+'.json')),'runtime_sha256':sha(OUT/('RUNTIME-'+name+'.json'))}
        passed(name)
    assert shutil.disk_usage(OUT).free>=2*1024**3,'Retain all outputs: at least2GiB free required.'
    return binding,go


def attempt(command,key,folder,environment=None):
    sources();log=folder/(key+'.log');error=None;code=None
    try:
        env=None if environment is None else {**os.environ,**environment}
        with log.open('x') as f:code=subprocess.run(command,stdout=f,stderr=subprocess.STDOUT,timeout=1200,env=env,cwd=OUT).returncode
    except BaseException as exc:error=repr(exc)
    result={'argv':command,'environment_override':environment or {},'cwd':str(OUT),'returncode':code,'error':error,'log_sha256':sha(log)}
    dump(folder/(key+'.attempt.json'),result)
    assert code==0 and error is None,'Failed attempt retained; no retry or recipe fallback.'
    return result


def build(stage,go):
    plan=read(OUT/'PLANNED-COMMANDS.json');planned=plan['commands']
    keys=[k for k,v in planned.items() if v['stage']==stage]
    assert set(go['command_keys'])==set(keys)
    folder=OUT/('attempts-'+stage);folder.mkdir(exist_ok=False)
    environment=plan['compiler_environment_override']
    for value in environment.values():Path(value).mkdir(parents=True,exist_ok=True)
    attempt(plan['toolchain_version_argv'],'toolchain-version',folder,environment)
    assert (folder/'toolchain-version.log').read_text().strip()==plan['required_toolchain_version']
    files={};rows=[]
    for key in keys:
        item=planned[key];output=Path(item['output']);output.parent.mkdir(parents=True,exist_ok=True)
        assert not output.exists(),output
        record=attempt(item['argv'],key,folder,environment)
        assert output.is_file(),output
        files[str(output)]=sha(output);rows.append({'key':key,**record,'output':str(output),'sha256':files[str(output)]})
    files.update(inventory(folder))
    return {**header(stage),'all_pass':True,'rows':rows,'files':files,'compiler_only_no_plugin_or_benchmark_execution':True}


def config_key(config):
    return config['profile']+'-r'+str(config['host_rate'])+'-x'+str(config['oversampling'])+'-b'+str(config['block'])


def all_cases():
    configs=read(OUT/'ACCEPTED-POLICY.json')['profiles'];assert len(configs)==30
    rows=[{'key':config_key(c),'config':c,'phase':'primary'} for c in configs]
    default={'profile':'wrapper_MPC_documented','host_rate':44100,'oversampling':4,'block':128}
    rows.extend({'key':config_key(default)+'-'+phase,'config':default,'phase':phase} for phase in ['expired','crossfade'])
    return rows


def library(model,profile,witness=False):
    return OUT/'build/native'/((model+'-'+profile+('-witness' if witness else '')+'.dylib'))


def capture(stage,case,repeat,model,witness=False):
    config=case['config'];profile='raw' if config['profile']=='raw_full_ABI' else 'wrapper'
    binary=OUT/'build/benchmark';lib=library(model,profile,witness)
    folder=OUT/'captures'/stage/case['key']/('rep'+str(repeat))/(model+('-witness' if witness else '-release'))
    folder.mkdir(parents=True,exist_ok=False);prefix=folder/'capture'
    argv=[str(binary),'--plugin',str(lib),'--profile',profile,'--rate',str(config['host_rate']),
          '--factor',str(config['oversampling']),'--block',str(config['block']),'--repeat',str(repeat),
          '--phase',case['phase'],'--output-prefix',str(prefix)]
    attempt(argv,'process',folder)
    path=prefix.with_suffix('.json');data=read(path)
    assert data['success'] is True and data['error'] is None and data['all_output_finite'] is True
    assert data['fp_provenance_supported'] is True and data['fp_state_unchanged'] is True
    assert data['fpcr_before']==data['fpcr_after'] and data['rounding_before']==data['rounding_after']
    assert data['profile']==profile and data['rate']==config['host_rate'] and data['factor']==config['oversampling']
    assert data['block']==config['block'] and data['repeat']==repeat and data['phase']==case['phase']
    assert data['parameter_count']==(4 if profile=='raw' else 17)
    assert data['declared_latency_frames']==(0 if profile=='raw' else 32)
    assert data['prefix_frames']==config['block']*((3*config['host_rate'])//(4*config['block']))
    calls=data['timed_calls'];assert len(calls)=={'primary':33,'expired':1,'crossfade':5}[case['phase']]
    assert all(c['duration_ns']>=0 and c['frames']==config['block'] for c in calls)
    if case['phase']=='crossfade':
        assert [(c['phase'],c['index']) for c in calls]==[('crossfade',i) for i in range(4)]+[('after_crossfade',4)],'Crossfade callback phase/index sequence changed.'
    audio=Path(data['audio_file']);assert audio==prefix.with_suffix('.f32le')
    assert audio.stat().st_size==8*data['total_output_frames']==data['audio_bytes']
    assert bool(data['witness_report'] is not None)==witness
    return {'case':case['key'],'config':config,'phase':case['phase'],'repeat':repeat,'model':model,
            'witness':witness,'metadata':str(path),'metadata_sha256':sha(path),'audio':str(audio),'audio_sha256':sha(audio),'data':data}


def witness():
    rows=[];checks=[]
    for case in all_cases():
        captures={}
        for model in ['H2','H3']:
            for flag in [False,True]:
                row=capture('witness',case,0,model,flag);rows.append(row);captures[model,flag]=row
            assert captures[model,False]['audio_sha256']==captures[model,True]['audio_sha256'],'Witness changed complete release output words.'
            report=captures[model,True]['data']['witness_report'];assert report['overflow'] is False
        assert captures['H2',False]['audio_sha256']==captures['H3',False]['audio_sha256'],'Fixed-target H2/H3 output words differ.'
        h2=captures['H2',True]['data']['witness_report']['rows']
        h3=captures['H3',True]['data']['witness_report']['rows']
        wakes2=[r for r in h2 if r['event']==0];wakes3=[r for r in h3 if r['event']==0]
        assert [(r['stage'],r['quiet'],r['expiry']) for r in wakes2]==[(r['stage'],r['quiet'],r['expiry']) for r in wakes3]
        config=case['config'];expiry=config['host_rate']*config['oversampling']
        initial=[next(r for r in wakes3 if r['stage']==stage) for stage in [3,4]]
        assert all(r['short'] is True and 0<r['quiet']<r['expiry']==expiry for r in initial)
        replays=[r for r in h3 if r['event']==1][:3]
        assert [(r['stage'],r['kind']) for r in replays]==[(3,1),(4,2),(4,3)]
        assert all(0<r['executed']<=r['quiet']<r['expiry']==expiry and r['absorbed'] is True and r['target_word']==r['final_word'] for r in replays)
        if case['phase']=='expired':
            assert all(any(r['stage']==stage and r['short'] is False for r in wakes3) for stage in [3,4]),'Fixed2s silence did not establish declared expiry.'
        if case['phase']=='crossfade':
            additional=wakes3[max(wakes3.index(r) for r in initial)+1:]
            assert all(any(r['stage']==stage and r['expiry']==44100*8 for r in additional) for stage in [3,4]),'Crossfade did not establish both additional8x own-stage wakes.'
        checks.append({'case':case['key'],'release_witness_complete_words_exact':True,'H2_H3_fixed_target_complete_words_exact':True,
                       'initial_wake_rows':initial,'initial_replay_rows':replays,'all_pass':True})
    return {**header('witness'),'all_pass':True,'captures':rows,'checks':checks,'files':inventory(OUT/'captures/witness'),
            'witness_timings_diagnostic_only_never_accepted_as_release_performance':True}


def timing():
    controls=passed('witness');expected={(r['case'],r['model']):r['audio_sha256'] for r in controls['captures'] if not r['witness']}
    rows=[]
    for case in all_cases():
        for repeat in range(7):
            order=['H2','H3'] if repeat%2==0 else ['H3','H2']
            for model in order:
                row=capture('timing',case,repeat,model)
                assert row['audio_sha256']==expected[case['key'],model],'Timed release changed its complete untimed output words.'
                row['pair_order']=order;rows.append(row)
    assert len(rows)==32*7*2
    return {**header('timing'),'all_pass':True,'captures':rows,'files':inventory(OUT/'captures/timing'),
            'budgets_not_used_to_stop_or_select_timing_rows':True,'all_448_fresh_release_processes_retained':True}


def assess():
    timed=passed('timing');groups={}
    for row in timed['captures']:
        for call in row['data']['timed_calls']:
            phase='initial_short_wake' if call['phase']=='first_hot' else call['phase']
            key=(row['case'],phase)
            group=groups.setdefault(key,{'config':row['config'],'phase':phase,'H2':[],'H3':[]})
            group[row['model']].append(call['duration_ns'])
    rows=[]
    for (case,phase),g in groups.items():
        c=g['config'];r=c['host_rate'];b=c['block'];numerator=b*1_000_000_000
        a=max(g['H2']);z=max(g['H3'])
        baseline_pass=a*r<=numerator;absolute=z*r<=numerator
        headroom=None if a*r>=numerator else 2*z*r<=a*r+numerator
        status='BASELINE_OVER_BUDGET' if not baseline_pass else 'PASS' if absolute and headroom is not False else 'H3_NATIVE_SCREEN_FAIL'
        rows.append({'case':case,'phase':phase,'config':c,'H2_observed_max_ns':a,'H3_observed_max_ns':z,
                     'H2_median_ns':statistics.median(g['H2']),'H3_median_ns':statistics.median(g['H3']),
                     'H2_count':len(g['H2']),'H3_count':len(g['H3']),'all_H2_durations_ns':g['H2'],'all_H3_durations_ns':g['H3'],
                     'deadline_ns':numerator/r,'normalized_H2_max':a*r/numerator,'normalized_H3_max':z*r/numerator,
                     'normalized_increment':(z-a)*r/numerator,'baseline_deadline_pass':baseline_pass,
                     'H3_absolute_deadline_pass':absolute,'H3_retains_half_baseline_headroom':headroom,'status':status})
    profiles=sorted({r['config']['profile'] for r in rows})
    cohorts={p:{'rows':sum(r['config']['profile']==p for r in rows),
                'all_native_screen_pass':all(r['status']=='PASS' for r in rows if r['config']['profile']==p)} for p in profiles}
    result={**header('assess'),'all_pass':True,'measurement_integrity_pass':True,'budget_rows':rows,'profile_summary':cohorts,
            'all30_configurations_and_default_controls_native_screen_pass':all(r['status']=='PASS' for r in rows),
            'budget_failures_are_results_not_suppressed_execution_failures':True,'timer_overhead_not_subtracted':True,
            'not_MPC_hardware_or_all_parameter_blocksize_realtime_proof':True,'no_promotion_or_support_change_authorized':True}
    dump(OUT/'BUDGET-RESULTS.json',result)
    return {**header('assess'),'all_pass':True,'files':{str(OUT/'BUDGET-RESULTS.json'):sha(OUT/'BUDGET-RESULTS.json')},
            'measurement_integrity_pass':True,'all_native_budget_conditions_pass':result['all30_configurations_and_default_controls_native_screen_pass']}


def main(stage):
    binding,go=authorize(stage);before=runtime();result=None;error=None
    dump(OUT/('RUNTIME-BEFORE-'+stage+'.json'),{**header(stage),'runtime':before})
    try:
        result=build(stage,go) if stage.startswith('build_') else witness() if stage=='witness' else timing() if stage=='timing' else assess()
        verify(result['files'])
    except BaseException as exc:
        error=repr(exc)
        dump(OUT/('FAILURE-'+stage+'.json'),{**header(stage),'error':error,'retained_files':{
            **inventory(OUT/'captures'/stage),**inventory(OUT/('attempts-'+stage)),**inventory(OUT/'build')},'no_retry_or_partial_result_rescue':True})
        raise
    finally:
        after=None;post_error=None
        try:
            if stage in ['witness','timing','assess']:verify(read(OUT/'RECEIPT-build_native.json')['files'])
            after=runtime();assert before==after
        except BaseException as exc:post_error=repr(exc)
        dump(OUT/('RUNTIME-'+stage+'.json'),{**header(stage),'before':before,'after':after,'call_error':error,'post_error':post_error,'all_pass':post_error is None})
        assert post_error is None,'Post-stage runtime/source/immutableproject control failure.'
    dump(OUT/('RECEIPT-'+stage+'.json'),result)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['build_native','build_arm','witness','timing','assess'])
    main(p.parse_args().stage)
