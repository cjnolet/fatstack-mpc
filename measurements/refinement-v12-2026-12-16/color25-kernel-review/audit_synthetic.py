"""Independent OWN synthetic readback only; never imports/loads the executor."""
import hashlib, json, sys
from pathlib import Path
from fractions import Fraction as F
sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
KERNEL = OUT.parent/'color25-kernel'
sys.path.insert(0, str(OUT.parent/'color25-direct-audit'))
import exact_cells as m

def sha(p):
    with Path(p).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()
def read(p):
    return json.loads(Path(p).read_text())
def lines(p):
    return [json.loads(s) for s in Path(p).read_text().splitlines()]
def verify(d):
    for path, digest in d.items():
        assert sha(path) == digest, path
def mul(a,b):
    return m.round_word(m.rational(a)*m.rational(b), bool((a^b)>>31))
def fma(a,b,c):
    product=m.rational(a)*m.rational(b); add=m.rational(c)
    negative_zero = not product and not add and bool((a^b)>>31) and bool(c>>31)
    return m.round_word(product+add, negative_zero)
def step(c,x,x1,x2,y1,y2):
    t=mul(c[0],x)
    t=fma(c[1],x1,t);t=fma(c[2],x2,t)
    t=fma(c[3]^0x80000000,y1,t)
    return fma(c[4]^0x80000000,y2,t)
def render(c,A,y2,y1,count=512):
    x2=x1=0;out=[]
    for n in range(count):
        x=A if n==0 else 0
        y=step(c,x,x1,x2,y1,y2);out.append(y)
        x2,x1,y2,y1=x1,x,y1,y
    return out
def stable(a1,a2):
    a,b=m.rational(a1),m.rational(a2)
    return -1<b<1 and 1+a+b>0 and 1-a+b>0
def rows_for(name,kind):
    return lines(KERNEL/'executor-synthetic'/name/(kind+'.jsonl'))

