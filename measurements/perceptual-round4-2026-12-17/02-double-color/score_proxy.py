from pathlib import Path
import sys,json,hashlib
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'shared'))
from perceptual import trial_scores
method=HERE.parent/'shared/perceptual.py'
(HERE/'PROXY-FREEZE.json').write_text(json.dumps({'method_sha256':hashlib.sha256(method.read_bytes()).hexdigest(),'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'before_proxy_scores':True,'no_candidate_change':True},indent=2)+'\n')
r=trial_scores(HERE/'trial')
print(json.dumps({k:v for k,v in r.items() if k!='rows'}))
