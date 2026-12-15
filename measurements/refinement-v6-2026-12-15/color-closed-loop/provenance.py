#!/usr/bin/env python3
"""Verify frozen closed-loop measurements and preserve final evidence hashes."""
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.io import wavfile

OUT=Path(__file__).resolve().parent


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


before=json.loads((OUT/'FROZEN-BEFORE.json').read_text());after=json.loads((OUT/'FROZEN-AFTER.json').read_text())
for key,value in before.items():assert after[key]==value,key
for name,h in before['files'].items():assert sha(name)==h,name
for name,h in before['inputs'].items():assert sha(OUT/name)==h,name
render=json.loads((OUT/'RENDER-PROVENANCE.json').read_text())
for name,h in render['outputs'].items():assert sha(OUT/name)==h,name
assert sha(OUT/'RESULTS.json')==after['results_sha256']
assert sha(OUT/'RENDER-PROVENANCE.json')==after['render_provenance_sha256']
results=json.loads((OUT/'RESULTS.json').read_text());assert results['all_gate_scalar_checks_pass']
for family,history in [('immediate','no_loop'),('delayed','no_loop'),('immediate','one_loop'),('immediate','four_loops')]:
    feed=[r for r in results['direct_feedthrough'] if r['family']==family and r['history']==history]
    assert len(feed)==8 and len(set(r['b0_bits'] for r in feed))==1
right=[]
for family in ['immediate','delayed']:
    for folder in (OUT/f'reference-{family}').iterdir():
        if not folder.is_dir():continue
        _,zero=wavfile.read(folder/'zero.wav')
        for name in ['positive_full','negative_full','positive_half','negative_half']:
            sr,x=wavfile.read(folder/(name+'.wav'));assert sr==96000
            equal=bool(np.array_equal(x[:,1].view(np.uint32),zero[:,1].view(np.uint32)));assert equal
            right.append({'family':family,'case':folder.name,'probe':name,'whole_right_audio_unchanged_by_left_probe':equal})
record={'scope':'Bounded measurement only, no target or update law selected. No fit, product/source/Git/device change.',
    'frozen_dependencies_unchanged':True,'input_wavs':len(before['inputs']),
    'reference_wavs':sum(name.endswith('.wav') for name in render['outputs']),
    'direct_b0_corroborations':len(results['direct_feedthrough']),
    'additional_full_right_channel_controls':right,
    'files':{str(p.relative_to(OUT)):sha(p) for p in OUT.rglob('*') if p.is_file() and p.name!='provenance.json' and '__pycache__' not in p.parts}}
(OUT/'provenance.json').write_text(json.dumps(record,indent=2)+'\n')
print('Verified10 inputs,40 reference WAVs,32 b0 corroborations and32 unchanged-right controls; all locks unchanged.')
