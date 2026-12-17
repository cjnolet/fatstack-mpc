from pathlib import Path
import hashlib, json, subprocess, datetime
OUT=Path(__file__).resolve().parent
REPOS={
 'requested':Path('/Users/cnolet/fatstack-mpc'),
 'canonical':Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK'),
}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def capture():
 data={}
 for label,p in REPOS.items():
  files={str(f.relative_to(p)):sha(f) for folder in ['plugins','desktop','mpc-skin/plugins','docs'] for f in (p/folder).rglob('*') if f.is_file() and not any(s in f.parts for s in ['build','dist','.git','__pycache__'])}
  data[label]={'path':str(p),'head':subprocess.check_output(['git','-C',str(p),'rev-parse','HEAD'],text=True).strip(),'status':subprocess.check_output(['git','-C',str(p),'status','--porcelain'],text=True),'files':files}
 return data
if __name__=='__main__':
 import sys
 if sys.argv[1:] == ['freeze']:
  dest=OUT/'SESSION-BASELINE.json'
  assert not dest.exists()
  dest.write_text(json.dumps({'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'repositories':capture(),'experiments':['color-targets','dynamics-precision','color-scheduling','limiter-shaping','startup-recovery'],'parallel_worker_limit':3,'requested_workers':5,'execution':'Two overlapping waves; independent owned workspaces, shared read-only baseline and reference captures.'},indent=2)+'\n')
 else:
  old=json.loads((OUT/'SESSION-BASELINE.json').read_text())['repositories']; now=capture()
  result={label:{'head_unchanged':v['head']==old[label]['head'],'status_unchanged':v['status']==old[label]['status'],'changed_or_removed':[p for p,h in old[label]['files'].items() if v['files'].get(p)!=h],'added':[p for p in v['files'] if p not in old[label]['files']],'verified_files':len(v['files'])} for label,v in now.items()}
  (OUT/'SOURCE-AUDIT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
