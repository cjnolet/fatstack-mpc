from pathlib import Path
import sys,json,hashlib
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'shared'))
import runner
base=(HERE.parent/'shared/baseline.cpp').read_text()
assert hashlib.sha256(base.encode()).hexdigest()=='bebedec73e662b133d753cf9fd158788d7734a311f5c66e1614b392fe77102dd'
old='''        linearGain = db(parameters[4]);
        if(std::abs(sampleRate-44100.)<.5 || std::abs(sampleRate-48000.)<.5 || std::abs(sampleRate-96000.)<.5)
            linearGain=double(fatstackMath::decibels(1.f))*limiterUnityGain;'''
assert base.count(old)==1
candidate=base.replace(old,'        linearGain=double(fatstackMath::decibels(1.f))*limiterUnityGain;')
records=runner.datasets()
source=HERE.parent.parent/'fatstack-parallel-round2-20261217/sample-rates/RECORDS.json'
for r in json.loads(source.read_text()):
    q=dict(r)
    q['source_index']=r['index']
    q['id']='offrate/'+str(r['index'])+'/'+str(r['rate'])+'/'+r['case']+'/'+r['probe']
    q['cohort']='offrate-anchor' if r['anchor_control'] else 'offrate-test'
    q['case']={'name':r['case'],'parameters':dict(zip(['Output','Fatness','Color','Gain'],r['initial'])),'events':[]}
    records.append(q)
protocol={
 'hypothesis':'Use existing public active double(fatstackMath::decibels(1.f))*limiterUnityGain scalar at every rate instead of interpolated near-1dB calibration outside 44.1/48/96kHz.',
 'one_candidate_only':True,'baseline_raw_sha256':hashlib.sha256(base.encode()).hexdigest(),
 'unchanged':'HP coefficients, HP precision, Gain/Color/dynamics/limiter processing and smoothing',
 'known_selection':'All records already collected; prior sample-rate evidence motivated hypothesis. No independent validation claim.',
 'gates':['All 8 offanchor fullraw stereo RMS and max nonregressions','All 8 anchor control H0/H1 exact words','Exact H0 main114 golden parity','Every shared regression retained; no lost pass or worsened RMS/max'],
 'scoring':'Complete raw stereo, no fitting, alignment, normalization, trimming, or per-rate correction tables',
 'source_records':str(source),'source_records_sha256':runner.sha(source),
 'script_sha256':runner.sha(__file__)
}
result=runner.trial(HERE/'trial-complete',candidate,protocol,records)
