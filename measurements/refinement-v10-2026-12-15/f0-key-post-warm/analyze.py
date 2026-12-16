#!/usr/bin/env python3
"""Separate post-warm descriptive queries; complete raw scores retain cold failures."""
import sys
sys.dont_write_bytecode=True
import numpy as np
import driver as d
def output_interval(value):
    x=np.float32(abs(value))
    low=(float(x)+float(np.nextafter(x,np.float32(0))))*.5
    high=(float(x)+float(np.nextafter(x,np.float32(np.inf))))*.5
    return low,high
def gain_query(strong,low,frame,guard_valid,phase,offset):
    a,b=strong[frame,0],low[frame,0]
    row={'frame':frame,'phase':phase,'sample_offset':offset,'strong_left':float(a),'low_left':float(b),
         'pair_guards_pass':guard_valid,'precision_model':'Conditional scalar/final-float-round-only interval; no proprietary-state observation.'}
    if a==0 or b==0 or np.signbit(a)!=np.signbit(b):
        return row|{'status':'Incompatible zero/sign for positive scalar model','interval':None,'informative':False}
    al,ah=output_interval(a);bl,bh=output_interval(b)
    if bl<=0:return row|{'status':'Unbounded denominator','interval':None,'informative':False}
    interval=[al/bh,ah/bl]
    status='Conditional reduction interval' if interval[1]<.999 else 'Nearunity/uninformative'
    if not guard_valid:status='Guard-failed: '+status
    return row|{'status':status,'interval':interval,'informative':bool(guard_valid and interval[1]<.999)}
def main():
    d.check();d.go('analyze');d.verify_native()
    for role in d.ROLES:d.verify_role(role)
    protocol=d.read(d.OUT/'PROTOCOL.json');actual=[];intervals=[];pair_reports={}
    for role in ['native-h2']+d.ROLES:pair_reports[role]=d.pair_guards(role)
    for row in d.records():
        ref=d.load(d.path('reference',row),row);own=d.load(d.path('h2-arm64',row),row)
        phases=[]
        for name,lo,hi in row['phase_windows']:
            phases.append({'phase':name,'frames':[lo,hi],'raw_stereo':d.metric(own[lo:hi],ref[lo:hi]),
                'left_witness':d.metric(own[lo:hi,0:1],ref[lo:hi,0:1])})
        actual.append({'key':row['key'],'job':row['name'],'probe':row['probe'],'rate':row['rate'],
            'Gain_normalized':row['gain_normalized'],'complete_raw_stereo':d.metric(own,ref),
            'complete_left_witness':d.metric(own[:,0:1],ref[:,0:1]),'phases':phases})
    for j in d.jobs():
        for role in ['native-h2']+d.ROLES:
            strong=d.load(d.path(role,dict(j,key=j['name']+'/F0_C0/strong.wav')),j)
            low=d.load(d.path(role,dict(j,key=j['name']+'/F0_C0/low.wav')),j)
            guard=next(x for x in pair_reports[role]['rows'] if x['job']==j['name'])['all_pass']
            queries=[]
            for phase,live_event,field in [
                ('attack',j['live_pulse_frames'][0],'attack_sample_offsets_after_pulse_start'),
                ('release',j['live_pulse_frames'][1],'release_sample_offsets_after_pulse_end')]:
                for offset in protocol['conditional_gain_identification'][field]:
                    frame=j['prefix_frames']+live_event+offset
                    assert j['prefix_frames']<=frame<j['prefix_frames']+j['live_frames']
                    queries.append(gain_query(strong,low,frame,guard,phase,offset))
            intervals.append({'role':role,'job':j['name'],'queries':queries,
                'all_queries_retained':True,'exact_power_inverse_or_parameter_fit_performed':False})
    summary={'recordings':12,'primary':'Full original-position stereo includingprefix/startup/tail.',
      'passes_1e_minus6':sum(r['complete_raw_stereo']['passes_1e_minus6'] for r in actual),
      'whole_record_byte_exact':sum(r['complete_raw_stereo']['byte_exact'] for r in actual),
      'worst_maximum_fs':max(r['complete_raw_stereo']['max_abs_error_fs'] for r in actual),
      'mean_recording_rms_fs':float(np.mean([r['complete_raw_stereo']['rmse_fs'] for r in actual]))}
    d.dump(d.OUT/'RESULTS.json',{'status':'POST_WARM_IDENTIFICATION_REUSED_NATIVE_NOT_CANDIDATE_PROMOTION',
      'original_cold_instrument_failed':True,
      'original_cold_failure_sha256':d.sha(d.OLD/'NATIVE-FAILURE.json'),
      'conditional_window_live_seconds':[.3,2.],
      'full_primary_stereo_is_untrimmed':True,
      'frozen_before_sha256':d.sha(d.OUT/'FROZEN-BEFORE.json'),
      'reused_native_receipt_sha256':d.sha(d.OUT/'REUSED-NATIVE-CONTROLS.json'),
      'role_receipts_sha256':{r:d.sha(d.OUT/('RENDER-'+r+'.json')) for r in d.ROLES},
      'summary':summary,'complete_and_phase_metrics':actual,'pair_guards':pair_reports,
      'conditional_gain_queries':intervals,'no_fit_no_new_candidate':True,
      'limitations':protocol['limits'],
      'scalar_precision_limitation':protocol['conditional_gain_identification']['scope']})
    print(summary)
if __name__=='__main__':main()

