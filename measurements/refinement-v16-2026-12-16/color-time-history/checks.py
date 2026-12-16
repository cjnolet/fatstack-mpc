"""Declared exact public-output diagnostics; no hidden-state rounding bound."""
from pathlib import Path
from functools import lru_cache
import csv, gzip, math
import numpy as np
import prepare as p

TICK_EXPONENT = -150
UNDERFLOW_OUTER = 1 << 24  # 2^-126 in units of 2^-150.

def ticks(word):
    word=int(word); exponent=(word>>23)&255; fraction=word&0x7fffff
    if exponent==255: raise ValueError('Nonfinite Float word')
    value=((1<<23)|fraction)<<exponent if exponent else fraction<<1
    return -value if word>>31 else value

@lru_cache(maxsize=131072)
def output_cell(word):
    """RNE cells with a sign-agnostic conservative zero-underflow OUTER cell.

    These are final-output descriptions only. Hidden feedback rounding, forcing,
    state, and the existence of an ideal affine output are not bounded here.
    """
    word=int(word); absolute=word&0x7fffffff
    if absolute==0:
        return (-UNDERFLOW_OUTER,UNDERFLOW_OUTER,True,True,True)
    if absolute>=0x7f7fffff: raise ValueError('Finite headroom required')
    previous=word+1 if word>>31 else word-1
    following=word-1 if word>>31 else word+1
    center=ticks(word); lo=(ticks(previous)+center)//2; hi=(center+ticks(following))//2
    closed=(word&1)==0
    return (lo,hi,closed,closed,absolute<=0x00800000)

def signed_sum(words):
    # All C/T diagnostics have the same + - - + sign order.
    a,b,c,d=map(int,words)
    residual=ticks(a)-ticks(b)-ticks(c)+ticks(d)
    cells=list(map(output_cell,(a,b,c,d)))
    lo=cells[0][0]-cells[1][1]-cells[2][1]+cells[3][0]
    hi=cells[0][1]-cells[1][0]-cells[2][0]+cells[3][1]
    low_closed=cells[0][2] and cells[1][3] and cells[2][3] and cells[3][2]
    high_closed=cells[0][3] and cells[1][2] and cells[2][2] and cells[3][3]
    compatible=(lo<0 or (lo==0 and low_closed)) and (hi>0 or (hi==0 and high_closed))
    return residual,lo,hi,low_closed,high_closed,compatible,any(c[4] for c in cells)

def synthetic():
    # Handdeclared exact dyadic controls; caller must hold a stage GO.
    assert ticks(0)==ticks(0x80000000)==0
    assert ticks(1)==2 and ticks(0x80000001)==-2
    assert ticks(0x00800000)==UNDERFLOW_OUTER
    assert ticks(0x3f800000)==1<<150 and ticks(0xbf800000)==-(1<<150)
    assert output_cell(0)==(-UNDERFLOW_OUTER,UNDERFLOW_OUTER,True,True,True)
    assert output_cell(0x3f800000)==((1<<150)-(1<<125),(1<<150)+(1<<126),True,True,False)
    assert output_cell(0xbf800000)==(-(1<<150)-(1<<126),-(1<<150)+(1<<125),True,True,False)
    assert not output_cell(0x3f800001)[2] and not output_cell(0x3f800001)[3]
    zero=signed_sum((0x3f800000,0x3f800000,0x3f800000,0x3f800000))
    nonzero=signed_sum((0x40000000,0x3f800000,0x3f800000,0x3f800000))
    signedzero=signed_sum((0,0x80000000,0,0x80000000))
    tie=signed_sum((0x3f800004,0x3f800002,0x3f800001,0x3f800001))
    reversed_tie=signed_sum((0x3f800002,0x3f800004,0x3f800001,0x3f800001))
    assert zero[0]==0 and zero[5] and nonzero[0]==1<<150 and not nonzero[5]
    assert signedzero[0]==0 and signedzero[5] and signedzero[6]
    assert tie[1]==0 and not tie[3] and not tie[5] and max(tie[1],-tie[2],0)==0
    assert reversed_tie[0]==-tie[0] and reversed_tie[1]==-tie[2] and reversed_tie[2]==-tie[1]
    assert not reversed_tie[4] and not reversed_tie[5]
    return dict(all_pass=True,integer_tick_exponent=TICK_EXPONENT,
        output_cell_scope='Only final output rounding; no internal IIR error bound.',
        handdeclared_controls=['signed zero','subnormal','minimum normal','one/negative one',
            'positive/negative unequal neighbor spacing','odd endpoint ties','zero/nonzero signed sums',
            'interval sign reversal','tie-only and positive-gap exclusions','sign-agnostic zero-underflow outer envelope'])

