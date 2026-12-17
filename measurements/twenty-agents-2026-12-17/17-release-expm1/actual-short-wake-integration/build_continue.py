from pathlib import Path
import subprocess,json,os
O=Path(__file__).resolve().parent;bin=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin');commands=[]
sdk='/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk';flags='-isystem '+sdk+'/usr/include/c++/v1';env=os.environ.copy();env.update({'SDKROOT':sdk,'CXXFLAGS':flags,'OBJCXXFLAGS':flags})
(O/'BUILD-CONTINUATION-FROZEN.json').write_text(json.dumps({'reason':'Initial CLT juceaide bootstrap lacked libc++ headers. Fresh build2 with SDK sysroot and standard header path; source frozen unchanged.','environment_overrides':{k:env[k] for k in ['SDKROOT','CXXFLAGS','OBJCXXFLAGS']}},indent=2)+'\n')
for label in ['H0','H1']:
 out=O/label;build=out/'build2';project=out/'project/desktop'
 cmds=[[str(bin/'cmake'),'-S',str(project),'-B',str(build),'-G','Ninja','-DCMAKE_MAKE_PROGRAM='+str(bin/'ninja'),'-DCMAKE_BUILD_TYPE=Release','-DCMAKE_OSX_ARCHITECTURES=arm64','-DCMAKE_OSX_SYSROOT='+sdk,'-DCMAKE_C_COMPILER=/usr/bin/clang','-DCMAKE_CXX_COMPILER=/usr/bin/clang++','-DJUCE_DIR=/Users/cnolet/Documents/New project 2/FATSTACK-build/JUCE','-DMPC_SDK_DIR=/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk'],[str(bin/'cmake'),'--build',str(build),'--target','FATSTACK_VST3','FatstackValidate','-j','6']]
 for i,cmd in enumerate(cmds):
  commands.append(cmd);(O/'BUILD2-COMMANDS.json').write_text(json.dumps(commands,indent=2)+'\n');q=subprocess.run(cmd,env=env,text=True,capture_output=True);(out/f'build2-{i}.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stdout+q.stderr
 print(label,'built',flush=True)
