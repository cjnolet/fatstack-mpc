#!/usr/bin/env python3
"""Frozen conditional-family executor. Actual data require a separate extraction GO."""
from pathlib import Path
from fractions import Fraction as Q
import argparse,hashlib,json,sys,traceback
sys.dont_write_bytecode=True
import numpy as np
from scipy.io import wavfile
import family_math as fm
import native_kernel as nk
sys.path.insert(0,str(Path(__file__).resolve().parent/'arithmetic'))
import ftz_math as ftz
m=fm.m;HERE=Path(__file__).resolve().parent
DATA=HERE.parents[1]/'refinement-v12-2026-12-16/color25-direct-ftz'
SIGNED=('positive_full.wav','negative_full.wav','positive_half.wav','negative_half.wav')
MODEL_NAMES=ftz.MODEL_IDS
# Operational score budget is checked on the ENTIRE early family, never a subset.
MAX_SCALAR_COMPARISONS=1<<31

def sha(p):return nk.sha(p)
def read(p):return json.loads(Path(p).read_text())
def dump(p,value):
    with Path(p).open('x') as stream:stream.write(json.dumps(value,indent=2,allow_nan=False)+'\n')
def write_words(path,words):
    path=Path(path)
    with path.open('xb') as stream:np.asarray(words,dtype='<u4').tofile(stream)
    return dict(file=str(path.resolve()),sha256=sha(path),shape=list(np.shape(words)))

class Logs:
    def __init__(self,path):self.path=Path(path);self.files={}
    def __call__(self,kind,row):
        if kind not in self.files:self.files[kind]=(self.path/(kind+'.jsonl')).open('x')
        self.files[kind].write(json.dumps(row,allow_nan=False,separators=(',',':'))+'\n')
    def close(self):
        for stream in self.files.values():stream.close()
        return {str((self.path/(kind+'.jsonl')).resolve()):sha(self.path/(kind+'.jsonl')) for kind in self.files}

def check_source_and_synthetic(go,actual=False):
    authorization=nk.require_go(go,'allow_reference_extraction' if actual else 'allow_owned_synthetic_build_math')
    if actual:
        success=HERE/'executor-synthetic'/'RESULTS.json'
        if not success.exists() or not read(success).get('all_required_controls_pass'):
            raise RuntimeError('Synthetic implementation controls have not passed')
        synthetic=read(success)
        if not synthetic.get('complete_family_identification_proved_all_cases'):
            raise RuntimeError('Synthetic complete-family identification was not proved; operational stop remains')
        build=nk.BUILD_DIR/'BUILD.json';library=nk.BUILD_DIR/'generic.dylib'
        if synthetic.get('source_freeze_sha256')!=sha(HERE/'EXECUTOR-FROZEN-BEFORE.json'):
            raise RuntimeError('Synthetic controls belong to a different source freeze')
        if read(build).get('source_freeze_sha256')!=sha(HERE/'EXECUTOR-FROZEN-BEFORE.json'):
            raise RuntimeError('Build belongs to a different source freeze')
        for key,path in [('build_receipt_sha256',build),('library_sha256',library)]:
            if synthetic.get(key)!=sha(path):raise RuntimeError('Synthetic artifact binding changed: '+key)
        for key,path in [('synthetic_RESULTS_sha256',success),('owned_BUILD_receipt_sha256',build),('owned_library_sha256',library)]:
            if authorization.get(key)!=sha(path):raise RuntimeError('Actual extraction GO does not pin '+key)
        if not authorization.get('all_successor_physical_causal_gates_pass'):
            raise RuntimeError('Fresh physical causal gates have not been attested')
        if authorization.get('physical_freeze_sha256')!=sha(DATA/'FROZEN-BEFORE.json'):
            raise RuntimeError('Successor physical freeze not pinned')
        receipts=authorization.get('causal_gate_receipts',{})
        if not receipts:raise RuntimeError('No independently reviewed causal gate receipts')
        for path,digest in receipts.items():
            if sha(path)!=digest:raise RuntimeError('Causal receipt changed: '+path)
        if not authorization.get('independent_causal_audit_pass'):
            raise RuntimeError('No independent causal audit attestation')
    return authorization

