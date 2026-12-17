from pathlib import Path
import gzip,hashlib,json,os
R=Path('/Users/cnolet/Documents/New project 2/fatstack-twenty-round2-20261217')
J=Path(__file__).resolve().parent/'PREVIOUS-ARRAY-COMPRESSION.jsonl'
seen={}
for line in J.read_text().splitlines():
 rec=json.loads(line);q=Path(rec['gzip'])
 if q.exists():seen.setdefault(rec['original_sha256'],q)
saved=0;count=0
for p in sorted(R.rglob('*.npy')):
 q=p.with_name(p.name+'.gz');tmp=q.with_name(q.name+'.temporary');assert not q.exists(),q
 
 if tmp.exists():tmp.rename(tmp.with_name(tmp.name+'.interrupted'))
 raw=p.read_bytes();h=hashlib.sha256(raw).hexdigest()
 if h in seen:
  os.link(seen[h],tmp)
 else:
  with gzip.open(tmp,'wb',compresslevel=3) as f:f.write(raw)
 with gzip.open(tmp,'rb') as f:assert hashlib.sha256(f.read()).hexdigest()==h
 if tmp.stat().st_size>=len(raw):tmp.unlink();continue
 os.replace(tmp,q);seen.setdefault(h,q)
 rec={'original':str(p),'gzip':str(q),'original_sha256':h,'original_bytes':len(raw),'gzip_bytes':q.stat().st_size,'gzip_sha256':hashlib.sha256(q.read_bytes()).hexdigest()}
 with J.open('a') as f:f.write(json.dumps(rec)+'\n');f.flush();os.fsync(f.fileno())
 p.unlink();saved+=len(raw)-q.stat().st_size;count+=1
 if count%500==0:print(json.dumps({'files':count,'saved_bytes':saved}),flush=True)
print(json.dumps({'files':count,'saved_bytes':saved}),flush=True)
