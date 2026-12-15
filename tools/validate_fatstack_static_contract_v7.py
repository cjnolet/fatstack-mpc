#!/usr/bin/env python3
"""Actual frozen FATSTACK VST3 four-knob settled-history contract, no reference fit."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

import numpy as np
from scipy.io import wavfile

PROJECT=Path(__file__).resolve().parents[1]
OUT=PROJECT/'measurements/refinement-v7-2026-12-15/fatstack-static-contract'
PLUGIN=PROJECT/'dist/0.2.6/FATSTACK.vst3'
SOURCE=PROJECT/'measurements/refinement-v6-2026-12-15/candidate/Fatstack-v026.cpp'
SOURCE_SHA='c6f67baa4009195b02f52ef749c23173df394e5e8076b35b53e7954ca5ac9167'
BINARY_SHA='0a162d987e0995a6db562529514728681937e189944463c2c4b5874569120e24'
HOST=PROJECT/'measurements/refinement-v6-2026-12-15/unseen-full-plugin/frozen-host/FatstackRender'
RATES=(44100,48000,96000)
SEED=2026121591
FREQUENCIES=np.array([20,40,60,100,140,220,340,620,1060,1940,3460,6940,9980,14660,19980])
FINAL_SETS=((0,0,0,0),(0,0,11,-7),(-6,50,55,7),(0,100,100,0),(-3,13,27,-12),(6,80,88,12))
MINIMUM=(-24,0,0,-24)
MAXIMUM=(6,100,100,24)
HISTORIES=('static','from_all_min','from_all_max','cycled')
AFTER_SECONDS=(2,10,20)


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def dump(path,value):
    path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(value,indent=2,allow_nan=False)+'\n')


def normalized(plain):
    output,fatness,color,gain=plain
    return {'Output':(output+24)/30,'Fatness':fatness/100,'Color':color/100,'Gain':(gain+24)/48}


def program(rate):
    # Generate exactly one float32 period, then repeat its BYTES. Re-evaluating
    # sinusoids on a long time axis would not guarantee identical input windows.
    rng=np.random.default_rng(SEED);length=rate//20;time=np.arange(length)/rate
    phase=rng.uniform(0,2*np.pi,(len(FREQUENCIES),2));weight=1/np.sqrt(np.arange(1,len(FREQUENCIES)+1))
    waveform=np.zeros((length,2),float)
    for index,frequency in enumerate(FREQUENCIES):
        waveform[:,0]+=weight[index]*np.sin(2*np.pi*frequency*time+phase[index,0])
        waveform[:,1]+=weight[index]*(.71+.23*np.cos(index*.47))*np.sin(2*np.pi*frequency*time+phase[index,1])
    waveform=np.asarray(waveform*(.223/np.max(abs(waveform))),np.float32)
    count=round(24.25*rate)+17
    return np.tile(waveform,(int(np.ceil(count/length)),1))[:count].copy(),waveform


def prepare():
    if (OUT/'FROZEN-BEFORE.json').exists():raise FileExistsError(OUT)
    assert sha(SOURCE)==SOURCE_SHA
    binary=next((PLUGIN/'Contents/MacOS').iterdir());assert sha(binary)==BINARY_SHA
    OUT.mkdir(parents=True,exist_ok=True);input_records=[];cases=[]
    names=('Output_dB','Fatness_percent','Color_percent','Gain_dB')
    for index,final in enumerate(FINAL_SETS):
        for history in HISTORIES:
            if history=='static':initial=final;earlier=(final,final,final)
            elif history=='from_all_min':initial=MINIMUM;earlier=(MINIMUM,MINIMUM,MINIMUM)
            elif history=='from_all_max':initial=MAXIMUM;earlier=(MAXIMUM,MAXIMUM,MAXIMUM)
            else:initial=final;earlier=(MINIMUM,MAXIMUM,MINIMUM)
            cases.append({'name':f'set{index:02d}_{history}','set_index':index,'history':history,
                'requested_final':dict(zip(names,final)),'initial':initial,'earlier':earlier,
                'full_final_tuple_duplicates_minimum':final==MINIMUM,'full_final_tuple_duplicates_maximum':final==MAXIMUM,
                'coordinates_equal_minimum':[name for name,a,b in zip(names,final,MINIMUM) if a==b],
                'coordinates_equal_maximum':[name for name,a,b in zip(names,final,MAXIMUM) if a==b]})
    for rate in RATES:
        x,period=program(rate);folder=OUT/f'input-{rate}';folder.mkdir()
        path=folder/'continuous_periodic_stereo.wav';wavfile.write(path,rate,x)
        windows=[x[(4+after)*rate:(4+after)*rate+rate//4] for after in AFTER_SECONDS]
        assert all(np.array_equal(windows[0],v) for v in windows[1:])
        assert .18<=np.max(abs(x))<=.25 and np.isfinite(x).all()
        input_records.append({'rate':rate,'file':str(path.relative_to(OUT)),'sha256':sha(path),'frames':len(x),
            'period_frames':len(period),'period_audio_sha256':hashlib.sha256(period.tobytes()).hexdigest(),
            'peak':float(np.max(abs(x))),'rms':float(np.sqrt(np.mean(x.astype(float)**2))),
            'minimum_joint_stereo_magnitude':float(np.min(np.max(abs(period),axis=1))),
            'all_three_scored_input_windows_have_identical_audio_bytes':True})
        plan=[]
        for case in cases:
            values=list(case['earlier'])+[tuple(case['requested_final'][name] for name in names)]
            plan.append({'name':case['name'],'parameters':normalized(case['initial']),
                'events':[{'frame':round(seconds*rate),'parameters':normalized(value)} for seconds,value in zip((.75,1.5,2.25,4),values)]})
        dump(OUT/f'plan-{rate}.json',{'cases':plan})
    copied=OUT/'frozen-host/FatstackRender';copied.parent.mkdir();shutil.copy2(HOST,copied)
    files={str(SOURCE):SOURCE_SHA,str(binary):BINARY_SHA,str(copied):sha(copied),str(Path(__file__)):sha(Path(__file__))}
    for p in sorted(OUT.glob('plan-*.json')):files[str(p)]=sha(p)
    for r in input_records:files[str(OUT/r['file'])]=r['sha256']
    for name in ('SOURCE-SHA256.json','SHA256.json'):files[str(PLUGIN.parent/name)]=sha(PLUGIN.parent/name)
    dump(OUT/'FROZEN-BEFORE.json',{'purpose':'User-facing FATSTACK-only deterministic settled response for all four knobs; not a Sausage Fattener/reference fit.',
        'candidate_source_sha256':SOURCE_SHA,'actual_binary_sha256':BINARY_SHA,'actual_plugin':str(PLUGIN),
        'copied_host':str(copied),'seed':SEED,'frequencies_hz':FREQUENCIES.tolist(),'rates':RATES,'block_size':128,
        'renderings':72,'input_records':input_records,'cases':cases,'final_event_seconds':4,
        'settled_windows':{'after_final_seconds':AFTER_SECONDS,'duration_seconds':.25,'input_period_seconds':.05,
            'contract':'Compare same-position complete raw windows against static-history output; no gain fit/alignment or phase correction. Retain whole24.25s+17frame WAVs.'},
        'acceptance':'Every one of162 nonstatic history/window comparisons must have maximum absolute stereo error≤1e-6FS. Also report exact samples, RMS, signed level differences and tone differences without fitting.',
        'endpoint_duplicate_note':'No full final tuple equals the all-min or all-max tuple; per-coordinate endpoint duplications are explicitly listed.',
        'histories':'static(final throughout); allmin; allmax; cycled(final→min@.75→max@1.5→min@2.25→final@4). All four parameters are explicitly sent at every common event, including noops.',
        'no_reference_plugin_audio':True,'no_source_model_or_device_changes':True,'files':files})
    print('Frozen 72 actual-render cases before outputs; all scored input windows are byte-identical',flush=True)


def check():
    lock=json.loads((OUT/'FROZEN-BEFORE.json').read_text())
    for name,digest in lock['files'].items():assert sha(name)==digest,name
    return lock


def render():
    lock=check()
    for rate in RATES:
        destination=OUT/f'actual-fatstack-{rate}'
        if destination.exists():raise FileExistsError(destination)
        destination.mkdir()
    def one(rate):
        destination=OUT/f'actual-fatstack-{rate}'
        command=[lock['copied_host'],'--plugin',lock['actual_plugin'],'--input',str(OUT/f'input-{rate}'),
            '--output',str(destination),'--plan',str(OUT/f'plan-{rate}.json'),'--sample-rate',str(rate),'--block-size','128']
        with (OUT/f'render-{rate}.log').open('w') as f:subprocess.run(command,stdout=f,stderr=subprocess.STDOUT,check=True)
        return {'rate':rate,'command':command,'outputs':{str(p.relative_to(OUT)):sha(p) for p in sorted(destination.rglob('*.wav'))}}
    with ThreadPoolExecutor(max_workers=3) as pool:runs=list(pool.map(one,RATES))
    check();assert sum(len(r['outputs']) for r in runs)==72
    dump(OUT/'RENDER-PROVENANCE.json',{'frozen_before_sha256':sha(OUT/'FROZEN-BEFORE.json'),'runs':runs})
    print('Rendered all 72 frozen FATSTACK histories; no reference plugin was loaded',flush=True)


def ordered(x):
    bits=x.view(np.uint32).astype(np.uint64)
    return np.where(bits&0x80000000,0xffffffff-bits,bits+0x80000000).astype(np.int64)


def metrics(x,static):
    difference=x.astype(float)-static.astype(float);rms=float(np.sqrt(np.mean(x.astype(float)**2)));baseline=float(np.sqrt(np.mean(static.astype(float)**2)))
    n,ch=map(int,np.unravel_index(np.argmax(abs(difference)),difference.shape))
    return {'raw_max_error_fs':float(np.max(abs(difference))),'raw_rmse_fs':float(np.sqrt(np.mean(difference*difference))),
        'exact_stereo_samples':int(np.count_nonzero(x==static)),'stereo_samples':int(x.size),
        'maximum_float_ulp_distance_including_near_zero':int(np.max(abs(ordered(x)-ordered(static)))),
        'rms_level_difference_db':float(20*np.log10(max(rms,1e-300)/max(baseline,1e-300))),
        'static_rms_fs':baseline,'history_rms_fs':rms,'worst_relative_frame':n,'worst_channel':ch,
        'passes_1e_minus6':bool(np.max(abs(difference))<=1e-6)}


def tones(x,static,rate):
    a=np.fft.rfft(x.astype(float),axis=0)*(2/len(x));b=np.fft.rfft(static.astype(float),axis=0)*(2/len(static));rows=[]
    for frequency in FREQUENCIES:
        index=int(round(frequency*len(x)/rate))
        for channel in (0,1):
            av,bv=a[index,channel],b[index,channel]
            rows.append({'frequency_hz':int(frequency),'channel':channel,'static_peak_amplitude_fs':float(abs(bv)),
                'history_peak_amplitude_fs':float(abs(av)),'complex_amplitude_difference_fs':float(abs(av-bv)),
                'level_difference_db':float(20*np.log10(abs(av)/abs(bv))) if abs(av)>0 and abs(bv)>0 else None,
                'phase_difference_degrees':float(np.angle(av/bv,deg=True)) if abs(av)>0 and abs(bv)>0 else None})
    return rows


def analyze():
    lock=check();output=OUT/'RESULTS.json'
    if output.exists():raise FileExistsError(output)
    provenance=json.loads((OUT/'RENDER-PROVENANCE.json').read_text());assert provenance['frozen_before_sha256']==sha(OUT/'FROZEN-BEFORE.json')
    for run in provenance['runs']:
        for path,digest in run['outputs'].items():assert sha(OUT/path)==digest,path
    rows=[];evolution=[];complete=[]
    for rate in RATES:
        for index,final in enumerate(FINAL_SETS):
            path=OUT/f'actual-fatstack-{rate}/set{index:02d}_static/continuous_periodic_stereo.wav'
            sr,baseline=wavfile.read(path);assert sr==rate and np.isfinite(baseline).all()
            static_windows={after:baseline[(4+after)*rate:(4+after)*rate+rate//4] for after in AFTER_SECONDS}
            for history in HISTORIES:
                path=OUT/f'actual-fatstack-{rate}/set{index:02d}_{history}/continuous_periodic_stereo.wav'
                sr,audio=wavfile.read(path);assert sr==rate and audio.shape==baseline.shape and audio.dtype==np.float32 and np.isfinite(audio).all()
                complete.append({'rate':rate,'set_index':index,'history':history,'file':str(path.relative_to(OUT)),
                    'file_sha256':sha(path),'audio_sha256':hashlib.sha256(audio.tobytes()).hexdigest(),
                    'frames':len(audio),'complete_peak_fs':float(np.max(abs(audio)))})
                windows={after:audio[(4+after)*rate:(4+after)*rate+rate//4] for after in AFTER_SECONDS}
                for after in AFTER_SECONDS:
                    row={'rate':rate,'set_index':index,'requested_final_plain':list(final),'history':history,
                        'seconds_after_final':after,'absolute_start_frame':(4+after)*rate,'frames':rate//4,
                        **metrics(windows[after],static_windows[after])}
                    row['tone_differences']=tones(windows[after],static_windows[after],rate);rows.append(row)
                for first,last in ((2,10),(10,20)):
                    evolution.append({'rate':rate,'set_index':index,'history':history,'comparison_after_seconds':[first,last],
                        **metrics(windows[last],windows[first]),
                        'scope':'Within-history evolution is separate from cross-history contract; input windows are byte-identical.'})
    meaningful=[r for r in rows if r['history']!='static'];assert len(meaningful)==162 and len(complete)==72
    summaries=[]
    for rate in (None,)+RATES:
        for after in (None,)+AFTER_SECONDS:
            selected=[r for r in meaningful if(rate is None or r['rate']==rate)and(after is None or r['seconds_after_final']==after)]
            summaries.append({'rate':rate,'seconds_after_final':after,'comparisons':len(selected),
                'passes_1e_6':sum(r['passes_1e_minus6'] for r in selected),
                'worst_raw_max_error_fs':max(r['raw_max_error_fs'] for r in selected),
                'mean_raw_rmse_fs':float(np.mean([r['raw_rmse_fs'] for r in selected])),
                'exact_window_pairs':sum(r['exact_stereo_samples']==r['stereo_samples'] for r in selected),
                'exact_samples':sum(r['exact_stereo_samples'] for r in selected),'samples':sum(r['stereo_samples'] for r in selected),
                'maximum_absolute_level_difference_db':max(abs(r['rms_level_difference_db']) for r in selected)})
    check();dump(output,{'scope':lock['purpose'],'acceptance':lock['acceptance'],
        'contract_pass':all(r['passes_1e_minus6'] for r in meaningful),'all_actual_recordings':complete,
        'summaries':summaries,'cross_history_windows':rows,'within_history_evolution':evolution,
        'limits':['Finite all-knob/rate/history regression, not universal mathematical proof.',
            'Static-self windows are retained but excluded from the162 meaningful comparisons.',
            'Within-history temporal drift is reported separately; cross-history compares identical absolute input/time windows.',
            'No reference-plugin equivalence or perceptual exact-match claim.']})
    with (OUT/'cross-history-windows.csv').open('w') as f:
        fields=[k for k in rows[0] if k not in ('tone_differences','requested_final_plain')]
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader()
        for row in rows:writer.writerow({k:row[k] for k in fields})
    print(json.dumps({'contract_pass':all(r['passes_1e_minus6'] for r in meaningful),'summary':summaries[0]},indent=2),flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('command',choices=('prepare','render','analyze'));args=parser.parse_args()
    {'prepare':prepare,'render':render,'analyze':analyze}[args.command]()


if __name__=='__main__':main()