def normal_unique_lift(q,e,models):
    if not(m.normal(int(q)) and m.normal(int(e))):
        raise fm.StopFamily('NONNORMAL_REQUIRED_EARLY_OR_CONDITIONED_LIFT',[int(q),int(e)])
    comp=ftz.compatibility_pair(int(q),int(e));words=set()
    for model in models:
        row=comp['models'][model]
        if row['float_word_count']!=1:
            raise fm.StopFamily('NONUNIQUE_REQUIRED_LIFT',dict(q=int(q),e=int(e),model=model,compatibility=comp))
        words.add(row['float_interval_endpoint_bits'][0][0])
    if len(words)!=1:raise fm.StopFamily('MODEL_DEPENDENT_EARLY_LIFT',comp)
    return words.pop(),comp

def load_wav(path,frames):
    rate,a=wavfile.read(path)
    if rate!=96000 or a.dtype!=np.float32 or a.shape!=(frames,2) or not np.isfinite(a).all():
        raise RuntimeError('Raw WAV metadata/nonfinite mismatch: '+str(path))
    return np.ascontiguousarray(a).view(np.uint32)

def dataset(go):
    authorization=check_source_and_synthetic(go,True)
    models=authorization.get('global_scalar_models')
    if len(models or [])!=3 or set(models)!=set(MODEL_NAMES):raise RuntimeError('All three physically retained global scalar models are required')
    jobs=read(DATA/'JOBS.json')['jobs'];expected=[]
    for job in jobs:
        for scalar in ('quarter','eighth'):
            for probe in job['probes']:
                expected.append(DATA/'renders'/'reference'/job['name']/scalar/probe)
    supplied=authorization.get('reference_WAV_sha256',{})
    if len(expected)!=24 or set(map(lambda p:str(p.resolve()),expected))!=set(supplied):
        raise RuntimeError('Extraction GO must pin every one of the 24 reference WAVs exactly')
    for path in expected:
        if sha(path)!=supplied[str(path.resolve())]:raise RuntimeError('Reference WAV changed: '+str(path))
    outputs={};inputs={};hashes={}
    physical_files=read(DATA/'FROZEN-BEFORE.json')['files']
    for job in jobs:
        for probe in job['probes']:
            path=Path(job['input'])/probe;input_hash=sha(path)
            expected_input=physical_files.get(str(path.resolve()),physical_files.get(str(path)))
            if expected_input!=input_hash:raise RuntimeError('Input differs from successor physical freeze: '+str(path))
            inputs[job['name'],probe]=load_wav(path,job['frames']);hashes[str(path.resolve())]=input_hash
            for scalar in ('quarter','eighth'):
                path=DATA/'renders'/'reference'/job['name']/scalar/probe
                outputs[job['name'],scalar,probe]=load_wav(path,job['frames']);hashes[str(path.resolve())]=sha(path)
    return jobs,inputs,outputs,models,hashes,authorization

