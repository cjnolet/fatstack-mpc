from pathlib import Path
import subprocess,shutil,json,hashlib
O=Path(__file__).resolve().parent/'actual-short-wake-integration';O.mkdir(exist_ok=True)
repo=Path('/Users/cnolet/.codex/worktrees/fatstack-idle-wake-round2/fatstack-mpc')
files=subprocess.check_output(['git','ls-files','plugins','desktop'],cwd=repo,text=True).splitlines()
for label in ['H0','H1']:
 p=O/label/'project';p.mkdir(parents=True)
 for f in files:
  d=p/f;d.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(repo/f,d)
(O/'TRACKED-MAIN-COPY.json').write_text(json.dumps({'head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip(),'files':{f:hashlib.sha256((repo/f).read_bytes()).hexdigest() for f in files}},indent=2)+'\n')
