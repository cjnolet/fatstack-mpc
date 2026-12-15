from pathlib import Path
import numpy as np,json,subprocess
from scipy.io import wavfile
root=Path('measurements/sample-accuracy-2026-12-14/linear')
folder=root/'impulse-input-44100';folder.mkdir(exist_ok=True)
n=4*44100
for amp in (.02,.2,.5):
 x=np.zeros((n,2),np.float32);x[22050,0]=amp;x[22050,1]=amp*.7
 wavfile.write(folder/f'impulse_{amp:g}.wav',44100,x)
plan=root/'impulse-plan-44100.json';plan.write_text(json.dumps({'cases':[{'name':'F0_C0_G0','parameters':{'0':0,'1':0,'2':.5}}]},indent=2)+'\n')
subprocess.run(['build-mac/FatstackRender_artefacts/Release/FatstackRender','--plugin','/Library/Audio/Plug-Ins/VST3/SausageFattener.vst3','--input',str(folder.resolve()),'--output',str((root/'impulse-reference-44100').resolve()),'--plan',str(plan.resolve()),'--sample-rate','44100','--block-size','128','--warmup-cycles','1'],check=True)
