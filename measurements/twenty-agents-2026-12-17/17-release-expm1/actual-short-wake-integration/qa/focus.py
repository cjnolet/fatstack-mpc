from pathlib import Path
import subprocess,os,json,hashlib
O=Path(__file__).resolve().parent;sdk='/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk';env=os.environ.copy();env['SDKROOT']='/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk';(O/'short-audio').mkdir()
cmd=['clang++','-std=c++17','-O2','-ffp-contract=off','-fsanitize=address,undefined','-fno-omit-frame-pointer','-isystem',env['SDKROOT']+'/usr/include/c++/v1','-I'+sdk+'/framework',str(O/'short_parity.cpp'),str(O/'project/mpc-skin/tests/canonical_bridge.cpp'),'-o',str(O/'short_parity')]
files=[O/'short_parity.cpp',O/'focus.py',O/'project/plugins/Fatstack/src/Fatstack.cpp',O/'project/mpc-skin/plugins/Fatstack/src/FatstackCore.h',O/'project/mpc-skin/plugins/Fatstack/src/Fatstack.cpp',O/'project/mpc-skin/tests/canonical_bridge.cpp'];(O/'SHORT-PARITY-FROZEN-BEFORE.json').write_text(json.dumps({'scope':'24 complete stereo wrapper/raw parity cases;rates3xblocks2xprefixes2xfatsteps2; known declared32 wrapperdelay only; all raw output retained; no reference audio adjustment','command':cmd,'files':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}},indent=2)+'\n')
for label,command in [('compile',cmd),('execute',[str(O/'short_parity'),str(O/'short-audio')])]:
 q=subprocess.run(command,env=env,text=True,capture_output=True);(O/('short-'+label+'.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stdout+q.stderr
print(q.stdout)
