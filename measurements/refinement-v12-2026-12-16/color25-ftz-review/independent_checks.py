"""Independent rational nearest-neighbour FTZ scalar audit. No audio/output data."""
from pathlib import Path
from fractions import Fraction as Q
import hashlib,json,sys
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'color25-ftz-math'))
import ftz_math as f
m=f.m

def own_rn(x,negative_zero=False):
    x=Q(x);sign=0x80000000 if x<0 or(x==0 and negative_zero) else 0
    x=abs(x)
    if x==0:return sign
    assert x<=m.exact(0x7f7fffff)
    lo,hi=0,0x7f7fffff
    while lo<hi:
        mid=(lo+hi)//2
        if m.exact(mid)>=x:hi=mid
        else:lo=mid+1
    upper=lo
    if m.exact(upper)==x:return sign|upper
    lower=upper-1
    dl=x-m.exact(lower);du=m.exact(upper)-x
    word=lower if dl<du or(dl==du and not(lower&1)) else upper
    return sign|word

def own_forward_real(x,k,model,negative_zero=False):
    product=Q(x)*Q(1,1<<k)
    sign=0x80000000 if product<0 or(product==0 and negative_zero) else 0
    if model=='fz_before_rne' and abs(product)<Q(1,1<<126):return sign
    word=own_rn(product,bool(sign))
    if model=='fz_after_rne' and(word&0x7fffffff)<0x00800000:return sign
    return word

def own_forward(word,k,model,daz=False):
    if daz and(word&0x7fffffff)<0x00800000:word&=0x80000000
    return own_forward_real(m.exact(word),k,model,bool(word>>31))

def main():
    rows=[];checks=0
    def require(condition,label,details=None):
        nonlocal checks
        checks+=1
        if not condition:raise AssertionError((label,details))
    # Analytically derived exact cardinalities; no enumerated plateau/target data.
    expected={
      (2,3):{'gradual':(2,3),'fz_after_rne':(0x017ffffe,0x017fffff),'fz_before_rne':(0x017fffff,0x01800000)},
      (126,126):{'gradual':(0x33800000,0x33800001),'fz_after_rne':(0x3f7ffffe,0x3f7fffff),'fz_before_rne':(0x3f7fffff,0x3f800000)}}
    for shifts,models in expected.items():
      for sign in [0,0x80000000]:
        result=f.compatibility_pair(sign,sign,*shifts)
        for model,(last,count) in models.items():
          row=result['models'][model]
          endpoints=[sign|last,sign] if sign else [0,last]
          require(row['float_word_count']==count,'symbolic count',(shifts,sign,model,row))
          require(row['float_interval_endpoint_bits']==[endpoints],'symbolic endpoints',(shifts,sign,model,row))
          rows.append({'shifts':shifts,'sign':sign,'model':model,'count':count,'endpoints':endpoints})
    for pair in [(0,0x80000000),(0x80000000,0)]:
      require(not f.compatibility_pair(*pair)['surviving_models'],'oppositezero',pair)
    # Exact real RNE-cell endpoints and ties checked by independent nearest-neighbour RN.
    for word in [0,0x80000000,1,0x80000001,0x007fffff,0x807fffff,0x00800000,0x80800000,0x00800001,0x80800001,0x3f000000,0xbf000000]:
      for model in f.MODEL_IDS:
        cell=f.output_cell(word,model)
        if cell is None:
          require((word&0x7fffffff)<0x00800000 and(word&0x7fffffff)!=0 and model!='gradual','empty cell scope')
          continue
        lo,hi,lc,hc=cell
        for x in [lo,hi,(lo+hi)/2,lo-Q(1,1<<170),hi+Q(1,1<<170)]:
          inside=(x>lo or(x==lo and lc)) and(x<hi or(x==hi and hc))
          predicted=own_forward_real(x,0,model,bool(word>>31) if x==0 else False)
          require((predicted==word)==inside,'real cell boundary',(word,model,str(x),predicted,inside))
    # Both signs, all branch boundaries, Float rank endpoint completeness guards.
    words=set(range(9))
    for center in [0x00800000,0x01000000,0x01800000,0x02000000,0x3f800000]:
      words.update(range(center-4,center+5))
    words|={u|0x80000000 for u in list(words)}
    for word in sorted(words):
      for k,l in [(0,1),(1,2),(2,3),(3,4),(126,126)]:
        for source_model in f.MODEL_IDS:
          q=own_forward(word,k,source_model);e=own_forward(word,l,source_model)
          if abs(m.exact(q))>1 or abs(m.exact(e))>1:continue
          result=f.compatibility_pair(q,e,k,l)
          for model,row in result['models'].items():
            actual=own_forward(word,k,model)==q and own_forward(word,l,model)==e
            require(f.member(word,row['float_rank_intervals'])==actual,'sample membership',(word,k,l,q,e,model,row))
            for low,high in row['float_rank_intervals']:
              for rank,inside in [(low,True),(high,True),(low-1,False),(high+1,False)]:
                if not(f.FINITE_FIRST<=rank<f.FINITE_STOP):continue
                w=m.unrank(rank)
                actual=own_forward(w,k,model)==q and own_forward(w,l,model)==e
                require(actual==inside,'inverse endpoints+outside',(word,k,l,q,e,model,rank,inside,actual))
          for model in ['fz_after_rne','fz_before_rne']:
            require(own_forward(word,k,model)==own_forward(word,k,model,True),'DAZ identity',(word,k,model))
    only_gradual=set(f.compatibility_pair(1,0)['surviving_models'])
    only_fz=set(f.compatibility_pair(0x00800000,0)['surviving_models'])
    require(only_gradual=={'gradual'},'gradual-only synthetic')
    require(only_fz=={'fz_after_rne','fz_before_rne'},'FZ-only synthetic')
    require(not(only_gradual&only_fz),'global intersection rejects local mosaic')
    result={'status':'PASS','independent_checks':checks,'symbolic_zero_controls':rows,'global_model_counterexample':{'gradual_only':[1,0],'fz_only':[0x00800000,0]},'independent_RNE':'Exact rational nearest-neighbour binarysearch; no instrument_math.rn/cell reused in forward truth','no_audio_or_reference_output_or_native_data_read':True,'scope':'Synthetic scalar arithmetic only; no private mode/precision/state/linearity/coefficients claim.'}
    out=Path(__file__).parent/'INDEPENDENT-RESULTS.json'
    out.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'status':result['status'],'checks':checks,'result_sha256':hashlib.sha256(out.read_bytes()).hexdigest()}))

if __name__=='__main__':main()
