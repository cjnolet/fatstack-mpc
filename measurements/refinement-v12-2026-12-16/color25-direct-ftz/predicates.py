"""Frozen causal/word predicates. No renderer loads; no selected floor or correction."""
import sys
from functools import lru_cache
from fractions import Fraction as Q
import numpy as np
import prepare as p
sys.path.insert(0,str(p.MATH))
import instrument_math as m
sys.path.insert(0,str(p.FTZ))
import ftz_math as fm

def activity(a,begin,end,scale=1.):
    assert begin%64==0
    quiet=maximum=0;chunks=[]
    for start in range(begin,end,64):
        stop=min(start+64,end);peak=float(np.max(np.abs(a[start:stop].astype(np.float64)*scale)))
        hot=peak>p.THRESHOLD;quiet=0 if hot else quiet+stop-start;maximum=max(maximum,quiet)
        chunks.append({'begin':start,'end':stop,'peak_FS':peak,'hot':hot,'quiet_frames':quiet})
    return {'begin':begin,'end':end,'scale':scale,'longest_quiet_frames':maximum,'chunks':chunks}
def trailing(a,begin,end):
    quiet=0
    for stop in range(end,begin,-64):
        start=max(begin,stop-64)
        if not np.max(np.abs(a[start:stop].astype(float)))<p.THRESHOLD:break
        quiet+=stop-start
    return quiet
def signs(j):
    out=np.zeros(p.LENGTH,np.int8)
    for c in p.calls(j['frames'],[j['prefix']+p.NOOP]):
        lo=max(c['begin'],j['onset']);hi=min(c['end'],j['window_end'])
        if hi>lo:out[lo-j['onset']:hi-j['onset']]=c['floor_sign']
    assert np.all(np.abs(out)==1);return out
def floor_prior():return (Q(19342813)*m.power2(-84),Q(19342815)*m.power2(-84),False,False)
@lru_cache(maxsize=None)
def floor_constraint(raw,observed,sign):
    c=m.cell(observed);x=m.exact(raw)
    if sign>0:return(c[0]-x,c[1]-x,c[2],c[3])
    return(x-c[1],x-c[0],c[3],c[2])
def negative_floor(arrays):
    prior=floor_prior();global_interval=prior;details=[];cells={};first_empty=None
    for j in p.jobs():
        if j['kind']!='negative':continue
        x=p.load(p.Path(j['input'])/'zero.wav',j)[j['onset']:j['window_end']]
        ss=signs(j)
        for scalar,_,_,_ in p.SCALARS:
            y=arrays[j['name'],scalar,'zero.wav'][j['onset']:j['window_end']]
            bad=[];local=prior
            for i in range(p.LENGTH):
                for ch in range(2):
                    raw=int(x[i,ch].view(np.uint32));obs=int(y[i,ch].view(np.uint32));sign=int(ss[i])
                    key=f'{raw:08x}/{obs:08x}/{sign:+d}';c=floor_constraint(raw,obs,sign)
                    if key not in cells:cells[key]=m.show_cell(c)
                    if m.intersect(prior,c) is None:bad.append([i,ch,key])
                    local=m.intersect(local,c)
                    global_interval=m.intersect(global_interval,c)
                    if global_interval is None and first_empty is None:
                        first_empty={'job':j['name'],'scalar':scalar,'probe_offset':i,'channel':ch,'constraint_key':key}
            details.append({'job':j['name'],'scalar':scalar,'prior_incompatible_offsets':bad,
              'local_unsigned_b_interval':m.show_cell(local),'samples':int(y.size)})
    return {'ONE_global_unsigned_b_exists':global_interval is not None,'prior':m.show_cell(prior),
      'global_unsigned_b_interval':m.show_cell(global_interval),'no_b_value_selected':True,
      'first_empty_intersection':first_empty,'records':details,'constraint_cells':cells,
      'node':'raw+s_call*b thenRN32 atinactiveC0bypassoutput; notactivepreGain, noGainrescaling.',
      'causal_hypothesis_not_production_bias_correction':True}
