from pathlib import Path
import sys,json,hashlib,gzip,io,csv
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'shared'))
import runner_store as runner

def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
base=(ROOT.parent/'shared/baseline.cpp').read_text()
point='    const double alpha = sine * std::sinh((std::log(2.0) / 2) * 1.893 * w / sine);'
assert base.count(point)==1
candidate=base.replace(point,"""    const double halfwidth = std::pow(2.0, 1.893 / 2);
    const double edgeL = frequency / halfwidth, edgeH = std::min(frequency * halfwidth, .45 * rate);
    const double gcenter = std::tan(w / 2);
    const double gl = std::tan(pi * edgeL / rate), gh = std::tan(pi * edgeH / rate);
    const double q = gcenter / (gh - gl);
    const double alpha = sine / (2 * q);""")
(ROOT/'candidate.cpp').write_text(candidate)
protocol={
 'mechanism':'One global Color bandwidth definition: h=2^(1.893/2), edges f/h and min(f*h,.45rate), gcenter=tan(w/2), Q=gcenter/(tan(pi*edgeH/rate)-tan(pi*edgeL/rate)), alpha=sin(w)/(2Q). Retain nominal center,8C gain,BW1.893, target clocks,state/audio and all helpers. No fit.',
'prior_scope':'Reviewed round1 and round2 experiment tables, round2/03 constant-Q and /04 fitted scalar BW, and old measurements .md/.py/.cpp keyword search prewarp/bandedge. Only earlier HP tan-prewarp mention found, no exact digital Color band-edge prewarp implementation. Constant-Q removes w/sin globally; scalar fit retains RBJ local warp. This is a distinct bounded bandwidth-definition alternative, not a claim of exact same BW.',
'controls':'No exact nonzero negative-control required: Color0 arithmetic cancellation can change words. Silence should remain exact and is checked. Low-frequency Q tends 1/(h-1/h), same RBJ low-frequency limit. Keeping nominal center instead of sqrt(gl*gh) does not enforce both warped edge half-gain locations; upper-edge cap can produce asymmetry. All unrelated source unchanged.',
'strict_gate':'159 H0 goldens exact; all finite; no lost1e-6 peak pass; every record full raw stereo RMS/peak nonregression; at least one improvement.',
'engineering_gate':'159 H0 exact and all finite; no lost1e-6 peak pass; every full raw RMS and peak error increase <=1e-6 FS; at least one nonsilent H0 RMS>1e-5 FS record improves BOTH RMS and peak >=1%.',
'policy':'Known shared159 selection/regression only. No fit, sweep, tables, correction, alignment, normalization or trimming; no reference acquisition or private binary inspection. One frozen candidate, no tuning.',
'outer_script_sha256':sha(Path(__file__)),
}
dump(ROOT/'PROTOCOL.json',protocol)
# Deterministic formula-only low-frequency check before audio; no candidate execution or tuning.
import math
h=2**(1.893/2); checks=[]
for ratio in [1e-8,1e-6,1e-4,.01,.1]:
 w=2*math.pi*ratio
 q=math.tan(w/2)/(math.tan(math.pi*min(ratio*h,.45))-math.tan(math.pi*ratio/h))
 alpha=math.sin(w)/(2*q)
 rbj=math.sin(w)*math.sinh(math.log(2)/2*1.893*w/math.sin(w))
 checks.append({'f_over_rate':ratio,'Q':q,'Q_relative_to_low_limit':q*(h-1/h),'alpha_over_RBJ':alpha/rbj})
assert abs(checks[0]['Q_relative_to_low_limit']-1)<1e-12
assert abs(checks[0]['alpha_over_RBJ']-1)<1e-12
dump(ROOT/'LOW-FREQUENCY-CHECK.json',{'low_frequency_Q':1/(h-1/h),'checks':checks,'not_exact_edges':'nominal tan-center retained; generally gcenter^2 != gl*gh; capped upper edge adds asymmetry'})
dump(ROOT/'PRE-OUTPUT-FREEZE.json',{'before_any_candidate_execution':True,'files':{str(p):sha(p) for p in [Path(__file__).resolve(),ROOT/'candidate.cpp',ROOT/'PROTOCOL.json',ROOT/'LOW-FREQUENCY-CHECK.json',ROOT.parent/'shared/runner_store.py']}})
result=runner.trial(ROOT/'trial',candidate,protocol)
rows=result['rows'];strict=[];bounded=[];meaningful=[];lost=[]
for r in rows:
 b,c=[r['models'][m]['full'] for m in ['H0','H1']]
 r['rms_delta_FS']=c['rms_FS']-b['rms_FS'];r['peak_delta_FS']=c['peak_FS']-b['peak_FS']
 if not r['nonregression']:strict.append(r)
 if r['rms_delta_FS']>1e-6 or r['peak_delta_FS']>1e-6:bounded.append(r)
 if b['pass_1e_6'] and not c['pass_1e_6']:lost.append(r)
 if not r['silence'] and b['rms_FS']>1e-5 and c['rms_FS']<=.99*b['rms_FS'] and c['peak_FS']<=.99*b['peak_FS']:meaningful.append(r)
index=[]
for r in rows:
 arrays=[]
 for model in ['H0','H1']:
  p=ROOT/'trial/audio'/model/f"{r['index']:03d}.npy.gz"
  with gzip.open(p,'rb') as f:raw=f.read()
  a=np.load(io.BytesIO(raw),allow_pickle=False);assert np.isfinite(a).all()
  assert hashlib.sha256(a.tobytes()).hexdigest()==r['models'][model]['raw_sha256']
  arrays.append(a)
  index.append({'index':r['index'],'id':r['id'],'model':model,'path':str(p.relative_to(ROOT)),'shape':list(a.shape),'dtype':str(a.dtype),'npy_sha256':hashlib.sha256(raw).hexdigest(),'raw_sha256':r['models'][model]['raw_sha256']})
 r['changed_words']=int(np.count_nonzero(arrays[0].view(np.uint32)!=arrays[1].view(np.uint32)))
screens={'strict_pass':not strict and any(r['rms_delta_FS']<0 for r in rows),'strict_failure_count':len(strict),'engineering_pass':not bounded and not lost and bool(meaningful),'engineering_bound_failure_count':len(bounded),'meaningful_improvement_count':len(meaningful),'meaningful_improvement_ids':[r['id'] for r in meaningful],'lost_passes':[r['id'] for r in lost],'max_rms_increase_FS':max(r['rms_delta_FS'] for r in rows),'max_peak_increase_FS':max(r['peak_delta_FS'] for r in rows),'changed_records':sum(r['changed_words']>0 for r in rows),'all_318_compressed_arrays_verified':True,'baseline_goldens_exact':result['baseline_goldens_exact'],'all_finite':True,'silence_records':sum(r['silence'] for r in rows),'silence_changed_records':sum(r['silence'] and r['changed_words']>0 for r in rows)}
dump(ROOT/'SCREENS.json',screens);dump(ROOT/'FAILURES.json',{'strict':strict,'engineering_bounds':bounded,'lost_passes':lost});dump(ROOT/'ALL-RECORDS.json',rows);dump(ROOT/'ARRAY-INDEX.json',index)
for p,h in json.loads((ROOT/'PRE-OUTPUT-FREEZE.json').read_text())['files'].items():assert sha(Path(p))==h
for p,h in json.loads((ROOT/'trial/FROZEN-BEFORE.json').read_text())['files'].items():assert sha(Path(p))==h
print(json.dumps(screens),flush=True)
