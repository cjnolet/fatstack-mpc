#!/usr/bin/env python3
"""Post-primary distances of already-frozen scalar outputs; no new math model."""
import hashlib
import json
import math
from pathlib import Path
import struct
import sys

OUT=Path(__file__).resolve().parent
INPUT=OUT.parent/'power-operation-order/POINTS-INPUT.json'
VARIANTS=['H0','H1','H2','H3','H4']
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def dump(name,obj):
    with(OUT/name).open('x')as f:f.write(json.dumps(obj,indent=2,allow_nan=False)+'\n')
def value(u):return struct.unpack('<f',struct.pack('<I',u))[0]

def freeze():
    files=[Path(__file__),INPUT,OUT/'RATIO-EVALUATIONS.json',OUT/'RESULTS.json',OUT/'FROZEN-BEFORE-BUILD.json',OUT/'MANIFEST.json']
    dump('DISTANCE-DIAGNOSTIC-DECLARATION.json',{'status':'POST_PRIMARY_DIAGNOSTIC_BEFORE_DISTANCE_AGGREGATES',
        'purpose':'Quantify magnitudes left outside necessary observed reduction bounds using only fixed scalar word outputs. No additional function evaluation, source/audio model, refit or variant.',
        'population':'Reference role/full input: all4072eligible existing points, and subset1631 with original H0 compatible=false. No masking of any eligible point.',
        'distance':'For each already-enumerated gain float word g and observed interval[lo,hi], d(g)=max(lo-g,0,g-hi). Per point distance=min over all enumerated output gain words, plus literal1 only where the fixed original unity branch permits it.',
        'units':'Dimensionless compressor reduction gain. This is not an audio-sample FS error, exact hidden reduction recovery, or primary whole-plugin score.',
        'aggregates':'Mean distance; RMS distance=sqrt(mean(distance^2)); maximum distance, plus exact improve/regress/tie counts against H0 for the same fixed population. No fitted alignment/gain/correction.',
        'trace':'Retain full and half reference903points if present, all existing observation/model bounds and all five existing word sets/distances.',
        'decision':'Original near-full-closure gate remains failed. This diagnostic cannot promote a candidate or silently change that gate; root may separately decide whether a new frozen whole-model partial-improvement study is worthwhile.',
        'files':{str(p):sha(p)for p in files}})
    print('diagnostic_declaration_sha256',sha(OUT/'DISTANCE-DIAGNOSTIC-DECLARATION.json'))

def analyze():
    plan=read(OUT/'DISTANCE-DIAGNOSTIC-DECLARATION.json')
    for p,h in plan['files'].items():assert sha(p)==h,p
    points=read(INPUT)['points'];table={r['ratio_word']:r['output_gain_words']for r in read(OUT/'RATIO-EVALUATIONS.json')['rows']}
    def one(p):
        lo,hi=p['R_observation_bounds'];details={}
        for k,name in enumerate(VARIANTS):
            words={0x3f800000}if p['include_unity_branch']else set();words.update(table[u][k]for u in p['ratio_float_words']);words=sorted(words);values=[value(u)for u in words]
            distances=[max(lo-g,0.,g-hi)for g in values];distance=min(distances)
            details[name]={'output_gain_words':words,'output_gain_values':values,'output_gain_hex':[g.hex()for g in values],
                           'min_distance_to_observed_interval':distance,'distance_hex':distance.hex()}
        return details
    rows=[];traces=[]
    for index,p in enumerate(points):
        if p['role']!='reference':continue
        if p['level']=='full':
            details=one(p);rows.append({'point_input_index':index,'live_frame':p['live_frame'],'original_H0_failed':not p['compatible'],
                'distances':[details[name]['min_distance_to_observed_interval']for name in VARIANTS]})
        if p['live_frame']==903:
            traces.append({k:p[k]for k in['level','role','live_frame','eligible_channels','R_observation_bounds','ratio_model_bounds','ratio_float_words','include_unity_branch']}|
                          {'R_observation_bounds_hex':[float(v).hex()for v in p['R_observation_bounds']],
                           'ratio_model_bounds_hex':[float(v).hex()for v in p['ratio_model_bounds']],
                           'variants':one(p)})
    assert len(rows)==4072 and sum(r['original_H0_failed']for r in rows)==1631
    summaries=[]
    for label,population in [('all4072_full_reference',rows),('original1631_H0_failures',[r for r in rows if r['original_H0_failed']])]:
        for k,name in enumerate(VARIANTS):
            distances=[r['distances'][k]for r in population];baseline=[r['distances'][0]for r in population]
            summaries.append({'population':label,'variant':name,'points':len(population),
                'distance_mean':math.fsum(distances)/len(distances),'distance_RMS':math.sqrt(math.fsum(d*d for d in distances)/len(distances)),
                'distance_max':max(distances),'distance_improve_vs_H0':sum(a<b for a,b in zip(distances,baseline)),
                'distance_regress_vs_H0':sum(a>b for a,b in zip(distances,baseline)),
                'distance_tie_vs_H0':sum(a==b for a,b in zip(distances,baseline)),
                'zero_distance_points':sum(d==0 for d in distances)})
    for p,h in plan['files'].items():assert sha(p)==h,p
    dump('DISTANCE-DIAGNOSTIC.json',{'status':'POST_PRIMARY_DISTANCE_DIAGNOSTIC_ONLY_NO_NEW_CLOSURE_GATE',
        'declaration_sha256':sha(OUT/'DISTANCE-DIAGNOSTIC-DECLARATION.json'),
        'units':'Dimensionless reduction gain, conditional observed-interval distance; not raw audio FS error.',
        'variants':VARIANTS,'summaries':summaries,'full_reference_point_distances':rows,'live903_reference_traces':traces,
        'original_primary_gate':'FAILED: only74of1631originalfullfailuresclosed;1557remain. Unchanged.',
        'no_new_math_outputs_audio_source_or_constant_changes':True})
    for s in summaries:print(json.dumps(s),flush=True)
    for t in traces:print('903',json.dumps(t),flush=True)
    print('distance_results_sha256',sha(OUT/'DISTANCE-DIAGNOSTIC.json'))

if __name__=='__main__':{'freeze':freeze,'analyze':analyze}[sys.argv[1]]()
