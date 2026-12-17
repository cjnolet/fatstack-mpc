from pathlib import Path
import json,gzip,hashlib,os
R=Path(__file__).resolve().parent
rows=[json.loads(l) for l in (R/'PREVIOUS-ARRAY-COMPRESSION.jsonl').read_text().splitlines()];seen={};count=0;saved=0
for r in rows:
 p=Path(r['gzip']);key=r['original_sha256']
 if not p.exists():continue
 if key not in seen:seen[key]=p;continue
 q=seen[key]
 if p.stat().st_ino==q.stat().st_ino:continue
 with gzip.open(p,'rb') as f:assert hashlib.sha256(f.read()).hexdigest()==key
 with gzip.open(q,'rb') as f:assert hashlib.sha256(f.read()).hexdigest()==key
 tmp=p.with_name(p.name+'.hardlink');os.link(q,tmp);size=p.stat().st_size
 os.replace(tmp,p);count+=1;saved+=size
 with (R/'PREVIOUS-ARRAY-DEDUPLICATION.jsonl').open('a') as f:f.write(json.dumps({'path':str(p),'same_payload_as':str(q),'original_sha256':key,'original_gzip_sha256':r['gzip_sha256'],'current_gzip_sha256':hashlib.sha256(p.read_bytes()).hexdigest()})+'\n')
print({'duplicate_arrays_hardlinked':count,'saved_bytes':saved})