def identify_actual(go,out):
    jobs,inputs,outputs,models,hashes,authorization=dataset(go)
    out=Path(out);out.mkdir(exist_ok=False);histories={};logs=Logs(out)
    try:
        for job in jobs:
            if job['kind']!='main':continue
            streams=[];cells={};onset=job['onset']
            for probe in SIGNED:
                raw=inputs[job['name'],probe];A=int(raw[onset,0])
                if not np.all(raw[:onset,0]==0) or not np.all(raw[onset+1:,0]==0):
                    raise fm.StopFamily('LITERAL_LEFT_INPUT_NOT_SINGLE_PLUSZERO_IMPULSE',probe)
                q=outputs[job['name'],'quarter',probe];e=outputs[job['name'],'eighth',probe];y=[]
                for n in range(-2,512):
                    word,comp=normal_unique_lift(q[onset+n,0],e[onset+n,0],models)
                    key=f'{int(q[onset+n,0]):08x}/{int(e[onset+n,0]):08x}'
                    cells[key]=comp;y.append(word)
                    logs('early_lift_indices',dict(history=job['history'],probe=probe,n=n,pair=key,word=word))
                streams.append(dict(name=probe,amplitude=A,y=y))
            logs('early_lift_cells',dict(history=job['history'],cells=cells))
            result=fm.identify(streams,lambda kind,row:logs(kind,dict(history=job['history'],**row)))
            histories[job['history']]=result
        files=logs.close()
        dump(out/'EARLY-MODEL-LOCK.json',dict(status='COMPLETE_IMMUTABLE_CONDITIONAL_EARLY_FAMILY_ALL_TIES',
             source_freeze_sha256=sha(HERE/'EXECUTOR-FROZEN-BEFORE.json'),go_sha256=sha(go),
             physical_freeze_sha256=sha(DATA/'FROZEN-BEFORE.json'),
             input_and_all24_reference_hashes=hashes,models=models,histories=histories,logs=files,
             no_tail_scoring_used_for_selection=True,no_winner_among_failed_early_constraints=True,
             unknown_forcing_unresolved=True,zero_state_not_established=True,
             full_plugin_or_original_coefficient_identity_established=False))
    except Exception as exc:
        files=logs.close();detail=exc.detail if isinstance(exc,fm.StopFamily) else repr(exc)
        dump(out/'IDENTIFICATION-FAILURE.json',dict(status='STOP_NO_COMPLETE_FAMILY_LOCK',reason=str(exc),detail=detail,
             logs=files,completed_histories=histories,all_partial_dispositions_preserved=True,
             no_retry_widening_or_RMS_winner=True))
        raise

def ordered(words):
    u=np.asarray(words,dtype=np.uint32)
    return np.where((u&0x80000000)!=0,~u,u^0x80000000).astype(np.int64)
def metrics(predicted,observed):
    p=np.asarray(predicted,dtype=np.uint32);o=np.asarray(observed,dtype=np.uint32)
    if p.shape!=o.shape:raise RuntimeError('Score shape mismatch')
    if not p.size:return dict(samples=0)
    x=p.view(np.float32).astype(np.float64);y=o.view(np.float32).astype(np.float64);d=x-y
    if not np.isfinite(d).all():raise RuntimeError('Nonfinite raw score')
    rms=float(np.sqrt(np.mean(d*d)));reference_rms=float(np.sqrt(np.mean(y*y)))
    return dict(samples=int(p.size),max_abs=float(np.max(np.abs(d))),rms=rms,
        relative_rms=rms/reference_rms if reference_rms else (0.0 if not rms else None),
        relative_rms_undefined=not reference_rms and bool(rms),word_mismatches=int(np.count_nonzero(p!=o)),
        maximum_ordered_Float_distance=int(np.max(np.abs(ordered(p)-ordered(o)))),
        count_above_1e_6=int(np.count_nonzero(np.abs(d)>1e-6)))
def scored(predicted,observed,windows):
    result=dict(all=metrics(predicted,observed),per_channel=[metrics(predicted[:,ch],observed[:,ch]) for ch in range(2)])
    result['windows']={name:metrics(predicted[a:b],observed[a:b]) for name,(a,b) in windows.items()}
    return result

