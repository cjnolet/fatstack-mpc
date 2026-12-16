#!/usr/bin/env python3
"""Descriptive breakdown; leaves the originally declared failed gate intact."""
from pathlib import Path
import hashlib,json,xml.etree.ElementTree as ET
P=Path(__file__).resolve().parent
sdk=[];desktop=[]
for name in ['raw208-sdk.json','ui20-sdk.json','new209-own-sdk.json']:
    r=json.loads((P/name).read_text())
    for version in [1,2]:
        rows=[x for x in r['cases'] if x['chunk_version']==version]
        sdk.append({'report':name,'chunk_version':version,'count':len(rows),'exact_plain_recalls':sum(x['plain_delta']==0 for x in rows),'maximum_plain_delta_db':max(abs(x['plain_delta']) for x in rows),'maximum_other_common_control_delta':max(abs(x['new_parameters'][k]-x['old_parameters'][k]) for x in rows for k in ['output','fatness','color']),'outside_declared_tolerance':[x for x in rows if abs(x['plain_delta'])>2e-5]})
for name in ['raw208-desktop-recalled.json','new209-own-desktop-recalled.json']:
    r=json.loads((P/name).read_text());rows=r['cases']
    desktop.append({'report':name,'count':len(rows),'exact_first_plain_recalls':sum(x['plain_delta']==0 for x in rows),'maximum_first_plain_delta_db':max(abs(x['plain_delta']) for x in rows),'maximum_five_repeat_delta_from_first_db':max(abs(y-x['result_plain']) for x in rows for y in x['five_repeated_plain_recalls']),'maximum_total_delta_after_repeats_db':max(abs(y-x['source_plain']) for x in rows for y in x['five_repeated_plain_recalls']),'maximum_other_control_delta':max(abs(float(ET.fromstring(x['result_xml']).attrib[k])-float(ET.fromstring(x['source_xml']).attrib[k])) for x in rows for k in ['output','fatness','color'])})
(P/'STATE-BREAKDOWN.json').write_text(json.dumps({'sdk':sdk,'desktop':desktop,'primary_gate':'RESULTS.json is unchanged: blanket 2e-5dB recall gate fails SDKv2 nearzero migration.'},indent=2)+'\n')
selected=sorted(q for q in P.rglob('*') if q.is_file() and q.suffix in ['.cpp','.py','.json','.jsonl','.md','.log'])
manifest={str(q.relative_to(P)):hashlib.sha256(q.read_bytes()).hexdigest() for q in selected if q.name!='CHECKPOINT-MANIFEST.json'}
(P/'CHECKPOINT-MANIFEST.json').write_text(json.dumps({'text_evidence_only':manifest,'local_only':'Compiled host/object, generated .bin saved states and parameter-audit executables stay local. Attempt1 evidence retained separately; no candidate/source/artifact changes.'},indent=2)+'\n')
