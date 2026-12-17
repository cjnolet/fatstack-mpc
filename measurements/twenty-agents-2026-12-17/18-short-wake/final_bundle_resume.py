from pathlib import Path
import sys,json,subprocess,hashlib,shutil,ctypes
import numpy as np
from scipy.io import wavfile
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parent;O=R/'final-bundle';sys.path.insert(0,str(R.parent/'shared'));import runner
s=(O/'candidate.cpp').read_text()
runner.dump(O/'COMPILER-CORRECTION-FROZEN.json',{'before_first_successful_construction_or_audio_output':True,'change':'Include existing frozen trial header directory to resolve FastApproxMath.h; no source/hypothesis change. Initial failed compile retained.','files':{str(p):runner.sha(p) for p in [Path(__file__),R/'trial/build/H1/FastApproxMath.h',R/'final_bundle.py']}})
old=(O/'construction-compile.log').read_text();(O/'construction-compile-attempt1.log').write_text(old)
tail=(R/'final_bundle.py').read_text();tail=tail[tail.index("cmd=json.loads((R/'trial/BUILD.json')"):];tail=tail.replace("cmd=[q for q in cmd if q!='-dynamiclib'];","cmd=[q for q in cmd if q!='-dynamiclib'];cmd.insert(1,'-I'+str(R/'trial/build/H1'));")
exec(compile(tail,str(R/'final_bundle.py')+' resume','exec'))
