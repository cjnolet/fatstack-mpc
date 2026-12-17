"""Direct reference errors for existing V14 complex responses; diagnostic only."""
import csv,math
from pathlib import Path
import prepare as p

def compare_tables():
    import numpy as np
    import v14_spectral as v
    folder=p.OUT/'analysis';files={};summaries={}
    for original,destination in [('absolute-response.csv','absolute-error.csv'),('transfer.csv','color-c0-error.csv')]:
        with(folder/original).open(newline='')as stream:rows=list(csv.DictReader(stream))
        keys=['rate','history','color','level','period','channel','frequency_hz']
        if original=='absolute-response.csv':keys=['key','kind','window']+keys
        index={}
        for row in rows:
            key=tuple(row[k]for k in keys);pair=(row['role'],key);assert pair not in index;index[pair]=row
        output=[]
        for role in('baseline','candidate'):
            for row in rows:
                if row['role']!=role:continue
                key=tuple(row[k]for k in keys);reference=index[('reference',key)]
                valid=row['defined']=='True'and reference['defined']=='True'
                value=complex(math.nan,math.nan)
                if valid:
                    value=v.ratio(np.asarray([complex(float(row['real']),float(row['imag']))]),np.asarray([complex(float(reference['real']),float(reference['imag']))]))[0]
                    valid=bool(np.isfinite(value)and abs(value)>0)
                output.append(dict(**{name:row[name]for name in keys},role=role,reference_role='reference',
                    ratio_real=float(value.real)if valid else None,ratio_imag=float(value.imag)if valid else None,
                    magnitude_error_db=v.db20(abs(value))if valid else None,circular_phase_error_degrees=float(np.degrees(np.angle(value)))if valid else None,
                    defined=valid,all_periods_channels_and_undefined_rows_retained=True,diagnostic_only_not_candidate_acceptance=True))
        assert len(output)==sum(row['role']in('baseline','candidate')for row in rows)
        files[destination]=v.save_csv(folder,destination,output)
        summaries[destination]=dict(rows=len(output),undefined=sum(not row['defined']for row in output))
    p.dump(folder/'REFERENCE-COMPARISONS.json',dict(files=files,tables=summaries,phase_is_angle_of_complex_ratio_not_angle_subtraction=True,
        no_cross_rate_history_period_channel_average_or_fitted_gain=True,prior_six_screen_still_FAILED=True,no_acceptance_or_identity_claim=True))
    return p.inventory(folder)