def chunks():
    result=[]
    for call in p.calls():
        for begin in range(call['begin'],call['end'],64):
            result.append((begin,min(begin+64,call['end']),call['index']))
    return result

def load(path):
    from scipy.io import wavfile
    rate,a=wavfile.read(path)
    if rate!=p.RATE or a.dtype!=np.float32 or a.shape!=(p.FRAMES,2) or not np.isfinite(a).all():
        raise RuntimeError('Output metadata/nonfinite mismatch: '+str(path))
    return np.ascontiguousarray(a)

def activity(a):
    boundary=ticks(int(np.float32(p.THRESHOLD).view(np.uint32)))
    quiet=possible_quiet=longest=longest_possible=0; trace=[]
    words=a[:,1].view(np.uint32)
    for begin,end,call in chunks():
        if end<=p.PRIME: continue
        assert begin>=p.PRIME
        lower=upper=0; underflow_terms=0
        for word in words[begin:end]:
            lo,hi,lc,hc,under=output_cell(int(word));underflow_terms+=under
            low_abs=0 if lo<=0<=hi else min(abs(lo),abs(hi))
            lower=max(lower,4*low_abs); upper=max(upper,4*max(abs(lo),abs(hi)))
        definitely_hot=lower>boundary; possibly_hot=upper>boundary
        quiet=0 if definitely_hot else quiet+end-begin
        possible_quiet=0 if possibly_hot else possible_quiet+end-begin
        longest=max(longest,quiet);longest_possible=max(longest_possible,possible_quiet)
        trace.append(dict(begin=begin,end=end,call=call,conditional_preGain_peak_lower_ticks=str(lower),
            conditional_preGain_peak_upper_ticks=str(upper),definitely_hot=definitely_hot,
            possibly_hot=possibly_hot,quiet_frames_if_only_definite_hot_counts=quiet,
            underflow_terms=underflow_terms))
    return dict(longest_quiet_using_definitely_hot_frames=longest,
        longest_quiet_using_possibly_hot_frames=longest_possible,chunks=trace,
        scalar_assumption='Known quarter scalar and inherited topology, not a private input observation.',
        boundary_ticks=str(boundary),tick_exponent=TICK_EXPONENT)

