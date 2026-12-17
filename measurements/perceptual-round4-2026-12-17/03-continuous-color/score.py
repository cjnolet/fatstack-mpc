from pathlib import Path
import sys,hashlib,json
H=Path(__file__).resolve().parent;S=H.parent/'shared'
sys.path.insert(0,str(S))
import perceptual
paths=[Path(__file__),S/'perceptual.py',S.parent/'PERCEPTUAL-PROTOCOL.md',H/'candidate.cpp',H/'run.py',H/'trial'/'RESULTS.json']
(H/'PROXY-BEFORE.json').write_text(json.dumps({'before_proxy_execution':True,'files':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}},indent=2)+'\n')
r=perceptual.trial_scores(H/'trial')
print(json.dumps({k:v for k,v in r.items() if k!='rows'},indent=2))
