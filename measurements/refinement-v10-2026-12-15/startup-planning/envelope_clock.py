#!/usr/bin/env python3
"""Separate scalar-only update/apply clock discriminator on retained audio."""
import argparse
import json
from pathlib import Path
import sys

import numpy as np

sys.dont_write_bytecode=True
import bounded_identification_v2 as b

OUT=Path(__file__).resolve().parent
PRIOR=OUT/'BOUNDS-V2-RESULTS.json'
RELEASE=OUT/'RELEASE-RESULTS.json'


def files():
    return b.operands()|{str(Path(__file__)):b.sha(__file__),str(PRIOR):b.sha(PRIOR),str(RELEASE):b.sha(RELEASE)}


def freeze():
    b.write_new('CLOCK-FROZEN-BEFORE.json',{
        'files':files(),'root_authorization':'Parent approved additive separately frozen previous-sample envelope clock test, before attack fitting.',
        'purpose':'Existing-data conditional scalar discriminator only, no generated waveform or production candidate.',
        'hypotheses':{'H0_update_then_apply':'Current fixed double envelope with literal attack and unchanged release is updated from this sample level then applied.',
            'H1_apply_then_update':'Same zero initial state, detector/threshold/normalization and public negativepow; apply previous sample envelope, then update follower for next sample. No hybrid current-envelope gate or changed constants.'},
        'known_observation_before_freeze':'Reference and current R return1 together atlive1794; source previousR at1793<1. This suggests a possible boundary failure but does not replace all-point test.',
        'extent':'All frozen G4 full/half first4096 live frames; same all-float X preimages and scalar R constraints from exact G2 controls. Every eligible full/half point and all failures retained.',
        'counts':'Report all eligible points, full active union where observed source/reference R bounds<1, and previously declared release-only frames. Explicitly show903 and1793/1794/1795 when eligible.',
        'positive_control':'H0 current predictions/compatibility must exactly equal prior BOUNDS-V2 point bounds/flags; every H2 own current literal/double detector point must pass.',
        'no_changes':'No source retune, fitted primary gain, trimming/alignment/normalization, audio render/build, device or Git changes.'})


def analyze():
    lock=json.loads((OUT/'CLOCK-FROZEN-BEFORE.json').read_text());assert lock['files']==files()
    prior=json.loads(PRIOR.read_text());release=json.loads(RELEASE.read_text())
    release_frames={r['level']:set(r['release_frames']) for r in release['results']}
    groups={level:{role:{} for role in b.ROLES} for level in ['full','half']}
    for p in prior['points']:
        if p['hypothesis']=='current_literal/current_double_Gain':groups[p['level']][p['role']][p['live_frame']]=p
    summaries=[];details=[];examples=[]
    for level,roles in groups.items():
        base=np.abs(b.read('h2-arm64','G2',level)[b.PRE:b.PRE+b.COUNT])
        low,high,_=b.inverse_x(base)
        ratio=b.envelope_bounds(low,high,b.ATTACKS['current_literal'],'current_double_Gain')
        shifted=np.vstack([[0.,0.],ratio[:-1]])
        predictions={'H0_update_then_apply':b.range_words(ratio),'H1_apply_then_update':b.range_words(shifted)}
        active={n for points in roles.values() for n,p in points.items() if p['R_observation_bounds'][1]<1}
        for law,gains in predictions.items():
            for role,points in roles.items():
                bad=[];bad_active=[];bad_release=[]
                for n,p in points.items():
                    lo,hi=p['R_observation_bounds'];compatible=bool(gains[n,1]>=lo and gains[n,0]<=hi)
                    if law=='H0_update_then_apply':
                        assert list(map(float,gains[n]))==p['gain_model_bounds']
                        assert compatible==p['compatible']
                        if role=='h2-arm64':assert compatible
                    if not compatible:
                        bad.append(n)
                        if n in active:bad_active.append(n)
                        if n in release_frames[level]:bad_release.append(n)
                    point={'level':level,'role':role,'law':law,'live_frame':n,
                        'R_observation_bounds':[lo,hi],'ratio_model_bounds':list(map(float,(ratio if law.startswith('H0') else shifted)[n])),
                        'R_model_bounds':list(map(float,gains[n])),'compatible':compatible,
                        'active_union':n in active,'release_only':n in release_frames[level]}
                    details.append(point)
                    if n in [151,903,1793,1794,1795]:examples.append(point)
                row={'level':level,'role':role,'law':law,'eligible_points':len(points),'all_failed_frames':bad,
                    'active_eligible_points':sum(n in active for n in points),'active_failed_frames':bad_active,
                    'release_eligible_points':sum(n in release_frames[level] for n in points),'release_failed_frames':bad_release}
                summaries.append(row)
                print(level,role,law,'all',len(points)-len(bad),'/',len(points),'active',row['active_eligible_points']-len(bad_active),'/',row['active_eligible_points'],'release',row['release_eligible_points']-len(bad_release),'/',row['release_eligible_points'],flush=True)
    b.write_new('CLOCK-RESULTS.json',{'freeze_sha256':b.sha(OUT/'CLOCK-FROZEN-BEFORE.json'),
        'current_positive_control_matches_prior_all_points':True,'summary':summaries,'examples':examples,'points':details,
        'scope':'Retained-data scalar constraints only, not candidate audio or fresh validation.'})
    assert lock['files']==files()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['freeze','analyze']);args=parser.parse_args()
    freeze() if args.stage=='freeze' else analyze()
