from pathlib import Path
import subprocess,json,time
O=Path(__file__).resolve().parent;W=O.parents[1];B=W/'FATSTACK-build';Z=B/'mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin';logs=[]
def run(cmd,name):
 t=time.time();q=subprocess.run([str(x) for x in cmd],capture_output=True,text=True);(O/(name+'.log')).write_text(q.stdout+q.stderr);logs.append({'command':[str(x) for x in cmd],'returncode':q.returncode,'seconds':time.time()-t});(O/'WRAPPER-BUILD.json').write_text(json.dumps(logs,indent=2));return q.returncode
if run([Z/'cmake','-S',O/'project/desktop','-B',O/'wrapper-build','-G','Ninja','-DCMAKE_MAKE_PROGRAM='+str(Z/'ninja'),'-DCMAKE_BUILD_TYPE=Release','-DJUCE_DIR='+str(B/'JUCE'),'-DMPC_SDK_DIR='+str(B/'mpc-plugin-builder-sdk')],'configure')==0:
 if run([Z/'cmake','--build',O/'wrapper-build','--target','FATSTACK_VST3','WideStateCheck','--parallel','3'],'compile')==0:run([O/'wrapper-build/WideStateCheck_artefacts/Release/WideStateCheck'],'state-check')
