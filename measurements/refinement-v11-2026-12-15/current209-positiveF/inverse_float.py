"""Complete float-stage inverse, adapted from frozen v10 owned engine.

Only the compressed-path makeup D becomes a supplied float array. No fitted
latent X/R, gain law evaluation, reference loading or results on import.
"""
import numpy as np
B=np.float32(1.1219635009765625);L=np.float32(1.011566162109375);C=np.float32(.9885520935058594)
R_MAX=np.float32(1.0001)
if float(R_MAX)>1.0001:R_MAX=np.nextafter(R_MAX,np.float32(0))
R_LAST=int(R_MAX.view(np.uint32))
def low_graph(x):
 with np.errstate(over='ignore',invalid='ignore'):return np.float32(np.float32(np.float32(np.asarray(x,np.float32)*B)*L)*C)
def strong_graph(x,r,D):
 with np.errstate(over='ignore',invalid='ignore'):
  a=np.float32(np.asarray(x,np.float32)*np.asarray(r,np.float32))
  return np.float32(np.float32(np.float32(a*np.asarray(D,np.float32))*L)*C)
def lower_bound(target,evaluate,sentinel,strict=False):
 target=np.asarray(target,np.float32);lo=np.zeros(target.shape,np.uint32);hi=np.full(target.shape,sentinel,np.uint32)
 for _ in range(32):
  active=lo<hi;mid=lo+(hi-lo)//2;v=evaluate(mid.view(np.float32))
  yes=((v>target) if strict else (v>=target))|(mid==sentinel)
  hi=np.where(active&yes,mid,hi).astype(np.uint32);lo=np.where(active&~yes,mid+1,lo).astype(np.uint32)
 assert np.all(lo==hi)
 return lo
def merge(xs):
 out=[]
 for a,b in sorted(xs):
  if out and a<=out[-1][1]+1:out[-1][1]=max(out[-1][1],b)
  else:out.append([int(a),int(b)])
 return out
def exact(strong,base,D):
 strong=np.asarray(strong,np.float32);base=np.asarray(base,np.float32);D=np.asarray(D,np.float32)
 assert strong.shape==base.shape==D.shape and strong.ndim==1
 assert np.isfinite(strong).all() and np.isfinite(base).all() and np.isfinite(D).all()
 assert np.all(strong>=0) and np.all(base>0) and np.all(D>0)
 first=lower_bound(base,low_graph,0x7f800000);after=lower_bound(base,low_graph,0x7f800000,True)
 counts=after.astype(np.uint64)-first.astype(np.uint64)
 assert np.all(counts>0) and np.all(counts<=4096),('UnchangedXpreimagecapacity',counts.tolist())
 points=np.repeat(np.arange(len(base)),counts.astype(int))
 words=np.concatenate([np.arange(a,z,dtype=np.uint32) for a,z in zip(first,after)]);x=words.view(np.float32)
 assert np.array_equal(low_graph(x).view(np.uint32),base[points].view(np.uint32))
 begin=lower_bound(strong[points],lambda r:strong_graph(x,r,D[points]),R_LAST+1)
 end=lower_bound(strong[points],lambda r:strong_graph(x,r,D[points]),R_LAST+1,True)
 unions=[[] for _ in base];latent=[[] for _ in base]
 for p,xword,a,z in zip(points,words,begin,end):
  if a<z and a<=R_LAST:
   last=min(int(z)-1,R_LAST);xx=np.uint32(xword).view(np.float32)
   assert strong_graph(xx,np.uint32(a).view(np.float32),D[p]).view(np.uint32)==strong[p].view(np.uint32)
   assert strong_graph(xx,np.uint32(last).view(np.float32),D[p]).view(np.uint32)==strong[p].view(np.uint32)
   unions[p].append([int(a),last]);latent[p].append({'X_word':int(xword),'R_words':[int(a),last]})
 return [{'X_words_half_open':[int(a),int(z)],'X_count':int(c),'R_word_union':merge(union),
  'R_word_count':sum(hi-lo+1 for lo,hi in merge(union)),'all_latent_X_R_intervals':xs}
  for a,z,c,union,xs in zip(first,after,counts,unions,latent)]
