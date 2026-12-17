from pathlib import Path
import sys,json,hashlib
HERE=Path(__file__).resolve().parent
SHARED=HERE.parent/'shared'
sys.path.insert(0,str(SHARED))
import runner_gzip as runner
base=(SHARED/'baseline.cpp').read_text()
s=base.replace('    void reset() { x1 = x2 = y1 = y2 = 0; }','    double colorW1 = 0, colorW2 = 0;\n    void reset() { x1 = x2 = y1 = y2 = 0; colorW1 = colorW2 = 0; }')
needle='    double process(double x) {\n'
method='''    // Canonical Color DFII with explicit binary64 fused accumulations.
    double processColorDF2FMA(double x) {
        const double first = std::fma(-c.a1, colorW1, x);
        const double w = std::fma(-c.a2, colorW2, first);
        double y = c.b0 * w;
        y = std::fma(c.b1, colorW1, y);
        y = std::fma(c.b2, colorW2, y);
        colorW2 = colorW1; colorW1 = w;
        return y;
    }

'''
assert s.count(needle)==1
s=s.replace(needle,method+needle)
needle=':filters[ch][stage].process(a[ch][n]);'
assert s.count(needle)==1
s=s.replace(needle,':stage==2?filters[ch][stage].processColorDF2FMA(a[ch][n])\n                        :filters[ch][stage].process(a[ch][n]);')
(HERE/'candidate.cpp').write_text(s)
protocol={'hypothesis':'Canonical Color DFII double coefficient/state/audio, explicit FMA feedback and feedforward. first=fma(-a1,w1,x);w=fma(-a2,w2,first);y=b0*w;y=fma(b1,w1,y);y=fma(b2,w2,y). Delay update w2=w1,w1=w. HP untouched.', 'selection':'shared159 known selection/regression, no unseen validation', 'strict':'all finite, all159 H0 goldens exact; every-record fullraw RMS/peak nonregression; no lost1e-6 peak pass', 'engineering':'all finite/all159 H0 exact/no lost1e-6 peak pass; every-record RMS/peak increase <=1e-6FS; at least one nonsilent H0 RMS>1e-5 improves BOTH RMS and peak >=1%; Color0 throughout exact negative controls', 'negative_controls':'initial Color0 and all Color events absent or zero must have identical H0/H1 full output hashes', 'prior_review':['round1 and round2 experiment tables','round1 04-color-fma REPORT: double DFI FMA','round2 13-tdf2-mixed REPORT/run: float-state TDFII','v15 exact-color-tdf2 REPORT: fixed Float TDFII conditional graph','sample-accuracy-2026-12-14/color-schedule README and tools/research_sample_color_schedule.py: canonical DFII double separately rounded mode2 already tested'], 'change_before_freeze':'Assigned ordinary canonical DFII double duplicates prior six-form study. Switched BEFORE freeze to explicit four-FMA canonical DFII; prior double Color FMA was DFI. No claim that topology alone is novel.', 'fitting':'none; single frozen candidate; no tuning after output','unchanged':'HP, controls/coefficient targets/interpolation/clocks, initial-idle and long-idle helpers,17 parameters/UI/presets/default1x/wrapper latency','run_script_sha256':runner.sha(__file__)}
runner.dump(HERE/'PRE-OUTPUT-FREEZE.json',{'before_build_or_output':True,'run_script_sha256':runner.sha(__file__),'candidate_sha256':runner.sha(HERE/'candidate.cpp'),'shared_runner_gzip_sha256':runner.sha(SHARED/'runner_gzip.py'),'protocol':protocol})
r=runner.trial(HERE/'trial',s,protocol)
rows=r['rows']; records=runner.datasets(); regressions=[]; qualifying=[]; negative=[]
for row,rec in zip(rows,records):
 b,c=[row['models'][k]['full'] for k in ['H0','H1']]
 dr=c['rms_FS']-b['rms_FS'];dp=c['peak_FS']-b['peak_FS']
 if dr>0 or dp>0:regressions.append({'index':row['index'],'id':row['id'],'rms_increase_FS':dr,'peak_increase_FS':dp})
 if not row['silence'] and b['rms_FS']>1e-5 and c['rms_FS']<=.99*b['rms_FS'] and c['peak_FS']<=.99*b['peak_FS']:qualifying.append(row['id'])
 case=rec['case'];zero=case['parameters']['Color']==0 and all(e['parameters'].get('Color',0)==0 for e in case.get('events',[]))
 if zero:negative.append({'index':row['index'],'id':row['id'],'exact':row['models']['H0']['raw_sha256']==row['models']['H1']['raw_sha256']})
lost=[z['id'] for z in rows if z['models']['H0']['full']['pass_1e_6'] and not z['models']['H1']['full']['pass_1e_6']]
screen={'strict_pass':all(z['nonregression'] for z in rows),'engineering_pass':False,'finite':r['all_finite'],'baseline_goldens_exact':r['baseline_goldens_exact'],'lost_passes':lost,'qualifying_improvements':qualifying,'max_rms_increase_FS':max([0]+[x['rms_increase_FS'] for x in regressions]),'max_peak_increase_FS':max([0]+[x['peak_increase_FS'] for x in regressions]),'negative_controls':negative,'regressions':regressions}
screen['engineering_pass']=r['all_finite'] and r['baseline_goldens_exact']==159 and not lost and bool(qualifying) and screen['max_rms_increase_FS']<=1e-6 and screen['max_peak_increase_FS']<=1e-6 and all(x['exact'] for x in negative)
runner.dump(HERE/'SCREENS.json',screen)
print(json.dumps({k:v for k,v in screen.items() if k not in ['negative_controls','regressions']}),flush=True)