def evaluate(role,arrays):
    passes={'postprime_raw_inputs_below_HP_boundary':True,'main_complete_right_invariance':True,
      'main_probe_right_quarter_twice_eighth_words':True,'main_probe_common_coordinate_under_ONE_global_arithmetic_model':True,
      'main_quarter_probe_stereo_below_boundary':True,'main_conditional_preGain_activity':True,
      'main_quarter_downstream_quiet_timeout':True,'negative_probe_quarter_eighth_words_equal':True,
      'negative_probe_stereo_below_boundary':True,'negative_bypass_model':True}
    traces=[];word_rows=[];legacy=[];neg=[];cells={}
    surviving_models={'gradual','fz_after_rne','fz_before_rne'}
    for j in p.jobs():
        w=slice(j['onset'],j['window_end']);inp=p.load(p.Path(j['input'])/'zero.wav',j)
        for name in j['probes']:
            raw=p.load(p.Path(j['input'])/name,j)
            passes['postprime_raw_inputs_below_HP_boundary']&=bool(np.max(np.abs(raw[j['prime_end']:]))<p.THRESHOLD)
        q=arrays[j['name'],'quarter','zero.wav'];e=arrays[j['name'],'eighth','zero.wav']
        if j['kind']=='negative':
            equal=q[w].tobytes()==e[w].tobytes()
            passes['negative_probe_quarter_eighth_words_equal']&=equal
            below=all(float(np.max(np.abs(a[w])))<p.THRESHOLD for a in [q,e])
            passes['negative_probe_stereo_below_boundary']&=below
            raw_exact=all(a[w].tobytes()==inp[w].tobytes() for a in [q,e])
            if role!='reference':passes['negative_bypass_model']&=raw_exact
            neg.append({'job':j['name'],'quarter_eighth_stereo_word_equal':equal,'below_boundary':below,
              'raw_input_stereo_word_exact':raw_exact,'native_b0_prediction':role!='reference'})
            continue
        for scalar,gain,_,_ in p.SCALARS:
            z=arrays[j['name'],scalar,'zero.wav']
            trace=activity(z[:,1],j['prime_end'],j['window_end'],1/gain)
            passes['main_conditional_preGain_activity']&=trace['longest_quiet_frames']<p.RATE
            quiet=trailing(z,j['prime_end'],j['onset'])
            if scalar=='quarter':passes['main_quarter_downstream_quiet_timeout']&=quiet>=p.RATE
            traces.append({'job':j['name'],'scalar':scalar,'conditional_preGain_right':trace,
              'observed_stereo_trailing_strictquiet_frames':quiet})
            for name in j['probes']:
                a=arrays[j['name'],scalar,name]
                passes['main_complete_right_invariance']&=a[:,1].tobytes()==z[:,1].tobytes()
                if scalar=='quarter':passes['main_quarter_probe_stereo_below_boundary']&=float(np.max(np.abs(a[w])))<p.THRESHOLD
            response={name:(arrays[j['name'],scalar,name][w,0].astype(float)-z[w,0].astype(float))/gain for name in j['probes']}
            for label,d in [('sign_full',response['positive_full.wav']+response['negative_full.wav']),
                            ('sign_half',response['positive_half.wav']+response['negative_half.wav']),
                            ('positive_full_half',response['positive_full.wav']-2*response['positive_half.wav']),
                            ('negative_full_half',response['negative_full.wav']-2*response['negative_half.wav'])]:
                maximum=float(np.max(abs(d)));legacy.append({'job':j['name'],'scalar':scalar,'diagnostic':label,
                  'max_FS':maximum,'RMS_FS':float(np.sqrt(np.mean(d*d))),'unchanged_legacy_limit_FS':2e-17,
                  'passes_legacy_statistic':maximum<=2e-17,'not_a_new_eligibility_gate':True})
        for name in j['probes']:
            a=arrays[j['name'],'quarter',name][w];b=arrays[j['name'],'eighth',name][w]
            right=a[:,1].tobytes()==np.asarray(b[:,1]*np.float32(2),np.float32).tobytes()
            passes['main_probe_right_quarter_twice_eighth_words']&=right
            bad=[];unresolved=[]
            for i in range(p.LENGTH):
                for ch in range(2):
                    qa,eb=int(a[i,ch].view(np.uint32)),int(b[i,ch].view(np.uint32));key=f'{qa:08x}/{eb:08x}'
                    if key not in cells:cells[key]=fm.compatibility_pair(qa,eb)
                    c=cells[key]
                    if not c['surviving_models']:bad.append([i,ch,key])
                    surviving_models.intersection_update(c['surviving_models'])
                    if c['boundary_or_underflow_ambiguity']:unresolved.append([i,ch,key])
            passes['main_probe_common_coordinate_under_ONE_global_arithmetic_model']&=not bad
            word_rows.append({'job':j['name'],'probe':name,'right_quarter_twice_eighth_words':right,
              'stereo_word_pairs':int(a.size),'incompatible_offsets':bad,'unresolved_precision_offsets':unresolved})
    passes['main_probe_common_coordinate_under_ONE_global_arithmetic_model'] &= bool(surviving_models)
    floor=negative_floor(arrays) if role=='reference' else {'native_b0_raw_exact':passes['negative_bypass_model']}
    if role=='reference':passes['negative_bypass_model']&=floor['ONE_global_unsigned_b_exists']
    return {'role':role,'passes':{k:bool(v) for k,v in passes.items()},'all_pass':all(passes.values()),
      'global_surviving_main_arithmetic_models':sorted(surviving_models),'conditional_activity_traces':traces,'main_word_rows':word_rows,'main_word_pair_cells':cells,
      'negative_records':neg,'negative_floor_model':floor,'legacy_sign_half_diagnostics':legacy,
      'limits':'Necessaryinstrumentfeasibility; noFloatstate/LTI/privateuniquestate/coefficientclaim. Allrawprimaryscoresretainfloors.',
      'coefficient_extraction_authorized':False}
