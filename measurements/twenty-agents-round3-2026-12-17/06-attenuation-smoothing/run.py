from pathlib import Path
import sys, json, shutil, hashlib
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'shared'))
from runner_gzip import trial, dump
base=(HERE.parent/'shared/baseline.cpp').read_text()
old='''                envelope+=(level>envelope?attack:release)*(level-envelope);
                const double ratio=envelope/(p[n].threshold*detectorNormalization);
                const double reduction=activated && ratio>1
                    ?fatstackMath::pow(static_cast<float>(std::min(ratio,double(std::numeric_limits<float>::max()))),-.9f):1;'''
new='''                const double ratio=level/(p[n].threshold*detectorNormalization);
                const double desiredAttenuation=activated && ratio>1
                    ?fatstackMath::pow(static_cast<float>(std::min(ratio,double(std::numeric_limits<float>::max()))),-.9f):1;
                attenuation+=(desiredAttenuation<attenuation?attack:release)*(desiredAttenuation-attenuation);
                const double reduction=attenuation;'''
assert base.count(old)==1
candidate=base.replace(old,new)
assert candidate.count('envelope = 0')==2
candidate=candidate.replace('envelope = 0','attenuation = 1')
assert 'envelope+=' not in candidate
protocol={
 'candidate':'Fixed production-coefficient feedforward linear-gain attenuation smoothing',
 'rule':'Stereo instantaneous level/(smoothed threshold*normalization), existing public float pow(ratio,-.9) above unity, unity otherwise. Double attenuation state initialized/reset to 1. Attack when desired<state, release otherwise. Original coefficients unchanged.',
 'prior_scope':'V5 domain_linear_gain already tested this topology with independently fitted attack .01526066517510429/release .0004594656072866297 in an isolated reference-F0 path, twice-through steady startup; rejected on independent validation. This bounded variant instead fixes original c655 attack/release, starts cold unity, and evaluates complete native current graph including moving threshold, startup, silence, idle, automation. No topology novelty claimed. Round1/2 tables and round2 power/log reports reviewed.',
 'unchanged':'Makeup, HP, Color, limiter, controls and clocks, short-initial-idle and long-idle helpers, parameter IDs/ranges, default 1x and wrapper latency.',
 'strict_gate':'All159 H0 goldens exact and finite; every-record peak and RMS nonregression; no lost 1e-6 FS peak pass. At least one RMS improvement needed.',
 'engineering_screen':'Finite/exact baseline; no lost 1e-6 pass; every record RMS and peak error increase <=1e-6 FS; at least one nonsilent H0 RMS>1e-5 FS record improves BOTH RMS and peak >=1%; silence exact negative controls.',
 'data':'All159 shared known selection/regression records; no independent validation claim; complete raw stereo no trim/alignment/normalization/output fit.',
 'freeze':'This script and protocol/source frozen before compile/output. One fixed candidate; no fitting or revision after results.'}
out=HERE/'trial'
assert not out.exists()
out.mkdir()
shutil.copyfile(__file__,out/'frozen-run.py')
r=trial(out,candidate,protocol)
rows=r['rows']; fail=[x for x in rows if not x['nonregression']]
dump(out/'FAILURES.json',fail)
eng=[]; material=[]; controls=[]
for x in rows:
 b=x['models']['H0']['full']; c=x['models']['H1']['full']
 if c['rms_FS']-b['rms_FS']>1e-6 or c['peak_FS']-b['peak_FS']>1e-6 or (b['pass_1e_6'] and not c['pass_1e_6']):eng.append(x)
 if not x['silence'] and b['rms_FS']>1e-5 and c['rms_FS']<=.99*b['rms_FS'] and c['peak_FS']<=.99*b['peak_FS']:material.append(x['index'])
 if x['silence'] and x['models']['H0']['raw_sha256']!=x['models']['H1']['raw_sha256']:controls.append(x['index'])
screen={'pass':not eng and bool(material) and not controls and r['all_finite'] and r['baseline_goldens_exact']==159,'error_increase_or_lost_pass_failures':len(eng),'material_both_improvements':material,'silence_negative_control_failures':controls,'strict_failures':len(fail),'all159_baseline_exact':r['baseline_goldens_exact']==159}
dump(out/'ENGINEERING-SCREEN.json',screen);dump(out/'ENGINEERING-FAILURES.json',eng)
print(json.dumps(screen),flush=True)
