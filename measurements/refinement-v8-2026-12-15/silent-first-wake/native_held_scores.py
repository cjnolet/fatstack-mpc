#!/usr/bin/env python3
"""Score retained predictions at fixed original-position diagnostic windows."""
import json

import numpy as np

import silent_wake as study


def main():
    study.check()
    predictions = json.loads((study.OUT/'PREDICTIONS-BEFORE-ACTUAL.json').read_text())
    rows = []
    for prediction in predictions['rows']:
        rate,color,level = [prediction[key] for key in ['rate','color','level']]
        reference = study.load('reference',rate,color,level)
        windows = [('complete',0,30*rate),('prefix',0,8*rate),('complete_live',8*rate,30*rate),
                   ('first128',8*rate,8*rate+128),('first4096',8*rate,8*rate+4096)]
        windows += [(f'live{start}_{end}',(8+start)*rate,(8+end)*rate) for start,end in [(2,4),(10,12),(14,22)]]
        for name,model in prediction['models'].items():
            path = study.OUT/model['file']
            assert study.original.sha(path) == model['sha256']
            audio = np.fromfile(path,np.float32).reshape(30*rate,2)
            rows.append({'model':name,'rate':rate,'color':color,'level':level,
                         'windows':[{'window':label,'absolute_start_frame':start,'absolute_end_frame':end,
                                     **study.fixed.metric(audio[start:end],reference[start:end])} for label,start,end in windows]})
    groups = []
    for rate in study.RATES:
        for name in ['H0','H1','OLD-RAMP']:
            for color in study.COLORS:
                selected = [row for row in rows if row['model']==name and row['rate']==rate and row['color']==color]
                for label in ['complete','complete_live','first128','first4096','live2_4','live10_12','live14_22']:
                    scores = [next(window for window in row['windows'] if window['window']==label) for row in selected]
                    groups.append({'model':name,'rate':rate,'color':color,'window':label,'full_half_cases':2,
                                   'mean_rmse':float(np.mean([score['rmse'] for score in scores])),
                                   'worst_max':max(score['max_abs_error'] for score in scores),
                                   'passes_1e_minus6':sum(score['passes_1e_minus6'] for score in scores)})
    study.check()
    study.dump(study.OUT/'NATIVE-HELD-SCORES.json',{
        'scope':'Existing immutable predictions versus actual reference at original positions. Complete30s remains primary; fixed diagnostic windows do not remove failed prefix/full scores or select a law.',
        'script_sha256':study.original.sha(__file__),'prediction_lock_sha256':study.original.sha(study.OUT/'PREDICTIONS-BEFORE-ACTUAL.json'),
        'rows':rows,'summary':groups,'new_actual_or_native_outputs':0,'reserved_outputs':0})
    for row in groups:
        if row['color']==.11 and row['window'] in ['complete','live14_22']:
            print(row)


if __name__=='__main__':
    main()
