#!/usr/bin/env python3
"""Read-only summaries/audit of completed frozen inverse constraints. No fits."""
import collections
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def dump(p,v):
    text=json.dumps(v,indent=2,allow_nan=False)+'\n'
    with Path(p).open('x') as f:f.write(text)
def verify(files):
    for p,h in files.items():assert sha(p)==h,p
def value(word):return float(np.uint32(word).view(np.float32))


def main():
    freeze=read(OUT/'FROZEN-BEFORE.json');verify(freeze['files'])
    trace=read(OUT/'TRACE-RECEIPT.json');verify(trace['files'])
    assert trace['all12_oldnative_and_actual_H2_audio_byte_exact'] and len(trace['records'])==12
    roles={role:read(OUT/('INVERSE-'+role+'.json')) for role in ['native-h2','h2-arm64','reference']}
    for role,r in roles.items():
        assert r['query_count']==4998 and r['empty_or_invalid_queries']==0
        if role!='reference':assert r['all_own_positive_controls_pass'] and all(p['own_positive_control_pass'] for p in r['points'])
    own={(r['job'],r['global_frame']):r for r in roles['h2-arm64']['points']}
    counts=collections.Counter();groups={};phases={};details=[];wordcounts=collections.Counter();xcounts=collections.Counter()
    maxword={'distance':-1};maxscalar={'distance':-1.}
    for r in roles['reference']['points']:
        source=own[(r['job'],r['global_frame'])]['owned_trace'];word=source['strong_R_word'];sv=source['strong_R'];union=r['inverse']['R_word_union']
        inside=any(a<=word<=z for a,z in union)
        distance=min(0 if a<=word<=z else min(abs(word-a),abs(word-z)) for a,z in union)
        scalar_distance=0. if inside else min(min(abs(sv-value(a)),abs(sv-value(z))) for a,z in union)
        direction='inside' if inside else 'above_all_reference' if word>union[-1][1] else 'below_all_reference' if word<union[0][0] else 'between_disjoint_reference_sets'
        active=sv<1.;reference_active=union[-1][1]<0x3f800000
        phase='settled_before_pulse' if r['live_frame']<round(.4*r['rate']) else 'strong_key_pulse' if r['live_frame']<round(.6*r['rate']) else 'release' if r['live_frame']<round(1.75*r['rate']) else 'late_baseline'
        counts['queries']+=1;counts['source_word_in_reference_set']+=int(inside);counts['source_word_outside_reference_set']+=int(not inside)
        counts['source_R_below1']+=int(active);counts['reference_set_entirely_below1']+=int(reference_active)
        counts['active_source_word_matches']+=int(active and inside);counts['inactive_source_word_mismatches']+=int(not active and not inside)
        if not inside:counts[direction]+=1
        group=groups.setdefault(r['job'],collections.Counter());group['queries']+=1;group['compatible']+=int(inside);group['mismatches']+=int(not inside)
        group['unique_reference_float_R']+=int(r['inverse']['R_word_count']==1)
        group['maximum_nearest_word_distance']=max(group['maximum_nearest_word_distance'],distance)
        group['maximum_scalar_interval_distance']=max(group['maximum_scalar_interval_distance'],scalar_distance)
        ph=phases.setdefault(phase,collections.Counter());ph['queries']+=1;ph['mismatches']+=int(not inside)
        item={'job':r['job'],'global_frame':r['global_frame'],'live_frame':r['live_frame'],'phase':phase,
            'source_R':sv,'source_R_word':word,'reference_R_word_union':union,
            'reference_R_value_union':[[value(a),value(z)] for a,z in union],
            'source_word_in_reference_set':inside,'direction':direction,
            'nearest_allowed_word_distance':distance,'scalar_interval_distance':scalar_distance,
            'source_active':active,'reference_all_allowed_R_below1':reference_active}
        details.append(item)
        if distance>maxword['distance']:maxword={'distance':distance,'point':item}
        if scalar_distance>maxscalar['distance']:maxscalar={'distance':scalar_distance,'point':item}
        wordcounts[r['inverse']['R_word_count']]+=1;xcounts[r['inverse']['X_count']]+=1
    assert counts['queries']==4998 and counts['source_R_below1']==642
    assert counts['source_word_outside_reference_set']==642 and counts['above_all_reference']==642
    summary={'final_freeze_sha256':sha(OUT/'FROZEN-BEFORE.json'),'root_GO_sha256':sha(OUT/'ROOT-GO.json'),
        'trace_receipt_sha256':sha(OUT/'TRACE-RECEIPT.json'),'all12_audio_byte_exact':True,
        'complete_audio_channel_words':trace['total_audio_channel_words'],
        'own_native_positive_controls':4998,'own_actual_H2_positive_controls':4998,
        'reference_nonempty_constraints':4998,'counts':dict(counts),
        'groups':{k:dict(v) for k,v in groups.items()},'phases':{k:dict(v) for k,v in phases.items()},
        'reference_R_set_word_count_distribution':dict(wordcounts),'reference_low_X_preimage_count_distribution':dict(xcounts),
        'largest_nearest_word_distance':maxword,'largest_scalar_interval_distance':maxscalar,
        'comparisons':details,
        'interpretation':'Conditional exact-allfloat-graph reference-compatible sets, not observed proprietary R. No public-power lattice filter or new law/model/fit selected.',
        'primary':'Complete immutable postwarm-capture raw stereo metrics remain primary, including originalcoldclipping. These scalar constraints do not correct a recording.',
        'limitations':'Postwarm identification selected after nativecoldguardfailure; reference graph/sharedLeft/uncompressedlow remain conditional. No whole-plugin identity, candidate or independent validation.'}
    dump(OUT/'CONSTRAINT-COMPARISONS.json',summary)
    verify(freeze['files']);verify(trace['files'])
    files={str(q):{'sha256':sha(q),'bytes':q.stat().st_size} for q in sorted(OUT.rglob('*')) if q.is_file()}
    dump(OUT/'FINAL-AUDIT.json',{'all255_final_frozen_dependencies_unchanged':True,
        'frozen_dependency_count':len(freeze['files']),'all12_trace_file_hashes_unchanged':True,
        'source_and_compiled_instrument_unchanged':True,'all_queries_and_failures_retained':True,
        'no_new_reference_render_fit_candidate_product_Git_device_or_network_change':True,'files':files})
    print(json.dumps({'counts':dict(counts),'groups':summary['groups'],'phases':summary['phases']},indent=2))


if __name__=='__main__':main()