def preflight(role):
    arrays={(row['job'],row['probe']):load(row['outputs'][role]) for row in p.records()}
    gates=dict(all4_independent_repeat_pairs_full_byte_exact=True,all4_right_outputs_full_word_invariant=True,
        all8_complete_stereo_peaks_strict_below_0_2=True,
        all8_conditional_right_maximum_quiet_frames_strict_below_96000=True,
        all8_observed_stereo_trailing_quiet_before_early_atleast_96000=True,
        all8_observed_stereo_from_early_to_EOF_strict_below_idle=True,
        all4_postprime_literal_inputs_strict_below_idle=True)
    rows=[];span=chunks();repeat_scores=[]
    for name in p.PROBES:
        a,b=[arrays[job,name] for job in p.REPEATS]
        difference=a.astype(np.float64)-b.astype(np.float64)
        repeat_scores.append(dict(probe=name,byte_exact=a.tobytes()==b.tobytes(),words=int(a.size),
            exact_words=int(np.count_nonzero(a.view(np.uint32)==b.view(np.uint32))),
            maximum_difference_FS=float(np.max(np.abs(difference))),
            RMS_difference_FS=float(np.sqrt(np.mean(difference*difference)))))
        raw=load(p.OUT/'inputs'/name)
        gates['all4_postprime_literal_inputs_strict_below_idle'] &= float(np.max(np.abs(raw[p.PRIME:])))<p.THRESHOLD
    for job in p.REPEATS:
      z=arrays[job,'zero.wav']
      for name in p.PROBES:
        print('preflight',role,job,name,flush=True)
        a=arrays[job,name];repeat=arrays[p.REPEATS[0],name].tobytes()==arrays[p.REPEATS[1],name].tobytes()
        invariant=a[:,1].tobytes()==z[:,1].tobytes();peak=float(np.max(np.abs(a)))
        quiet=0
        for begin,end,call in reversed([s for s in span if s[0]>=p.PRIME and s[1]<=p.EARLY]):
            if not float(np.max(np.abs(a[begin:end])))<p.THRESHOLD:break
            quiet+=end-begin
        postpeak=float(np.max(np.abs(a[p.EARLY:])))
        act=activity(a)
        gates['all4_independent_repeat_pairs_full_byte_exact'] &= repeat
        gates['all4_right_outputs_full_word_invariant'] &= invariant
        gates['all8_complete_stereo_peaks_strict_below_0_2'] &= peak<.2
        gates['all8_conditional_right_maximum_quiet_frames_strict_below_96000'] &= act['longest_quiet_using_definitely_hot_frames']<p.RATE
        gates['all8_observed_stereo_trailing_quiet_before_early_atleast_96000'] &= quiet>=p.RATE
        gates['all8_observed_stereo_from_early_to_EOF_strict_below_idle'] &= postpeak<p.THRESHOLD
        rows.append(dict(job=job,probe=name,repeat_byte_exact=repeat,right_word_invariant=invariant,
            complete_peak_FS=peak,trailing_observed_quiet_frames=quiet,observed_post_early_peak_FS=postpeak,
            conditional_activity=act))
    return dict(role=role,gates={k:bool(v) for k,v in gates.items()},all_pass=all(gates.values()),rows=rows,
        repeat_scores=repeat_scores,
        no_fresh_eighth_scalar_C0_negative_or_signed_half_controls=True,
        isolation_is_conditional_on_inherited_public_scalar_and_activity_model=True,
        coefficients_literal_state_forcing_and_linear_behavior_not_established=True)

