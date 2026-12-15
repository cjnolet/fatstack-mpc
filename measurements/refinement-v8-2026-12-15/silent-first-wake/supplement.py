#!/usr/bin/env python3
"""Serialize declared history windows and unchanged native transfer diagnostics."""
import json

import numpy as np

import silent_wake as study


def main():
    study.check()
    source = study.OUT/'RESULTS.json'
    results = json.loads(source.read_text())
    windows, models, drift = [], [], []
    for rate in study.RATES:
        for color in study.COLORS:
            for product in ['reference','fatstack']:
                for level in ['full','half']:
                    late = study.load(product,rate,color,level)
                    immediate = study.fixed.load(product,'dense',rate,color,level)
                    for start,end in [(2,4),(10,12),(14,22)]:
                        windows.append({'product':product,'rate':rate,'color':color,'level':level,'live_start':start,'live_end':end,
                                        'scope':'Planned input timing intervention; not an aligned accuracy score.',
                                        'raw_history_difference':study.fixed.metric(late[(8+start)*rate:(8+end)*rate],immediate[start*rate:end*rate])})
        for product in ['reference','fatstack']:
            rows = [row for row in results['transfer_records'] if row['product']==product and row['rate']==rate and row['level']=='full']
            target = next(row for row in rows if row['live_start']==14 and row['channel']==0)
            value = lambda row: np.array([complex(z['real'],z['imag']) for z in row['relative_C0_transfer']])
            primary = value(target)
            drift.append({'product':product,'rate':rate,'observed_six_correlated_transfer_differences':[
                {'live_start':row['live_start'],'channel':row['channel'],
                 'max_amplitude_delta_db':float(np.max(np.abs(20*np.log10(np.abs(value(row)/primary))))),
                 'max_phase_delta_degrees':float(np.max(np.abs(np.angle(value(row)/primary,deg=True))))} for row in rows]})
        target = next(row for row in results['transfer_records'] if row['product']=='reference' and row['rate']==rate and row['level']=='full' and row['live_start']==14 and row['channel']==0)
        reference = np.array([complex(z['real'],z['imag']) for z in target['relative_C0_transfer']])
        for name in ['H0','H1','OLD-RAMP']:
            def data(color):
                path = study.OUT/'native-audio'/f'{name}-{rate}-{study.original.case_name(color)}-full.f32'
                return np.fromfile(path,np.float32).reshape(30*rate,2)
            relative = study.fixed.tones(data(.11),rate,22,30)[:,0]/study.fixed.tones(data(0.),rate,22,30)[:,0]
            _, fitted = study.fixed.fit(.11,relative,rate)
            c = np.asarray(fitted['coefficients'])
            ratio = relative/reference
            models.append({'model':name,'rate':rate,'descriptive_fit':fitted,
                           'D0_divided_by_2_minus24':float((1+c[3]+c[4])/2**-24),
                           'N0_divided_by_2_minus24':float(sum(c[:3])/2**-24),
                           'unfitted_transfer_vs_reference':{'complex_rms':float(np.sqrt(np.mean(np.abs(relative-reference)**2))),
                              'max_amplitude_error_db':float(np.max(np.abs(20*np.log10(np.abs(ratio))))),
                              'max_phase_error_degrees':float(np.max(np.abs(np.angle(ratio,deg=True))))}})
    study.check()
    study.dump(study.OUT/'SUPPLEMENT.json',{
        'scope':'Serialization of predeclared fixed windows, observed time/channel drift and frozen native mechanisms only. No new fit family, audio, candidate, target selection, quantization or relaxed guard.',
        'script_sha256':study.original.sha(__file__),'results_sha256':study.original.sha(source),
        'held_raw_history_interventions':windows,'within_silent_condition_transfer_drift':drift,
        'unchanged_model_transfer_diagnostics':models,'new_actual_or_native_outputs':0,'reserved_outputs':0})
    for model in models:
        print({'model':model['model'],'rate':model['rate'],'D0_N0':[model['D0_divided_by_2_minus24'],model['N0_divided_by_2_minus24']],
               'max_amplitude_error_db':model['unfitted_transfer_vs_reference']['max_amplitude_error_db']})


if __name__=='__main__':
    main()
