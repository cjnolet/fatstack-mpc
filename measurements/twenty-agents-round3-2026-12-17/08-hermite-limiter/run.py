from pathlib import Path
import sys,json,hashlib
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'shared'))
from runner_store import trial,dump,sha
base=(HERE.parent/'shared/baseline.cpp').read_text()
old='''        if (argument >= 8) return std::copysign(ceiling, value);
        const double position = argument * (tableSize / 8.0);
        const auto index = static_cast<size_t>(position);
        const double fraction = position - double(index);
        const double shaped = tanhValues[index] + fraction * (tanhValues[index + 1] - tanhValues[index]);'''
new='''        if (argument >= 1) return std::copysign(ceiling, value);
        // Cubic Hermite: endpoint values 0,1 and endpoint slopes 1,0.
        const double shaped = argument + argument * argument - argument * argument * argument;'''
assert base.count(old)==1
candidate=base.replace(old,new)
protocol={'mechanism':'Cubic Hermite t+t^2-t^3 for 0<t<1; clamp at1; original linear below knee; same start/span/ceiling and all other DSP including short-wake unchanged','fit':False,'records':'all known shared159, full raw stereo with startup/automation/silence/tails','strict':'finite/exact159 H0 goldens, every-record RMS and peak nonregression, no lost1e-6 peak pass','engineering':'finite/exact159 H0 goldens; no lost1e-6 pass; all RMS and peak error increases <=1e-6FS; >=1 nonsilent H0 RMS>1e-5 record improves BOTH RMS and peak >=1%; silence exact negative controls','prior_scope':'Prior rational knee u*(27+u*u)/(27+9*u*u), analytical tanh and table/float variants differ. Prior two twenty tables reviewed. Old cubic search pending source identification; no cubic matches in measurements sources.'}
dump(HERE/'PROTOCOL.json',protocol)
dump(HERE/'OUTER-FROZEN.json',{'before_candidate_execution':True,'files':{str(HERE/'run.py'):sha(HERE/'run.py'),str(HERE/'PROTOCOL.json'):sha(HERE/'PROTOCOL.json')}})
r=trial(HERE/'trial',candidate,protocol)
rows=r['rows'];lost=[x for x in rows if x['models']['H0']['full']['pass_1e_6'] and not x['models']['H1']['full']['pass_1e_6']]
reg=[x for x in rows if not x['nonregression']]
tol=[x for x in rows if any(x['models']['H1']['full'][k]-x['models']['H0']['full'][k]>1e-6 for k in ['rms_FS','peak_FS'])]
meaning=[x for x in rows if not x['silence'] and x['models']['H0']['full']['rms_FS']>1e-5 and all(x['models']['H1']['full'][k]<=.99*x['models']['H0']['full'][k] for k in ['rms_FS','peak_FS'])]
controls=[x for x in rows if x['silence'] and x['models']['H0']['raw_sha256']!=x['models']['H1']['raw_sha256']]
gates={'strict_pass':all(x['nonregression'] for x in rows) and bool(meaning),'engineering_pass':not lost and not tol and bool(meaning) and not controls,'lost_passes':len(lost),'strict_regressions':len(reg),'engineering_tolerance_failures':len(tol),'meaningful_records':len(meaning),'silence_control_failures':len(controls),'worst_rms_increase':max(x['models']['H1']['full']['rms_FS']-x['models']['H0']['full']['rms_FS'] for x in rows),'worst_peak_increase':max(x['models']['H1']['full']['peak_FS']-x['models']['H0']['full']['peak_FS'] for x in rows)}
dump(HERE/'GATES.json',gates)
dump(HERE/'FAILURES.json',{'strict':reg,'engineering_tolerance':tol,'lost_passes':lost,'silence_controls':controls,'meaningful':meaning})
print(json.dumps(gates),flush=True)
