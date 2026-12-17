from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parent;cache={};rows=[]
for p in sorted(R.glob('*/**/*FROZEN*BEFORE*.json')):
 d=json.loads(p.read_text());files=d.get('files',{})
 if not isinstance(files,dict): continue
 changed=[]
 for name,h in files.items():
  if not isinstance(h,str):continue
  q=Path(name)
  if not q.is_absolute():q=p.parent/q
  if str(q) not in cache:cache[str(q)]=hashlib.sha256(q.read_bytes()).hexdigest() if q.exists() else None
  if cache[str(q)]!=h: changed.append(str(q))
 rows.append({'freeze':str(p.relative_to(R)),'files':len(files),'changed':changed})
(R/'AUDIT-FREEZES.json').write_text(json.dumps(rows,indent=2)+'\n');print(json.dumps(rows,indent=2))
