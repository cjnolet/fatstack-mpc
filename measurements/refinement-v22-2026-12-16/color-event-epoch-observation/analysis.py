"""Fixed full-record scores and public sample comparisons; no model inference."""
import prepare as p

def primary_scores():
    import predicates as ck
    rows=[]
    for record in p.records():
        actual=ck.load(record['outputs']['actual']);reference=ck.load(record['outputs']['reference'])
        pulse=record['pulse_frame'];step=record['event_frame']
        windows=dict(prime=(0,p.PRIME),common_pre_event=(p.PRIME,p.STEP),phase_pre_event=(p.PRIME,step),post_event=(step,p.FRAMES))
        if pulse is not None:
            windows.update(full_prefix=(0,pulse),response=(pulse,pulse+p.RESPONSE),extra_tail=(pulse+p.RESPONSE,pulse+p.RESPONSE+p.EXTRA),remaining_tail=(pulse+p.RESPONSE+p.EXTRA,p.FRAMES))
        rows.append(dict(key=record['key'],phase=record['phase'],event_frame=step,block=record['block'],repeat=record['repeat'],scalar=record['scalar'],age=record['age'],pulse_frame=pulse,
            complete=ck.metric(actual,reference),per_channel=[ck.metric(actual[:,ch],reference[:,ch])for ch in range(2)],windows={name:ck.metric(actual[lo:hi],reference[lo:hi])for name,(lo,hi)in windows.items()}))
    assert len(rows)==p.COUNT
    return dict(primary=rows,all_original_stereo_samples_preserved=True,no_alignment_scaling_or_correction=True,not_a_causal_or_private_architecture_claim=True)

def analyze_observations():
    primary=p.read(p.OUT/'PRIMARY-SCORES.json')
    curves=[];equal_age=[];shared_absolute=[]
    manifest=p.read(p.OUT/'INPUT-MANIFEST.json')['inputs']
    inputs={(row['phase'],row['pulse_frame']):row for row in manifest}
    for role in p.ROLES:
        receipt=p.passed(role);detail=p.read(receipt['controls']['details_file'])
        eligible=detail['all_pass'];reasons=[name for name,value in detail['gates'].items()if not value]
        by={}
        for job in p.jobs():
          for scalar,*_ in p.SCALARS:
            selected=sorted([row for row in detail['first_sample_rows']if row['job']==job['name']and row['scalar']==scalar],key=lambda row:row['age'])
            assert [row['age']for row in selected]==list(p.AGES)
            by[(job['phase'],job['repeat'],scalar)]={row['age']:row for row in selected}
            before=selected[0];zero=selected[1];assert before['age']==-1 and zero['age']==0
            curves.append(dict(role=role,phase=job['phase'],job=job['name'],event_frame=job['event_frame'],repeat=job['repeat'],scalar=scalar,
                causal_interpretation_eligible=eligible,ineligibility_reasons=reasons,all_selected_raw_rows=selected,
                prestep_to_age_zero=dict(before=before,after=zero,proxy_value_difference=zero['proxy_value']-before['proxy_value']),
                sparse_age_panel_not_dense_increment_measurement=True,no_gap_interpolation_or_private_coefficient_inference=True))
        for repeat in p.REPEATS:
          for scalar,*_ in p.SCALARS:
            left=by[('phase0',repeat,scalar)];right=by[('phase13',repeat,scalar)]
            for age in p.AGES:
                a,b=left[age],right[age]
                equal_age.append(dict(role=role,repeat=repeat,scalar=scalar,age=age,phase0=a,phase13=b,
                    same_event_age_different_absolute_RIGHT_phase=True,proxy_value_difference=b['proxy_value']-a['proxy_value'],
                    causal_interpretation_eligible=eligible,no_output_alignment_or_equal_private_state_claim=True))
            right_absolute={row['pulse_frame']:row for row in right.values()}
            for a in left.values():
                if a['pulse_frame']not in right_absolute:continue
                b=right_absolute[a['pulse_frame']]
                aa=inputs[('phase0',a['pulse_frame'])];bb=inputs[('phase13',b['pulse_frame'])]
                assert aa['raw_audio_sha256']==bb['raw_audio_sha256']
                shared_absolute.append(dict(role=role,repeat=repeat,scalar=scalar,pulse_frame=a['pulse_frame'],phase0=a,phase13=b,
                    whole_literal_input_words_equal=True,input_raw_audio_sha256=aa['raw_audio_sha256'],different_Color_history=True,
                    proxy_value_difference=b['proxy_value']-a['proxy_value'],causal_interpretation_eligible=eligible,no_equal_private_state_or_private_clock_claim=True))
    folder=p.OUT/'analysis';folder.mkdir(exist_ok=False)
    result=dict(primary_scores_file=str(p.OUT/'PRIMARY-SCORES.json'),primary_scores_sha256=p.sha(p.OUT/'PRIMARY-SCORES.json'),
        primary=primary['primary'],curves=curves,equal_event_age_comparisons=equal_age,shared_absolute_pulse_time_comparisons=shared_absolute,
        sparse_panel_no_unobserved_age_interpolation=True,no_model_fit_precision_selection_derivative_prediction_or_private_architecture_inference=True)
    p.dump(folder/'RESULTS.json',result)
    return dict(all_pass=True,files=p.inventory(folder),no_promotion_or_identity_claim=True)