def score_actual(go,early_dir,out):
    jobs,inputs,outputs,models,hashes,authorization=dataset(go)
    early_path=Path(early_dir)/'EARLY-MODEL-LOCK.json';early=read(early_path)
    if authorization.get('early_lock_sha256')!=sha(early_path):raise RuntimeError('Score GO must pin the complete immutable early lock')
    if early['source_freeze_sha256']!=sha(HERE/'EXECUTOR-FROZEN-BEFORE.json') or early['input_and_all24_reference_hashes']!=hashes or early['models']!=models:
        raise RuntimeError('Immutable early family/source/data changed')
    for path,digest in early['logs'].items():
        if sha(path)!=digest:raise RuntimeError('Early disposition log changed')
    required=sum(len(early['histories'][job['history']]['coefficients'])*len(job['probes'])*
        (job['frames']+16421)*2*2*len(models) for job in jobs if job['kind']=='main')
    out=Path(out);out.mkdir(exist_ok=False)
    if required>MAX_SCALAR_COMPARISONS:
        dump(out/'SCORE-RESOURCE-STOP.json',dict(required_scalar_comparisons=required,cap=MAX_SCALAR_COMPARISONS,
             all_early_members_retained=True,no_subset_scored=True,early_lock_sha256=sha(early_path)))
        return
    kernel=nk.Kernel(go,'allow_reference_extraction');rows=[]
    try:
      for job in jobs:
        if job['kind']!='main':continue
        onset=job['onset'];history=job['history'];qname=job['name']
        full_windows=dict(prefix=(0,job['prefix']),prime=(job['prefix'],job['prime_end']),
            preprobe=(job['prime_end'],onset),probe=(onset,job['window_end']),extra_tail=(job['window_end'],job['frames']))
        for index,c in enumerate(early['histories'][history]['coefficients']):
          candidate=out/(history+'-'+str(index));candidate.mkdir();candidate_rows=[]
          flags={model:dict(full_excited_probe_exact=True,raw_zero_condition_exact=True,
              conditioned_all_probe_exact=True,complete_raw_zero_state_hypothesis_exact=True,
              unknown_forcing_unresolved=True) for model in models}
          for probe in job['probes']:
            x=inputs[qname,probe];full=np.empty_like(x)
            for ch in range(2):full[:,ch]=kernel.render(c,x[:,ch])
            full_art=write_words(candidate/(probe+'.literal-zero-state.u32'),full)
            conditional=None;state_issue=None
            try:
                state=[]
                for ch in range(2):
                    ys=[]
                    for relative in (-2,-1):
                        ys.append(normal_unique_lift(outputs[qname,'quarter',probe][onset+relative,ch],
                            outputs[qname,'eighth',probe][onset+relative,ch],models)[0])
                    state.append(fm.history_state(c,int(x[onset-2,ch]),int(x[onset-1,ch]),*ys))
                conditional=np.empty_like(x[onset:])
                for ch in range(2):conditional[:,ch]=kernel.render(c,x[onset:,ch],state[ch])
                conditional_art=write_words(candidate/(probe+'.conditioned.u32'),conditional)
            except fm.StopFamily as exc:
                state_issue=dict(reason=exc.code,detail=exc.detail);conditional_art=None
            for model in models:
              for scalar,shift in [('quarter',2),('eighth',3)]:
                target=outputs[qname,scalar,probe]
                full_raw=np.column_stack([kernel.scalar(full[:,ch],shift,model) for ch in range(2)])
                full_score=scored(full_raw,target,full_windows)
                conditional_score=None
                if conditional is not None:
                    conditional_raw=np.column_stack([kernel.scalar(conditional[:,ch],shift,model) for ch in range(2)])
                    conditional_score=scored(conditional_raw,target[onset:],dict(probe=(0,16384),extra_tail=(16384,16421)))
                exact=conditional_score is not None and conditional_score['all']['word_mismatches']==0
                flags[model]['conditioned_all_probe_exact'] &= exact
                flags[model]['raw_zero_condition_exact' if probe=='zero.wav' else 'full_excited_probe_exact'] &= exact
                flags[model]['complete_raw_zero_state_hypothesis_exact'] &= full_score['all']['word_mismatches']==0
                candidate_rows.append(dict(probe=probe,model=model,scalar=scalar,complete_raw_literal_zero_state=full_score,
                    conditioned_probe=conditional_score,conditioned_prestate_unresolved=state_issue,
                    literal_zero_state_prediction=full_art,conditioned_prediction=conditional_art))
          row=dict(history=history,index=index,coefficients=c,flags=flags,rows=candidate_rows,
              early_excited_family_nonempty=True,all_early_members_remain_locked=True,
              full_plugin_or_original_coefficient_identity_established=False)
          dump(candidate/'SCORES.json',row);rows.append(dict(file=str((candidate/'SCORES.json').resolve()),sha256=sha(candidate/'SCORES.json')))
      dump(out/'SCORE-LOCK.json',dict(status='ALL_EARLY_MEMBERS_RAW_SCORES_LOCKED_NO_SELECTION',
           early_lock_sha256=sha(early_path),scores=rows,source_freeze_sha256=sha(HERE/'EXECUTOR-FROZEN-BEFORE.json'),
           all24_reference_files_retained_by_hash=hashes,scalar_comparisons=required,
           FP_environments=kernel.environments,all_candidates_and_ties_preserved=True,
           no_new_validation_input_or_reference_consumed=True,unknown_forcing_unresolved=True))
    except Exception as exc:
      dump(out/'SCORE-FAILURE.json',dict(reason=repr(exc),traceback=traceback.format_exc(),completed_scores=rows,
           early_lock_sha256=sha(early_path),all_early_members_still_retained=True,no_retry_or_selection=True))
      raise

