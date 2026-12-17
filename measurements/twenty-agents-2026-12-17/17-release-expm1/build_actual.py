from pathlib import Path
import subprocess,shutil,json,hashlib
O=Path(__file__).resolve().parent/'actual-short-wake-integration';ROOT=O.parents[1];cand=ROOT/'18-short-wake/final-bundle/candidate.cpp'
shutil.copyfile(cand,O/'H1/project/plugins/Fatstack/src/Fatstack.cpp')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
(O/'BUILD-FROZEN-BEFORE.json').write_text(json.dumps({'candidate_scalar_parity':str(ROOT/'18-short-wake/final-bundle/PARITY-BEFORE-TIMING.json'),'files':{str(p):sha(p) for p in O.rglob('*') if p.is_file()}},indent=2)+'\n')
bin=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin'); commands=[]
for label in ['H0','H1']:
 out=O/label;build=out/'build';project=out/'project/desktop'
 cmds=[[str(bin/'cmake'),'-S',str(project),'-B',str(build),'-G','Ninja','-DCMAKE_MAKE_PROGRAM='+str(bin/'ninja'),'-DCMAKE_BUILD_TYPE=Release','-DCMAKE_OSX_ARCHITECTURES=arm64','-DCMAKE_C_COMPILER=/usr/bin/clang','-DCMAKE_CXX_COMPILER=/usr/bin/clang++','-DJUCE_DIR=/Users/cnolet/Documents/New project 2/FATSTACK-build/JUCE','-DMPC_SDK_DIR=/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk'],[str(bin/'cmake'),'--build',str(build),'--target','FATSTACK_VST3','FatstackValidate','-j','6']]
 for i,cmd in enumerate(cmds):
  commands.append(cmd);(O/'BUILD-COMMANDS.json').write_text(json.dumps(commands,indent=2)+'\n');q=subprocess.run(cmd,text=True,capture_output=True);(out/f'build-{i}.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stdout+q.stderr
 print(label,'built',flush=True)
