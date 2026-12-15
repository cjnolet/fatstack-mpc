#!/usr/bin/env python3
"""Summarize frozen history observations without selecting a target law."""
import csv
import hashlib
import json
from pathlib import Path

OUT=Path(__file__).resolve().parent


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.write_text(json.dumps(d,indent=2,allow_nan=False)+'\n')


data=json.loads((OUT/'RESULTS.json').read_text());assert data['all_gate_scalar_checks_pass']
histories=[('immediate','no_loop'),('delayed','no_loop'),('immediate','one_loop'),('immediate','four_loops')]
rows=[]
for family,history in histories:
    feed=[r for r in data['direct_feedthrough'] if r['family']==family and r['history']==history]
    assert len(feed)==8 and len(set(r['b0_bits'] for r in feed))==1
    eq=[r for r in data['equation_centers'] if r['family']==family and r['history']==history]
    assert len(eq)==2
    for key in ['a1_center_bits','a2_center_bits','b2_center_bits']:assert len(set(r[key] for r in eq))==1
    raw=next(r for r in data['history_comparisons'] if r['family']==family and r['history']==history and r['probe']=='positive_full')
    rows.append({'family':family,'history':history,'b0':feed[0]['b0_direct'],'b0_bits':feed[0]['b0_bits'],
        'b0_ULP_from_immediate_no_loop':feed[0]['b0_bits']-1067434512,
        'a1_equation_center_bits':eq[0]['a1_center_bits'],'a2_equation_center_bits':eq[0]['a2_center_bits'],
        'b2_equation_center_bits':eq[0]['b2_center_bits'],
        'left_endpoint_max_vs_baseline':raw['complete_left_endpoint_vs_immediate_no_loop']['max_abs_difference'],
        'left_endpoint_rms_vs_baseline':raw['complete_left_endpoint_vs_immediate_no_loop']['rms_difference']})
summary={'scope':'Four frozen Color histories; direct b0 and conditional equation centers only. No target/BW fit, endpoint lookup or newly selected production algorithm.',
    'all_gates_pass':True,'histories':rows,
    'component_spans_float_bits':{key:max(r[key] for r in rows)-min(r[key] for r in rows)
        for key in ['b0_bits','a1_equation_center_bits','a2_equation_center_bits','b2_equation_center_bits']},
    'interpretation':[
        'Delayed first wake changes directb0 by−3ULP; it is an initialization/history observation, not proof that the held endpoint equals an intended target.',
        'One/four closed loops retain identical first two odd impulse samples while later response changes. Unchangedb0 does not imply an unchanged coefficient vector.',
        'Theb2 equation centers differ by24ULP between one/four loops. Centers are not exact-bit selections; observed spans do not exceed the conditional32ULP fixed-target self-correcting box.',
        'No netb0 walk does not globally reject previous-target accumulation; rounding drift can be component dependent or cancel.',
        'Neither general law is uniquely selected. Require a candidate to predict all histories/control phases with unchanged targets before another frozen independent sequence.']}
write(OUT/'SUMMARY.json',summary)
with (OUT/'history-summary.csv').open('w',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
print(json.dumps(summary,indent=2))