def synthetic(go):
    check_source_and_synthetic(go)
    out=HERE/'executor-synthetic';out.mkdir(exist_ok=False);kernel=nk.Kernel(go)
    cases=read(HERE/'SYNTHETIC-CASES.json');rows=[]
    try:
      fp_probe=kernel.fp_probe()
      for case in cases['cases']:
        c=[int(u,16) for u in case['coefficients_hex']]
        initial=tuple(int(u,16) for u in case['initial_state_s_hex'])
        if c[1]==c[3] or not fm.stable(c[3],c[4]):raise AssertionError('Known generic stable coefficients invalid')
        prelude,after=fm.advance(c,[0,0],initial)
        if not all(m.normal(y) for y in prelude):raise AssertionError('Known prelude outputs must be normal')
        y2,y1=prelude
        reconstructed=fm.history_state(c,0,0,y2,y1)
        if after!=reconstructed:raise AssertionError('TDF2 two-zero-input prelude reconstruction mismatch')
        if list(map(int,kernel.render(c,[0,0],initial)))!=prelude:raise AssertionError('Native prelude mismatch')
        # Also validate the exact general-history state used for right-channel scores.
        prior_x=[0x32800000,0xb1800000]
        general_y,general_after=fm.advance(c,prior_x,initial)
        if fm.history_state(c,*prior_x,*general_y)!=general_after:raise AssertionError('General two-input state reconstruction mismatch')
        case_dir=out/case['name'];case_dir.mkdir();logs=Logs(case_dir);streams=[]
        for index,u in enumerate(cases['amplitudes_hex']):
            A=int(u,16);x=[A]+[0]*16420
            exact=fm.render(c,x,reconstructed);native=kernel.render(c,x,reconstructed)
            prefixed=kernel.render(c,[0,0]+x,initial)
            if list(map(int,native))!=exact or list(map(int,prefixed[2:]))!=exact:
                raise AssertionError('Exact/native full TDF2 graph or reconstructed prestate mismatch')
            if list(map(int,prefixed[:2]))!=prelude:raise AssertionError('Full prefixed prelude mismatch')
            for model in MODEL_NAMES:
              for shift in (2,3):
                truth=[ftz.forward_float(word,shift,model) for word in exact]
                if list(map(int,kernel.scalar(native,shift,model)))!=truth:
                    raise AssertionError('Exact/native scalar mismatch')
            streams.append(dict(name=SIGNED[index],amplitude=A,y=[y2,y1]+exact[:512]))
        if fm.full_early_check(c,streams) is not None:raise AssertionError('Known early tuple mismatch')
        corrupted=[dict(v,y=list(v['y'])) for v in streams];corrupted[0]['y'][-1]^=1
        if fm.full_early_check(c,corrupted) is None:raise AssertionError('Corrupted early word accepted')
        if fm.clip([(Q(-2),Q(1)),(Q(2),Q(1)),(Q(0),Q(-1))],Q(0),Q(0),Q(-1)):
            raise AssertionError('Impossible halfplane accepted')
        if fm.stable(m.B(0),m.B(1)):raise AssertionError('Non-strict stability accepted')
        wrong=[dict(v) for v in streams];wrong[0]['amplitude']=m.B(1)
        try:fm.identify(wrong,lambda kind,row:None)
        except fm.StopFamily as exc:
            if exc.code!='INVALID_IMPULSE_AMPLITUDE':raise
        else:raise AssertionError('Incorrect declared amplitude accepted')
        wrong=[dict(v) for v in streams];wrong[0]['name']=wrong[1]['name']
        try:fm.identify(wrong,lambda kind,row:None)
        except fm.StopFamily as exc:
            if exc.code!='REQUIRES_UNIQUE_DECLARED_PROBE_NAMES':raise
        else:raise AssertionError('Duplicate/missing declared probe accepted')
        budget=dict(map_evaluations=0);endpoint_checks=0
        for which in range(3):
            interval=fm.joint_inverse(which,c[:which],c[3],c[4],streams,budget,logs)
            if not(interval[0]<=m.rank(c[which])<interval[1]):raise AssertionError('Truth outside complete numerator inverse')
            for stream in streams:
                first,stop=fm.coefficient_inverse(which,c[:which],c[3],c[4],stream,budget)
                trials=set(range(m.rank(c[which])-16,m.rank(c[which])+17))
                trials.update([first,stop-1,first-1,stop])
                for rank in trials:
                    if not(fm.FIRST<=rank<fm.STOP):continue
                    test=list(c);test[which]=m.unrank(rank)
                    inputs=[stream['amplitude']]+[0]*which
                    state=fm.history_state(test,0,0,*stream['y'][:2])
                    exact=fm.render(test,inputs,state)[which]
                    cpu=int(kernel.render(test,inputs,state)[which])
                    inverse=fm.numerator_image(which,test[which],c[3],c[4],stream)
                    if exact!=cpu or exact!=inverse:raise AssertionError('Numerator map/true TDF2 graph/native mismatch')
                    if (exact==stream['y'][which+2])!=(first<=rank<stop):
                        raise AssertionError('Complete numerator inverse endpoint/neighbor mismatch')
                    endpoint_checks+=1
        known=(m.exact(c[3]),m.exact(c[4]));strip_count=0
        def checked_log(kind,row):
            nonlocal strip_count
            logs(kind,row)
            if kind=='strips':
                value=Q(row['u'])*known[0]+Q(row['w'])*known[1]
                if not(Q(row['lower'])<=value<=Q(row['upper'])):raise AssertionError('True denominator outside a necessary strip')
                strip_count+=1
        result=None;stop=None
        try:
            result=fm.identify(streams,checked_log)
            if c not in result['coefficients']:raise AssertionError('Truth missing from complete family')
        except fm.StopFamily as exc:
            if not exc.code.endswith('RESOURCE_CAP'):raise
            stop=dict(reason=exc.code,detail=exc.detail,complete_family_identification_proved=False)
        files=logs.close()
        if fm.render(c,[0]*512,reconstructed)==fm.render(c,[0]*512):
            raise AssertionError('Nonzero conditioned and literal-zero states collapsed')
        rows.append(dict(name=case['name'],known_coefficients=c,initial_state=initial,
            zero_input_prelude_outputs=prelude,reconstructed_state=list(reconstructed),
            exact_prelude_state_reconstruction=True,general_history_state_reconstruction=True,
            exact_native_full_tail_equal=True,all_scalar_mode_full_tail_equal=True,
            all_numerator_inverses_include_truth=True,numerator_endpoint_neighbor_graph_checks=endpoint_checks,
            necessary_strips_contain_truth=strip_count,complete_family=result,resource_stop=stop,
            conditioned_and_literal_zero_state_distinct=True,logs=files))
      zero_rows=[]
      for case in cases['signed_zero_controls']:
        c=[int(u,16) for u in case['coefficients_hex']]
        prelude,after=fm.advance(c,[0,0],(0,0))
        reconstructed=fm.history_state(c,0,0,*prelude)
        if reconstructed!=after:raise AssertionError('Signed-zero exact full-history state mismatch')
        exact=fm.render(c,[0],reconstructed);literal=fm.render(c,[0],(0,0))
        if list(map(int,kernel.render(c,[0],reconstructed)))!=exact or list(map(int,kernel.render(c,[0],(0,0))))!=literal:
            raise AssertionError('Signed-zero state/native graph mismatch')
        if case['name']=='negative_feedforward':
            if literal!=[0] or exact!=[0x80000000]:raise AssertionError('Literal and reconstructed signed-zero controls not distinguished')
        if case['name']=='positive_feedforward':
            if fm.zero_input_state(c[3],c[4],*prelude)==reconstructed:raise AssertionError('Normal-target shorthand mistaken for exact zero-state reconstruction')
        zero_rows.append(dict(name=case['name'],prelude=prelude,full_reconstructed_state=list(reconstructed),
            normal_target_shorthand_state=list(fm.zero_input_state(c[3],c[4],*prelude)),
            literal_output=literal,reconstructed_output=exact))
      boundary=[0,0x80000000,1,0x80000001,0x007fffff,0x807fffff,0x00800000,0x80800000,0x017fffff,0x817fffff,0x01ffffff,0x81ffffff]
      for model in MODEL_NAMES:
        for shift in (0,2,3,126):
            if list(map(int,kernel.scalar(boundary,shift,model)))!=[ftz.forward_float(word,shift,model) for word in boundary]:
                raise AssertionError('Boundary scalar mismatch')
      nk.verify_source();complete=all(row['complete_family'] is not None for row in rows)
      dump(out/'RESULTS.json',dict(status='PASS_SYNTHETIC_IMPLEMENTATION_CONTROLS' if complete else 'STOP_SYNTHETIC_COMPLETE_FAMILY_UNPROVED',
           all_required_controls_pass=complete,arithmetic_controls_pass=True,cases=rows,
           complete_family_identification_proved_all_cases=complete,signed_zero_state_controls=zero_rows,
           compiled_FZ_on_to_gradual_and_exact_restoration_probe=fp_probe,
           source_freeze_sha256=sha(HERE/'EXECUTOR-FROZEN-BEFORE.json'),FP_environments=kernel.environments,
           build_receipt_sha256=sha(nk.BUILD_DIR/'BUILD.json'),library_sha256=sha(nk.BUILD_DIR/'generic.dylib'),
           no_real_instrument_output_read=True,no_actual_extraction_authorized=True))
    except Exception as exc:
      dump(out/'FAILURE.json',dict(reason=repr(exc),traceback=traceback.format_exc(),completed_cases=rows,
           no_retry_or_widening=True,no_real_instrument_output_read=True));raise

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['build','synthetic','identify','score'])
    parser.add_argument('--go',required=True);parser.add_argument('--out');parser.add_argument('--early-dir');args=parser.parse_args()
    if args.stage=='build':nk.build(args.go)
    elif args.stage=='synthetic':synthetic(args.go)
    elif args.stage=='identify':
        if not args.out:parser.error('--out required')
        identify_actual(args.go,args.out)
    else:
        if not args.out or not args.early_dir:parser.error('--out and --early-dir required')
        score_actual(args.go,args.early_dir,args.out)
