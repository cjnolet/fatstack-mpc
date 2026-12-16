"""Independent validation of a completed frozen failure; no search or model changes."""
import hashlib, json, sys
from fractions import Fraction as F
from pathlib import Path
import numpy as np
from scipy.io import wavfile
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;K=OUT.parent/'color25-kernel';DATA=OUT.parent/'color25-direct-ftz';RUN=K/'executor-actual-early'
sys.path.insert(0,str(OUT.parent/'color25-ftz-audit'))
import independent_ftz as im
m=im.m
NAMES=['positive_full.wav','negative_full.wav','positive_half.wav','negative_half.wav']
AMPLITUDES=[0x37000000,0xb7000000,0x36800000,0xb6800000]
def sha(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())
def lines(p):return [json.loads(x)for x in Path(p).read_text().splitlines()]
def verify(d):
    for path,value in d.items():assert sha(path)==value,path
def mul(a,b):return m.round_word(m.rational(a)*m.rational(b),bool((a^b)>>31))
def fma(a,b,c):
    x=m.rational(a)*m.rational(b);y=m.rational(c)
    negative_zero=not x and not y and bool((a^b)>>31)and bool(c>>31)
    return m.round_word(x+y,negative_zero)
def clip(poly,A,B,C):
    if not poly:return []
    result=[];start=poly[-1];s=A*start[0]+B*start[1]-C
    for end in poly:
        e=A*end[0]+B*end[1]-C
        if (s<=0)!=(e<=0):
            weight=s/(s-e)
            point=tuple(start[j]+weight*(end[j]-start[j])for j in [0,1])
            if not result or point!=result[-1]:result.append(point)
        if e<=0 and(not result or end!=result[-1]):result.append(end)
        start,s=end,e
    if len(result)>1 and result[0]==result[-1]:result.pop()
    return result
def wav(p,frames):
    rate,a=wavfile.read(p)
    assert rate==96000 and a.dtype==np.float32 and a.shape==(frames,2)and np.isfinite(a).all()
    return a.view(np.uint32)

decl=read(OUT/'ACTUAL-FAILURE-AUDIT-DECLARED-BEFORE.json');verify(decl['files'])
freeze=read(K/'EXECUTOR-FROZEN-BEFORE.json');verify(freeze['files'])
go=read(K/'ROOT-DATA-GO.json');assert go['executor_freeze_sha256']==sha(K/'EXECUTOR-FROZEN-BEFORE.json')
assert go['allow_reference_extraction']and go['all_successor_physical_causal_gates_pass']and go['independent_causal_audit_pass']
assert go['physical_freeze_sha256']==sha(DATA/'FROZEN-BEFORE.json')
assert go['stage_authorized'].startswith('identify only;')
verify(go['causal_gate_receipts']);verify(go['reference_WAV_sha256']);assert len(go['reference_WAV_sha256'])==24
failure=read(RUN/'IDENTIFICATION-FAILURE.json');verify(failure['logs'])
assert failure['status']=='STOP_NO_COMPLETE_FAMILY_LOCK'and failure['reason']=='EMPTY_EXACT_EARLY_FAMILY'
assert failure['completed_histories']=={}and failure['all_partial_dispositions_preserved']and failure['no_retry_widening_or_RMS_winner']
assert failure['detail']==dict(map_evaluations=0,denominator_pairs=1,stable_pairs=1,recurrence_survivors=0,full_tuples=0,early_survivors=0)
assert not(RUN/'EARLY-MODEL-LOCK.json').exists()
assert not(RUN/'inverses.jsonl').exists()and not(RUN/'tuples.jsonl').exists()
job=next(j for j in read(DATA/'JOBS.json')['jobs']if j['name']=='main-cold')
physical=read(DATA/'FROZEN-BEFORE.json')['files'];models=go['global_scalar_models'];assert set(models)==set(im.MODELS)
streams={};observed_pairs={};count=0
lift_rows=lines(RUN/'early_lift_indices.jsonl');bykey={(x['probe'],x['n']):x for x in lift_rows}
assert len(lift_rows)==len(bykey)==4*514 and all(x['history']=='cold'for x in lift_rows)
for name,A in zip(NAMES,AMPLITUDES):
    path=Path(job['input'])/name;assert sha(path)==physical[str(path)]
    raw=wav(path,job['frames']);onset=job['onset']
    assert int(raw[onset,0])==A and np.all(raw[:onset,0]==0)and np.all(raw[onset+1:,0]==0)
    arrays=[wav(DATA/'renders/reference'/job['name']/scalar/name,job['frames'])for scalar in ['quarter','eighth']]
    y=[]
    for n in range(-2,512):
        q,e=[int(a[onset+n,0])for a in arrays];assert m.normal(q)and m.normal(e)
        pair=im.pair(q,e);words=set()
        for model in models:
            inverse=pair['models'][model]['Float_preimage'];assert inverse['count']==1
            words.add(int(inverse['first_word'],16))
        assert len(words)==1;word=words.pop();row=bykey[name,n];key=f'{q:08x}/{e:08x}'
        assert row['pair']==key and row['word']==word
        y.append(word);observed_pairs[name,n]=(q,e);count+=1
    streams[name]=y
