#!/usr/bin/env python3
"""Frozen 1158 known selections for the single unity-subspace candidate."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import argparse
import ctypes
import hashlib
import json
import sys
import numpy as np
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import validate_idle_gate_regression_v5 as api


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def dump(path, data): Path(path).write_text(json.dumps(data, indent=2, allow_nan=False) + '\n')


def check():
    for name in ['FROZEN-BEFORE.json', 'EVALUATION-FROZEN-BEFORE.json']:
        if name == 'EVALUATION-FROZEN-BEFORE.json' and not (OUT / name).exists(): continue
        for path, digest in json.loads((OUT / name).read_text())['files'].items(): assert sha(path) == digest, path


def freeze():
    check()
    assert not (OUT / 'EVALUATION-FROZEN-BEFORE.json').exists()
    paths = [Path(__file__), OUT / 'FROZEN-BEFORE.json', OUT / 'safety/run.py', OUT / 'safety/FROZEN-BEFORE.json']
    dump(OUT / 'EVALUATION-FROZEN-BEFORE.json', {'before_any_candidate_output': True,
        'files': {str(p): sha(p) for p in paths}, 'chronology': 'Root reviewed and approved source/plan before this additive evaluator/safety freeze. No outputs yet.'})


def metric(a, b):
    e = a.astype(float) - b.astype(float); maximum = float(np.max(abs(e)))
    return {'max_abs_error': maximum, 'rmse': float(np.sqrt(np.mean(e*e))), 'passes_1e_minus6': maximum <= 1e-6,
        'exact': a.tobytes() == b.tobytes(), 'different_words': int(np.count_nonzero(a.view(np.uint32) != b.view(np.uint32))), 'samples': int(a.size)}


class KnownRenderer:
    def __init__(self, path):
        self.lib = ctypes.CDLL(str(path)); f32 = np.ctypeslib.ndpointer(dtype=np.float32, flags='C_CONTIGUOUS'); i32 = np.ctypeslib.ndpointer(dtype=np.int32, flags='C_CONTIGUOUS')
        self.lib.render_schedule.argtypes = [ctypes.c_int, f32, f32, f32, ctypes.c_int, i32, f32, ctypes.c_int, ctypes.c_double]
    def render(self, x, rate, block, case):
        names = ['Output','Fatness','Color','Gain']; initial = np.asarray([case['parameters'][k] for k in names],np.float32)
        frames=[]; values=[]; state=initial.copy()
        for event in case.get('events',[]):
            state=state.copy()
            for key,value in event['parameters'].items(): state[names.index(key)]=value
            frames.append(event['frame']); values.extend(state)
        frames=np.asarray(frames,np.int32); values=np.asarray(values,np.float32); out=np.empty_like(x)
        code=self.lib.render_schedule(len(x),x,out,initial,len(frames),frames,values,block,float(rate)); assert code==0,code
        return out


def broad():
    check(); assert (OUT / 'EVALUATION-FROZEN-BEFORE.json').exists()
    records=json.loads((OUT/'DATASETS-1056.json').read_text())['records']; dest=OUT/'native-audio/broad1056';dest.mkdir(parents=True)
    renderers={m:api.NativeRenderer(OUT/'native-build/broad1056'/m/'render.dylib') for m in ['H0','H1']};done=0
    def one(r):
        nonlocal done
        rate,x=wavfile.read(r['input']);assert rate==r['rate'];case=r['case']
        audio={m:api.render_audio(v,x,rate,r['block'],case['parameters'],case.get('events',[])) for m,v in renderers.items()}
        assert sha(r['H4_baseline'])==r['H4_baseline_sha256'];expected=np.fromfile(r['H4_baseline'],np.float32).reshape(x.shape)
        assert audio['H0'].tobytes()==expected.tobytes(),r['id'];assert np.isfinite(audio['H1']).all(),r['id']
        p=dest/(r['id']+'.f32');p.parent.mkdir(exist_ok=True);audio['H1'].tofile(p);errors=None;canonical=None
        if r['reference'] is not None:
            sr,y=wavfile.read(r['reference']);assert sr==rate and y.shape==x.shape;errors={m:metric(a,y) for m,a in audio.items()}
            if r['cohort'] in ['legacy616','v6fresh243','v7ref84']:
                gr,gold=wavfile.read(r['golden']);assert gr==rate;canonical=metric(gold,y)
        row={'id':r['id'],'cohort':r['cohort'],'rate':rate,'kind':'audio' if np.any(x) else 'silence','case':case['name'],
            'H0_saved_H4_exact':True,'H1_finite':True,'H1_sha256':sha(p),'H1_vs_H0':metric(audio['H1'],audio['H0']),
            'reference_errors':errors,'canonical207_reference':canonical}
        done+=1
        if done%100==0:print('Unity broad selections',done,flush=True)
        return row
    with ThreadPoolExecutor(max_workers=4) as pool:rows=list(pool.map(one,records))
    check();dump(OUT/'BROAD-RESULTS.json',{'rows':rows,'all1056_H0_saved_H4_exact':True,'all_H1_finite':True})


def known():
    check();records=json.loads((OUT/'DATASETS-KNOWN102.json').read_text())['records'];dest=OUT/'native-audio/known102';dest.mkdir(parents=True)
    renderers={m:KnownRenderer(OUT/'native-build/known102'/m/'render.dylib') for m in ['H0','H1']}
    rows=[]
    for r in records:
        rate,x=wavfile.read(r['input']);assert rate==r['rate'];audio={m:v.render(x,rate,r['block'],r['case']) for m,v in renderers.items()}
        for key in ['H4_actual','H4_native']:
            sr,gold=wavfile.read(r[key]);assert sr==rate and gold.shape==x.shape;assert audio['H0'].tobytes()==gold.tobytes(),(r['id'],key)
        assert np.isfinite(audio['H1']).all(),r['id'];sr,y=wavfile.read(r['reference']);assert sr==rate and y.shape==x.shape
        p=dest/(r['key']+'.f32');p.parent.mkdir(parents=True,exist_ok=True);audio['H1'].tofile(p)
        rows.append({'id':r['id'],'cohort':'known102_'+r['suite'],'rate':rate,'kind':r['kind'],'case':r['case']['name'],
            'probe':r['probe'],'H0_saved_H4_exact':True,'H1_finite':True,'H1_sha256':sha(p),'H1_vs_H0':metric(audio['H1'],audio['H0']),
            'reference_errors':{m:metric(a,y) for m,a in audio.items()},'canonical207_reference':None})
    check();dump(OUT/'KNOWN102-RESULTS.json',{'rows':rows,'all102_H0_actual_native208_exact':True,'all_H1_finite':True,'scope':'Known SELECTION; not unseen validation.'})
    print('Unity known selections completed102',flush=True)


def summarize():
    check();rows=json.loads((OUT/'BROAD-RESULTS.json').read_text())['rows']+json.loads((OUT/'KNOWN102-RESULTS.json').read_text())['rows'];assert len(rows)==1158
    reference=[r for r in rows if r['reference_errors'] is not None];gates=[];summaries=[]
    for cohort in sorted({r['cohort'] for r in reference}):
        for rate in [44100,48000,96000]:
            for kind in ['audio','silence']:
                ss=[r for r in reference if r['cohort']==cohort and r['rate']==rate and r['kind']==kind]
                if not ss:continue
                stats={m:{'mean_rmse':float(np.mean([r['reference_errors'][m]['rmse'] for r in ss])),
                    'worst_max':max(r['reference_errors'][m]['max_abs_error'] for r in ss),'passes_1e_minus6':sum(r['reference_errors'][m]['passes_1e_minus6'] for r in ss)} for m in ['H0','H1']}
                gate=stats['H1']['mean_rmse']<=stats['H0']['mean_rmse']+1e-12;gates.append(gate)
                summaries.append({'cohort':cohort,'rate':rate,'kind':kind,'recordings':len(ss),'models':stats,'mean_budget_1e_minus12_pass':gate,
                    'strict_RMS_improved':sum(r['reference_errors']['H1']['rmse']<r['reference_errors']['H0']['rmse'] for r in ss),
                    'strict_RMS_regressed':sum(r['reference_errors']['H1']['rmse']>r['reference_errors']['H0']['rmse'] for r in ss)})
    regressions=[];lost=[];excess=[]
    for r in reference:
        before,after=r['reference_errors']['H0'],r['reference_errors']['H1'];dmax=after['max_abs_error']-before['max_abs_error'];drms=after['rmse']-before['rmse']
        if dmax>0 or drms>0:regressions.append({'id':r['id'],'cohort':r['cohort'],'rate':r['rate'],'kind':r['kind'],'max_regression':dmax,'RMS_regression':drms})
        if before['passes_1e_minus6'] and not after['passes_1e_minus6']:lost.append(r['id'])
        if dmax>1e-6:excess.append(r['id'])
    quiet=[r for r in rows if r['cohort']=='known102_main' and r['case']=='F0_C0_G0' and r['probe']=='quiet_periodic_multitone.wav'];assert len(quiet)==3
    quiet_pass=all(r['reference_errors']['H1']['exact'] for r in quiet);gates.extend([not lost,not excess,quiet_pass])
    continuity=[]
    for cohort in ['legacy616','v6fresh243','v7ref84']:
        for rate in [44100,48000,96000]:
            ss=[r for r in rows if r['cohort']==cohort and r['rate']==rate and r['kind']=='audio']
            old=float(np.mean([r['canonical207_reference']['rmse'] for r in ss]));new=float(np.mean([r['reference_errors']['H1']['rmse'] for r in ss]));continuity.append({'cohort':cohort,'rate':rate,'canonical207_mean':old,'H1_mean':new,'strict_mean_improvement':new<old})
    records=json.loads((OUT/'DATASETS-1056.json').read_text())['records'];self_windows=[];ref_windows=[]
    for r in records:
        if r['cohort'] not in ['static72','color32']:continue
        a=np.fromfile(OUT/'native-audio/broad1056'/(r['id']+'.f32'),np.float32).reshape((-1,2))
        if r['history']!='static':
            cold=next(q for q in records if q['cohort']==r['cohort'] and q['rate']==r['rate'] and q['probe']==r['probe'] and q['case']['name']==r['cold_name'])
            b=np.fromfile(OUT/'native-audio/broad1056'/(cold['id']+'.f32'),np.float32).reshape((-1,2))
            for wait in [2,10,20]:
                lo=(4+wait)*r['rate'];hi=lo+r['rate']//4;self_windows.append({'id':r['id'],'cohort':r['cohort'],'wait_seconds':wait,**metric(a[lo:hi],b[lo:hi])})
        if r['cohort']=='color32':
            sr,b=wavfile.read(r['reference']);assert sr==r['rate']
            for wait in [2,10,20]:
                lo=(4+wait)*r['rate'];hi=lo+r['rate']//4;ref_windows.append({'id':r['id'],'case':r['case']['name'],'wait_seconds':wait,**metric(a[lo:hi],b[lo:hi])})
    assert len(self_windows)==234 and len(ref_windows)==96
    safety=json.loads((OUT/'safety/RESULTS.json').read_text());safety_pass=safety['sanitizer_pass'] and safety['all_fallback_outputs_exact'];gates.append(safety_pass)
    check();dump(OUT/'RESULTS.json',{'decision':'PROMISING_KNOWN_SELECTION_ONLY_REQUIRES_GENUINELY_NEW_VALIDATION' if all(gates) else 'REJECT_NO_PROMOTION',
        'summary':summaries,'all1158_H0_saved_H4_exact':True,'all_H1_finite':True,'quiet3_reference_bitexact':quiet_pass,
        'quiet3':quiet,'lost_previous_1e_minus6_passes':lost,'individual_max_regressions_over1e_minus6':excess,'all_strict_regressions':regressions,
        'canonical207_continuity':continuity,'own_static_diagnostics':self_windows,'measured_reference_history_windows':ref_windows,
        'self_static_not_a_gate':True,'safety_pass':safety_pass,'genuinely_new_reference_validation_complete':False,'no_product_Git_device_change':True})
    print(json.dumps({'applicable_gates_pass':all(gates),'quiet3_exact':quiet_pass,'lost_passes':lost,'excess_max_regressions':excess,'strict_regressions':len(regressions),'summary':summaries},indent=2),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['freeze','broad','known','summarize']);globals()[p.parse_args().stage]()
