from pathlib import Path
import hashlib,json,os
R=Path('/Users/cnolet/Documents/New project 2/fatstack-twenty-agents-20261217');J=Path(__file__).resolve().parent/'EARLIER-ARRAY-DEDUPLICATION.jsonl';seen={};saved=0;count=0
for p in sorted(R.rglob('*.npy')):
 if not p.is_file():continue
 h=hashlib.sha256(p.read_bytes()).hexdigest();key=(p.stat().st_size,h)
 if key not in seen:seen[key]=p;continue
 q=seen[key]
 if p.stat().st_ino==q.stat().st_ino:continue
 assert hashlib.sha256(q.read_bytes()).hexdigest()==h
 tmp=p.with_name(p.name+'.dedup-link');assert not tmp.exists();os.link(q,tmp)
 record={'path':str(p),'same_payload_as':str(q),'bytes':key[0],'sha256':h,'operation':'atomic hardlink replacement, exact bytes unchanged'}
 with J.open('a') as f:f.write(json.dumps(record)+'\n');f.flush();os.fsync(f.fileno())
 saved+=p.stat().st_blocks*512;os.replace(tmp,p);count+=1
 if count%1000==0:print({'duplicates':count,'estimated_bytes_freed':saved},flush=True)
print({'duplicates':count,'estimated_bytes_freed':saved},flush=True)
