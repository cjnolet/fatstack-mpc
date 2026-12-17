from pathlib import Path
import json,gzip,hashlib
R=Path(__file__).resolve().parent;rows=[json.loads(l) for l in (R/'PREVIOUS-ARRAY-COMPRESSION.jsonl').read_text().splitlines()];seen={};out=[]
for r in rows:
 p=Path(r['gzip']);st=p.stat();inode=(st.st_dev,st.st_ino)
 if inode not in seen:
  with gzip.open(p,'rb') as f:raw=f.read()
  seen[inode]=(hashlib.sha256(raw).hexdigest(),len(raw),hashlib.sha256(p.read_bytes()).hexdigest())
 h,n,ch=seen[inode];assert h==r['original_sha256'] and n==r['original_bytes'],str(p)
 out.append({'original_path':r['original'],'gzip_path':str(p),'original_sha256':h,'original_bytes':n,'current_gzip_sha256':ch})
(R/'STORAGE-RECOVERY-FINAL.json').write_text(json.dumps({'all_original_array_payloads_preserved':True,'paths':len(out),'unique_inodes':len(seen),'original_logical_bytes':sum(x['original_bytes'] for x in out),'files':out},indent=2)+'\n')
print({'paths':len(out),'unique_inodes':len(seen),'all_original_array_payloads_preserved':True})