def diagnostic(kind,arrays,destination):
    # Exact residual and conditional public-output-cell envelope at every row.
    full=kind=='closure'; length=p.FRAMES if full else p.LENGTH+p.EXTRA
    total=nonzero=fail=under=positive_gap_rows=tie_only=0; maximum=squares=maximum_gap=0
    first_failure=first_positive_gap=first_tie_only=worst_residual=worst_positive_gap=None
    destination=Path(destination)
    with gzip.open(destination,'xt',newline='',compresslevel=6) as stream:
      writer=csv.writer(stream)
      writer.writerow(['frame_or_offset','channel','plus_a_word','minus_b_word','minus_c_word','plus_d_word',
          'residual_ticks_2^-150','cell_sum_lower_ticks','cell_sum_upper_ticks','lower_closed','upper_closed',
          'zero_in_output_envelope','positive_nearest_zero_gap_ticks','tie_boundary_only_exclusion',
          'any_zero_subnormal_or_minimum_normal_term'])
      for i in range(length):
        if i and i%65536==0:print(kind,destination.name,'frame',i,'of',length,flush=True)
        for ch in range(2):
          if full:
            words=[arrays[name][i,ch].view(np.uint32) for name in ('both.wav','early.wav','late.wav','zero.wav')]
          else:
            words=[arrays['late.wav'][p.LATE+i,ch].view(np.uint32),arrays['zero.wav'][p.LATE+i,ch].view(np.uint32),
                arrays['early.wav'][p.EARLY+i,ch].view(np.uint32),arrays['zero.wav'][p.EARLY+i,ch].view(np.uint32)]
          result=signed_sum(words);value,lo,hi,lc,hc,compatible,ambiguity=result
          gap=max(lo,-hi,0);tie_excluded=not compatible and gap==0
          total+=1;nonzero+=value!=0;fail+=not compatible;under+=ambiguity
          positive_gap_rows+=gap>0;tie_only+=tie_excluded
          if abs(value)>maximum:
            worst_residual=dict(index=i,channel=ch,words=[f'{int(w):08x}' for w in words],residual_ticks=str(value))
          if gap>maximum_gap:
            worst_positive_gap=dict(index=i,channel=ch,words=[f'{int(w):08x}' for w in words],
                residual_ticks=str(value),lower_ticks=str(lo),upper_ticks=str(hi),positive_gap_ticks=str(gap))
          maximum=max(maximum,abs(value));maximum_gap=max(maximum_gap,gap);squares+=value*value
          if not compatible and first_failure is None:
            first_failure=dict(index=i,channel=ch,words=[f'{int(w):08x}' for w in words],
                residual_ticks=str(value),lower_ticks=str(lo),upper_ticks=str(hi),lower_closed=lc,upper_closed=hc,
                positive_gap_ticks=str(gap),tie_boundary_only=tie_excluded)
          if gap>0 and first_positive_gap is None:
            first_positive_gap=dict(index=i,channel=ch,words=[f'{int(w):08x}' for w in words],
                residual_ticks=str(value),lower_ticks=str(lo),upper_ticks=str(hi),positive_gap_ticks=str(gap))
          if tie_excluded and first_tie_only is None:
            first_tie_only=dict(index=i,channel=ch,words=[f'{int(w):08x}' for w in words],
                lower_ticks=str(lo),upper_ticks=str(hi),lower_closed=lc,upper_closed=hc)
          writer.writerow([i,ch,*[f'{int(w):08x}' for w in words],value,lo,hi,int(lc),int(hc),int(compatible),
              gap,int(tie_excluded),int(ambiguity)])
    return dict(kind=kind,samples=total,exact_nonzero_residual_count=nonzero,
        exact_maximum_absolute_residual_ticks=str(maximum),exact_sum_squared_residual_ticks=str(squares),
        maximum_absolute_residual_FS=math.ldexp(float(maximum),TICK_EXPONENT),
        RMS_residual_FS=math.ldexp(math.sqrt(float(squares)/total),TICK_EXPONENT),
        final_output_envelope_failure_count=fail,all_rows_output_envelope_compatible=fail==0,
        positive_nearest_zero_gap_count=positive_gap_rows,tie_boundary_only_exclusion_count=tie_only,
        maximum_positive_gap_ticks=str(maximum_gap),
        zero_subnormal_or_minimum_normal_term_rows=under,first_failure=first_failure,
        first_positive_gap=first_positive_gap,first_tie_boundary_only_exclusion=first_tie_only,
        worst_residual=worst_residual,worst_positive_gap=worst_positive_gap,
        file=str(destination),sha256=p.sha(destination),
        envelope_scope='Final RNE cells plus sign-agnostic conservative zero-underflow outer envelope; not hidden feedback-rounding bound.')

def interpretation(controls,closure_resolved,translation_resolved,tie_only):
    if not controls:return 'INCONCLUSIVE_ISOLATED_RESPONSE_CONTROLS_FAILED'
    if closure_resolved and translation_resolved:return 'RESOLVED_OBSERVABLE_CLOSURE_AND_AGE_DEPENDENT_DIFFERENCES_CAUSES_UNRESOLVED'
    if closure_resolved:return 'RESOLVED_OBSERVABLE_CLOSURE_DIFFERENCE_INTERACTION_UNRESOLVED'
    if translation_resolved:return 'RESOLVED_OBSERVABLE_AGE_DEPENDENT_PERTURBATION_RESPONSE_CAUSE_UNRESOLVED'
    if tie_only:return 'OUTPUT_ENVELOPE_TIE_BOUNDARY_ONLY_NO_POSITIVE_GAP'
    return 'NO_RESOLVED_DEPARTURE_FOR_THIS_INTERVENTION_NOT_A_FIXED_KERNEL_PROOF'
