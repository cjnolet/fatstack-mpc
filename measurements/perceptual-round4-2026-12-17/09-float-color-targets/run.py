from pathlib import Path
import sys,json,hashlib
HERE=Path(__file__).resolve().parent
SHARED=HERE.parent/'shared'
sys.path.insert(0,str(SHARED))
from runner_store import trial,sha,dump
from perceptual import trial_scores
base=(SHARED/'baseline.cpp').read_text()
old='''    return {(1 + alpha * amplitude) * scale, -2 * cosine * scale,
            (1 - alpha * amplitude) * scale, -2 * cosine * scale, (1 - alpha / amplitude) * scale};'''
new='''    return {double(float((1 + alpha * amplitude) * scale)), double(float(-2 * cosine * scale)),
            double(float((1 - alpha * amplitude) * scale)), double(float(-2 * cosine * scale)), double(float((1 - alpha / amplitude) * scale))};'''
assert base.count(old)==1
candidate=base.replace(old,new)
(HERE/'candidate.cpp').write_text(candidate)
protocol={
 'experiment':'09-float-color-targets',
 'hypothesis':'Float-rounded Color target endpoints may address low-Color 96k endpoint residues while Double interpolation/DF1 remain inherited.',
 'candidate':'Only five explicit float casts widened to double in colorFilter return. Double RBJ calculation until final returns, Double interpolation/current coefficients, Double DF1 audio/states.',
 'preserved':'All controls, clocks, HP, gain/compressor shortwake helpers, 17 IDs/ranges/UI/presets, default1x/wrapper32frames. No separate Color0 branch.',
 'prior':'Deliberate perceptual reevaluation: v8 README float coefficient-target/double-state/absolute interpolation failed broad raw gate despite 3-6% selected Color.11 gains. Prior round1/2/3 experiment tables and round2/11 current coefficient rounding reviewed. Historical failures unchanged; distinct from07 incremental Float walk and08 Float audio.',
 'fit':'None. One fixed candidate. No tables/zeroColor patch/outputgain fit/alignment/normalization/trimming or new reference capture.',
 'data':'All159 known selection/regression records; not unseen validation.',
 'selection':'Shared frozen perceptual protocol; raw strict runner outcome retained as historical gate. No audibility certificate or listening result.',
 'outer_script_sha256':sha(__file__),
 'perceptual_sha256':sha(SHARED/'perceptual.py'),
 'perceptual_protocol_sha256':sha(HERE.parent/'PERCEPTUAL-PROTOCOL.md')
}
dump(HERE/'PRE-OUTPUT-FREEZE.json',{'before_build_or_audio':True,'files':{str(p):sha(p) for p in [Path(__file__),HERE/'candidate.cpp',SHARED/'perceptual.py',HERE.parent/'PERCEPTUAL-PROTOCOL.md']},'protocol':protocol})
raw=trial(HERE/'trial',candidate,protocol)
dump(HERE/'trial/FAILURES.json',[r for r in raw['rows'] if not r['nonregression']])
proxy=trial_scores(HERE/'trial')
dump(HERE/'PROXY-SUMMARY.json',{k:v for k,v in proxy.items() if k!='rows'})
print(json.dumps({k:v for k,v in proxy.items() if k!='rows'}),flush=True)
