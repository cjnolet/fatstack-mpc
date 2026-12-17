from pathlib import Path
import shutil,subprocess,json,hashlib
O=Path(__file__).resolve().parent/'actual-short-wake-integration/qa';O.mkdir(exist_ok=True)
repo=Path('/Users/cnolet/.codex/worktrees/fatstack-idle-wake-round2/fatstack-mpc');p=O/'project'
files=subprocess.check_output(['git','ls-files','mpc-skin','plugins','tools/test_model_v2.py'],cwd=repo,text=True).splitlines()
for f in files:
 d=p/f;d.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(repo/f,d)
candidate=O.parents[2]/'18-short-wake/final-bundle/candidate.cpp'
# candidate lives in sibling agent18 under common twenty root
candidate=O.parents[2]/'18-short-wake/final-bundle/candidate.cpp'
assert candidate.is_file(),candidate
shutil.copyfile(candidate,p/'plugins/Fatstack/src/Fatstack.cpp')
(O/'COPY-FROZEN-BEFORE.json').write_text(json.dumps({'source_sha256':hashlib.sha256(candidate.read_bytes()).hexdigest(),'files':{str(d.relative_to(O)):hashlib.sha256(d.read_bytes()).hexdigest() for d in p.rglob('*') if d.is_file()}},indent=2)+'\n')
