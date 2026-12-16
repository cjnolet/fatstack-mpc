#!/usr/bin/env python3
"""Prepare deterministic identification inputs/plans only; never loads DSP."""
import hashlib,json,shutil,sys
from pathlib import Path
sys.dont_write_bytecode=True
import numpy as np
from scipy.io import wavfile
OUT=Path(__file__).resolve().parent
BASE=OUT.parents[2]
RATES=[44100,48000,96000]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,v):
    data=json.dumps(v,indent=2,allow_nan=False)+'\n'
    with Path(p).open('x') as f:f.write(data)
def main():
    assert not (OUT/'JOBS.json').exists() and not (OUT/'renders').exists()
    jobs=[];inputs=[]
    for rate in RATES:
        prefix=((8*rate+255)//256)*256;live=2*rate;tail=round(.25*rate)
        assert prefix%256==0 and (prefix//128)%2==0
        n=np.arange(live)
        right_sign=np.array([1,1,-1,-1],np.float32)[n%4]
        left_sign=np.array([1,1,-1,1,-1,-1,1,-1],np.float32)[n%8]
        for gain_name,gain,left_amp,base_amp,pulse_amp in [
                ('G0',.5,2.**-10,2.**-4,2.),
                ('G36',1.,2.**-16,2.**-10,2.**-5)]:
            name=f'r{rate}-{gain_name}'
            folder=OUT/'inputs'/name;folder.mkdir(parents=True)
            amp=np.full(live,base_amp,np.float32)
            pulse_start=round(.4*rate);pulse_end=round(.6*rate)
            amp[pulse_start:pulse_end]=pulse_amp
            strong=np.zeros((prefix+live+tail,2),np.float32)
            strong[prefix:prefix+live,0]=left_sign*np.float32(left_amp)
            strong[prefix:prefix+live,1]=right_sign*amp
            low=strong.copy();low[:,1]*=np.float32(1/32)
            assert strong[:,0].tobytes()==low[:,0].tobytes()
            assert (low[:,1]*np.float32(32)).tobytes()==strong[:,1].tobytes()
            for probe,a in [('strong.wav',strong),('low.wav',low)]:
                path=folder/probe;assert not path.exists();wavfile.write(path,rate,a)
                rr,xx=wavfile.read(path);assert rr==rate and xx.tobytes()==a.tobytes()
                inputs.append({'job':name,'probe':probe,'file':str(path),'sha256':sha(path),
                    'raw_audio_sha256':hashlib.sha256(a.tobytes()).hexdigest(),
                    'frames':len(a),'rate':rate,'peak_fs':float(np.max(np.abs(a)))})
            own={'name':'F0_C0','parameters':{'Output':float(np.float32(.8)),'Fatness':0.,'Color':0.,'Gain':gain}}
            reference={'name':'F0_C0','parameters':{'0':0.,'1':0.,'2':gain}}
            own_path=OUT/f'plan-own-{name}.json';reference_path=OUT/f'plan-reference-{name}.json'
            dump(own_path,{'cases':[own]});dump(reference_path,{'cases':[reference]})
            windows=[['prefix',0,prefix],['startup_and_precondition',prefix,prefix+round(.3*rate)],
                ['settled_before_pulse',prefix+round(.3*rate),prefix+pulse_start],
                ['strong_key_pulse',prefix+pulse_start,prefix+pulse_end],
                ['release',prefix+pulse_end,prefix+round(1.75*rate)],
                ['late_baseline',prefix+round(1.75*rate),prefix+live],
                ['zero_input_tail',prefix+live,prefix+live+tail]]
            jobs.append({'name':name,'gain_name':gain_name,'gain_normalized':gain,'rate':rate,'block':128,
                'prefix_frames':prefix,'live_frames':live,'tail_frames':tail,'frames':len(strong),
                'input':str(folder),'own_plan':str(own_path),'reference_plan':str(reference_path),
                'own_case':own,'reference_case':reference,'probes':['strong.wav','low.wav'],
                'live_pulse_frames':[pulse_start,pulse_end],'phase_windows':windows,
                'denominator_window':[prefix+round(.3*rate),prefix+live],
                'scaling_guard_windows':[[prefix+round(.3*rate),prefix+pulse_start],
                                         [prefix+round(1.75*rate),prefix+live]],
                'left_amplitude':left_amp,'right_baseline_amplitude':base_amp,'right_pulse_amplitude':pulse_amp})
    dump(OUT/'JOBS.json',{'jobs':jobs,'conditions_per_role':12,'native_outputs':12,'actual_outputs':24})
    dump(OUT/'INPUTS.json',{'new_inputs_only':True,'files':inputs,
        'right_carrier':[1,1,-1,-1],'left_carrier':[1,1,-1,1,-1,-1,1,-1],
        'left_identical_strong_low_bytes':True,'right_low_exact_strong_div32':True,
        'prefix_positive_zero':True,'tail_positive_zero':True})
    source=BASE/'measurements/refinement-v9-2026-12-15/gain-parameter-candidate/native209-build'
    dst=OUT/'source-snapshot';dst.mkdir()
    for name in ['model.cpp','bridge.cpp','FastApproxMath.h','FloatGainMapping.h','LICENSE']:
        shutil.copy2(source/name,dst/name)
    shutil.copytree(source/'framework',dst/'framework')
    assert sha(dst/'model.cpp')=='094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b'
    print(json.dumps({'prepared_input_wavs':12,'jobs':6,'no_DSP_or_plugin_output':True}))
if __name__=='__main__':main()