strips=lines(RUN/'strips.jsonl');assert len(strips)==4*509
assert [(x['probe'],x['n'])for x in strips]==[(name,n)for name in NAMES for n in range(3,512)]
poly=[(F(-2),F(1)),(F(2),F(1)),(F(0),F(-1))]
for row in strips:
    assert row['history']=='cold';y=streams[row['probe']];n=row['n'];u,w=m.rational(y[n+1]),m.rational(y[n]);cell=m.cell(y[n+2]);E=m.two(-23)*abs(u)+m.two(-150)
    assert F(row['u'])==u and F(row['w'])==w and [F(row['cell'][0]),F(row['cell'][1]),row['cell'][2],row['cell'][3]]==list(cell)
    lower,upper=-cell[1]-E,-cell[0]+E
    assert F(row['first_RNE_error_bound'])==E and F(row['lower'])==lower and F(row['upper'])==upper
    poly=clip(clip(poly,u,w,upper),-u,-w,-lower)
    assert set(poly)=={(F(x),F(y))for x,y in row['polygon']}and poly
bounds_rows=lines(RUN/'bounds.jsonl');assert len(bounds_rows)==1;bounds=bounds_rows[0]
assert set(poly)=={(F(x),F(y))for x,y in bounds['polygon']}
intervals=[(min(x[j]for x in poly),max(x[j]for x in poly))for j in [0,1]]
ranges=[(im.first_rank(lo,False),im.first_rank(hi,True))for lo,hi in intervals]
assert [[str(lo),str(hi)]for lo,hi in intervals]==[bounds['a1_interval'],bounds['a2_interval']]
assert [list(r)for r in ranges]==[bounds['a1_rank_halfopen'],bounds['a2_rank_halfopen']]
assert all(b-a==1 for a,b in ranges)and bounds['rectangle_pairs']==1
a1,a2=[m.from_rank(r[0])for r in ranges];a,b=m.rational(a1),m.rational(a2)
assert -1<b<1 and 1+a+b>0 and 1-a+b>0
denoms=lines(RUN/'denominators.jsonl');assert len(denoms)==1;denom=denoms[0]
assert denom['a1']==a1 and denom['a2']==a2 and denom['history']=='cold'and denom['disposition']=='FIXED_RECURRENCE_FAIL'
first=None
for name in NAMES:
    y=streams[name]
    for n in range(3,512):
        prediction=fma(a2^0x80000000,y[n],mul(a1^0x80000000,y[n+1]))
        if prediction!=y[n+2]:first=dict(probe=name,n=n,predicted=prediction,observed=y[n+2]);break
    if first:break
assert first==denom['mismatch']and first['n']==134
q,e=observed_pairs[first['probe'],first['n']]
first.update(absolute_file_frame=job['onset']+first['n'],predicted_hex=f'{first["predicted"]:08x}',observed_hex=f'{first["observed"]:08x}',ordered_Float_word_distance=abs(m.rank(first['predicted'])-m.rank(first['observed'])),lifted_Float_absolute_error_FS=abs(m.value(first['predicted'])-m.value(first['observed'])),observed_quarter_hex=f'{q:08x}',observed_eighth_hex=f'{e:08x}')
verify(decl['files']);verify(freeze['files']);verify(failure['logs'])
report={'status':'PASS_INDEPENDENT_AUDIT_OF_DECLARED_FAMILY_FAILURE','reason':'EMPTY_EXACT_EARLY_FAMILY',
        'declaration_sha256':sha(OUT/'ACTUAL-FAILURE-AUDIT-DECLARED-BEFORE.json'),
        'source_freeze_sha256':sha(K/'EXECUTOR-FROZEN-BEFORE.json'),'root_identification_GO_sha256':sha(K/'ROOT-DATA-GO.json'),
        'producer_failure_sha256':sha(RUN/'IDENTIFICATION-FAILURE.json'),'all24_reference_hashes_and_all_causal_receipts_verified':True,
        'independent_unique_normal_lifts_checked':count,'all_role_global_models_agree_on_each_lift':True,
        'independent_exact_strip_and_polygon_replays':len(strips),'full_closed_Jury_start_and_strict_stability_verified':True,
        'full_necessary_Float_denominator_rectangle_count':1,'unique_denominator_words':[a1,a2],
        'first_recurrence_mismatch':first,'numerator_map_evaluations':0,'numerator_tuples_considered':0,
        'early_model_lock_exists':False,'silent_first_family_attempted':False,'tail_scoring_or_model_selection_performed':False,
        'scope':'Excludes the fixed stable five-independent-Float DFI/FMA graph with literal plus-zero inter-impulse inputs, observed nonzero two-sample prestate and no added forcing, conditional on the declared uniquely lifted Float-coordinate hypothesis. It does not reject all Color models, prove private Float state/coefficient identity, or establish sonic identity.',
        'no_new_search_bound_change_candidate_model_amendment_or_rerender_by_auditor':True,
        'all_failures_and_unattempted_histories_retained':True,'further_search_or_scoring_authorized_by_auditor':False}
with(OUT/'ACTUAL-FAILURE-AUDIT.json').open('x')as out:out.write(json.dumps(report,indent=2)+'\n')
print('ACTUAL_FAILURE_AUDIT_PASS',sha(OUT/'ACTUAL-FAILURE-AUDIT.json'),json.dumps(first))
