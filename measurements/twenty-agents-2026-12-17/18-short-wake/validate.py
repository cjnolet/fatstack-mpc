from pathlib import Path
import sys,json,hashlib
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT.parent/'shared'));import runner
s=(ROOT/'candidate.cpp').read_text();assert hashlib.sha256(s.encode()).hexdigest()=='709dc0e8aef099b9bc5bd0df795e02548b32c4acbebcbb6b17f9b1b11b74e746'
EX=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v21-2026-12-16/control-wake-catchup/executor')
def conv(v):return dict(zip(['Output','Fatness','Color','Gain'],v[:3]+[(72*v[3]-36+24)/48]))
records=[];excluded=[]
for r in json.loads((EX/'KNOWN-994-v2.json').read_text())['records']:
 if r['panel']!='known930':continue
 z=r['row'];vs=[z['initial']]+[e['values'] for e in z['events']]
 if any(abs(72*v[3]-36)>24 for v in vs):excluded.append(r['key']);continue
 records.append(dict(id='v21/'+r['key'],cohort='v21-compatible-known930',rate=z['rate'],block=z['block'],input=r['input']['path'],reference=r['reference']['path'],case={'parameters':conv(z['initial']),'events':[{'frame':e['frame'],'parameters':conv(e['values'])} for e in z['events']]}))
(ROOT/'VALIDATION-EXCLUDED.json').write_text(json.dumps(excluded,indent=2))
runner.trial(ROOT/'validation',s,{'hypothesis':'Frozen exact scalar short-wake current-main backport; no changes after initial165 panel.','source_sha256':hashlib.sha256(s.encode()).hexdigest(),'scope':'Known preexisting selection/research data only; 558 physically matched full records with no +/-24 clipping. No independent unseen-validation claim. No old-source golden asserted.'},records)
