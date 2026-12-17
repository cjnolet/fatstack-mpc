from pathlib import Path
import sys,json,hashlib
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parent; SH=ROOT.parent/'shared';sys.path.insert(0,str(SH));import runner
s=(SH/'baseline.cpp').read_text()
a='float smoothFloat(float state, float target, float decay) {'
pos=s.index('\n}\n}',s.index(a))+2
s=s[:pos]+'''
// Scalar exact reset-seed replay, with no cap or approximated trajectory.
// Test absorption after a real step to preserve opposite signed zero.
float replayShortWake(float seed,float target,float decay,uint64_t steps) {
    for(uint64_t n=0;n<steps;++n) {
        seed=smoothFloat(seed,target,decay);
        if(std::memcmp(&seed,&target,sizeof(float))==0) break;
    }
    return seed;
}
'''+s[pos:]
s=s.replace('            const bool gainExpired=', '            const bool gainWasAsleep=!idleGates[3].awake;\n            const uint64_t gainQuiet=idleGates[3].quiet;\n            const bool gainExpired=')
s=s.replace('            if(gainExpired && gainAwake) inputGainState=static_cast<float>(targetInputGain);','''            if(gainWasAsleep && gainAwake) inputGainState=gainExpired
                ?static_cast<float>(targetInputGain)
                :replayShortWake(0.f,static_cast<float>(targetInputGain),controlDecay,gainQuiet);''')
s=s.replace('            const bool compExpired=', '            const bool compWasAsleep=!idleGates[4].awake;\n            const uint64_t compQuiet=idleGates[4].quiet;\n            const bool compExpired=')
s=s.replace('            if(compExpired && compAwake) { makeupDbState=targetMakeupDb;thresholdState=targetThreshold; }','''            if(compWasAsleep && compAwake) {
                makeupDbState=compExpired?targetMakeupDb:replayShortWake(1.f,targetMakeupDb,controlDecay,compQuiet);
                thresholdState=compExpired?targetThreshold:replayShortWake(1.f,targetThreshold,controlDecay,compQuiet);
            }''')
(ROOT/'candidate.cpp').write_text(s)
EX=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v21-2026-12-16/control-wake-catchup/executor')
records=runner.datasets(); excluded=[]
def conv(v):return dict(zip(['Output','Fatness','Color','Gain'],v[:3]+[(72*v[3]-36+24)/48]))
for r in json.loads((EX/'KNOWN-994-v2.json').read_text())['records']:
 if r['panel']=='known930':continue
 z=r['row'];vs=[z['initial']]+[e['values'] for e in z['events']]
 if any(abs(72*v[3]-36)>24 for v in vs):excluded.append(r['key']);continue
 records.append(dict(id='v21/'+r['key'],cohort='v21-compatible-prefix-factorial',rate=z['rate'],block=z['block'],input=r['input']['path'],reference=r['reference']['path'],case={'parameters':conv(z['initial']),'events':[{'frame':e['frame'],'parameters':conv(e['values'])} for e in z['events']]}))
(ROOT/'EXCLUDED.json').write_text(json.dumps(excluded,indent=2))
runner.trial(ROOT/'trial',s,{'hypothesis':'Isolated current-main exact scalar short-idle Gain/makeup/threshold reset-target catchup, prior to current chunk. Long-idle target seed unchanged.','scope':'selection only; main141 + physically compatible existing v21 prefix/factorial cases; excluded complete records with any physical Gain beyond +/-24; no clipping','optimization':'Scalar reference chosen after reviewing certified/paired/batched proof and known latency limits. No helper-only accuracy claim. Every state is independently replayed from its own reset seed and own stage quiet count; no history reuse shortcut.','source_sha256':hashlib.sha256(s.encode()).hexdigest(),'cpu':'Not realtime safe by construction; diagnostic pending. No hardware claim.'},records)
