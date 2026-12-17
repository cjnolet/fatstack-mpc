from pathlib import Path
import sys,json,hashlib,shutil
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'shared'))
import runner
for name,h in json.loads((here/'PREBUILD-FREEZE.json').read_text())['files'].items():assert runner.sha(here/name)==h,name
assert (here/'H0.cpp').read_bytes()==(here.parent/'shared/baseline.cpp').read_bytes()
records=runner.datasets();assert len(records)==159 and all(r.get('golden') for r in records)
out=here/'trial';out.mkdir(exist_ok=True)
shutil.copyfile(__file__,out/'driver-frozen.py')
runner.trial(out,(here/'H1.cpp').read_text(),json.loads((here/'PROTOCOL-FROZEN.json').read_text()),records)