decl=read(OUT/'DECLARED-BEFORE-SYNTHETIC-AUDIT.json');verify(decl['files'])
freeze=read(KERNEL/'EXECUTOR-FROZEN-BEFORE.json');verify(freeze['files'])
source_hash=sha(KERNEL/'EXECUTOR-FROZEN-BEFORE.json')
assert source_hash=='94b395398931411e6b85724c0fb0e41710314f322c3e684d9c0dfe9cfe7b1c7a'
go=read(KERNEL/'ROOT-SYNTHETIC-GO.json')
assert go['executor_freeze_sha256']==source_hash and go['allow_owned_synthetic_build_math'] is True and go['allow_reference_extraction'] is False
build_path=KERNEL/'executor-build-sysroot'/'BUILD.json';build=read(build_path)
library=build_path.parent/'generic.dylib'
expected=['/Library/Developer/CommandLineTools/usr/bin/clang++','-std=c++17','-O2','-ffp-contract=off','-fno-fast-math','-fno-associative-math','-shared','-dynamiclib','-nostdinc++','-isysroot','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1',str(KERNEL/'kernel.cpp'),'-o',str(library)]
assert build['command']==expected and build['returncode']==0 and not build['stdout'] and not build['stderr']
assert build['source_freeze_sha256']==source_hash and build['library_sha256']==sha(library)
result_path=KERNEL/'executor-synthetic'/'RESULTS.json';result=read(result_path)
assert result['source_freeze_sha256']==source_hash and result['build_receipt_sha256']==sha(build_path) and result['library_sha256']==sha(library)
assert result['all_required_controls_pass'] and result['complete_family_identification_proved_all_cases']
assert result['compiled_FZ_on_to_gradual_and_exact_restoration_probe']==[0,1<<24,1<<24,0,1<<24,0,0x00400000,1]
assert len(result['FP_environments'])==860 and all(x==[0,0,0] for x in result['FP_environments'])
assert result['no_real_instrument_output_read'] and result['no_actual_extraction_authorized']
cases=read(KERNEL/'SYNTHETIC-CASES.json');amplitudes=[int(x,16)for x in cases['amplitudes_hex']]
names=['positive_full.wav','negative_full.wav','positive_half.wav','negative_half.wav']
assert len(result['cases'])==len(cases['cases'])==2
reports=[];total_early=denominator_count=inverse_endpoint_checks=strip_count=0
for case,row in zip(cases['cases'],result['cases']):
    assert case['name']==row['name']
    c=[int(x,16)for x in case['coefficients_hex']];y2,y1=[int(x,16)for x in case['state_y_hex']]
    assert c==row['known_coefficients'] and stable(*c[3:]) and c[1]!=c[3]
    assert row['resource_stop'] is None
    assert all(row[k] for k in ['exact_native_full_tail_equal','all_scalar_mode_full_tail_equal','all_numerator_inverses_include_truth','conditioned_and_literal_zero_state_distinct'])
    verify(row['logs']);family=row['complete_family'];members=family['coefficients']
    assert len(members)==3 and c in members and len({tuple(x)for x in members})==3
    streams={name:{'A':A,'y':[y2,y1]+render(c,A,y2,y1)}for name,A in zip(names,amplitudes)}
    for member in members:
        assert len(member)==5 and stable(*member[3:])
        for name,s in streams.items():
            assert render(member,s['A'],y2,y1)==s['y'][2:]
            total_early+=512
    strips=rows_for(row['name'],'strips')
    assert len(strips)==row['necessary_strips_contain_truth']==4*509
    assert {(x['probe'],x['n'])for x in strips}=={(name,n)for name in names for n in range(3,512)}
    for item in strips:
        y=streams[item['probe']]['y'];n=item['n'];u,w=m.rational(y[n+1]),m.rational(y[n]);cell=m.cell(y[n+2]);E=m.two(-23)*abs(u)+m.two(-150)
        assert F(item['u'])==u and F(item['w'])==w
        assert [F(item['cell'][0]),F(item['cell'][1]),item['cell'][2],item['cell'][3]]==list(cell)
        assert F(item['first_RNE_error_bound'])==E and F(item['lower'])==-cell[1]-E and F(item['upper'])==-cell[0]+E
        value=m.rational(c[3])*u+m.rational(c[4])*w
        assert F(item['lower'])<=value<=F(item['upper'])
        strip_count+=1
    bounds=family['bounds'];r1,r2=bounds['a1_rank_halfopen'],bounds['a2_rank_halfopen']
    denoms=rows_for(row['name'],'denominators')
    assert len(denoms)==(r1[1]-r1[0])*(r2[1]-r2[0])==bounds['rectangle_pairs']==family['budget']['denominator_pairs']
    assert {(m.rank(x['a1']),m.rank(x['a2']))for x in denoms}=={(a,b)for a in range(*r1)for b in range(*r2)}
    survived=[]
    for item in denoms:
        a1,a2=item['a1'],item['a2'];first_bad=None
        if not stable(a1,a2):assert item['disposition']=='STRICT_STABILITY_FAIL';continue
        for name in names:
            y=streams[name]['y']
            for n in range(3,512):
                pred=fma(a2^0x80000000,y[n],mul(a1^0x80000000,y[n+1]))
                if pred!=y[n+2]:first_bad={'probe':name,'n':n,'predicted':pred,'observed':y[n+2]};break
            if first_bad:break
        if first_bad is None:
            assert item['disposition']=='NECESSARY_RECURRENCE_PASS';survived.append([a1,a2])
        else:assert item['disposition']=='FIXED_RECURRENCE_FAIL' and item['mismatch']==first_bad
        denominator_count+=1
    assert survived==[c[3:]] and family['budget']['recurrence_survivors']==1
    for item in rows_for(row['name'],'inverses'):
        which=item['coefficient'];s=streams[item['probe']];y=s['y'];A=s['A'];lo,hi=item['rank_halfopen']
        assert item['word_count']==hi-lo and 0<hi-lo<=4096
        for rank in {lo,hi-1,lo-1,hi}:
            if not 0x00800000<=rank<0xff800000:continue
            coeff=item['previous']+[m.from_rank(rank)]+[0]*(2-which)+[item['a1'],item['a2']]
            pred=step(coeff,[A,0,0][which],[0,A,0][which],[0,0,A][which],y[which+1],y[which])
            assert (pred==y[which+2])==(lo<=rank<hi)
            inverse_endpoint_checks+=1
    tuples=rows_for(row['name'],'tuples')
    assert [x['coefficients']for x in tuples]==members and all(x['disposition']=='EARLY_PASS' and x['mismatch']is None for x in tuples)
    assert family['budget']['full_tuples']==family['budget']['early_survivors']==3
    assert family['budget']['map_evaluations']<=1<<27 and len(denoms)<=1<<20
    reports.append({'case':row['name'],'members':3,'known_truth_present':True,'all_members_independently_exact_early':True,'complete_denominator_rectangle':len(denoms),'strips':len(strips),'resource_stop':False})
verify(decl['files']);verify(freeze['files'])
report={'status':'PASS_OWN_SYNTHETIC_IMPLEMENTATION_AUDIT','source_freeze_sha256':source_hash,
        'source_pins_verified':len(freeze['files']),'build_receipt_sha256':sha(build_path),'library_sha256':sha(library),
        'synthetic_results_sha256':sha(result_path),'declaration_sha256':sha(OUT/'DECLARED-BEFORE-SYNTHETIC-AUDIT.json'),
        'cases':reports,'independent_early_output_words_checked':total_early,'independent_exact_strips_checked':strip_count,
        'independent_denominator_dispositions_checked':denominator_count,'independent_numerator_endpoint_neighbor_checks':inverse_endpoint_checks,
        'compiled_FZ_control_report_verified':True,'all860_recorded_environments_gradual_and_no_error':True,
        'full_tail_CPU_exact_equality':'Producer receipt/source assertions verified; no second native library execution performed by reviewer.',
        'limits':'Owned declared synthetic vectors only; actual reference data/kernel outputs not opened. No actual coefficient search/extraction, DSP/plugin loading, rerender, source changes, or changed family bounds/caps. Root owns any later actual-data GO; success is conditional implementation evidence, not actual-model identity.',
        'actual_reference_extraction_authorized_by_reviewer':False}
with (OUT/'SYNTHETIC-AUDIT.json').open('x')as out:out.write(json.dumps(report,indent=2)+'\n')
print('SYNTHETIC_AUDIT_PASS',sha(OUT/'SYNTHETIC-AUDIT.json'),json.dumps(reports))
