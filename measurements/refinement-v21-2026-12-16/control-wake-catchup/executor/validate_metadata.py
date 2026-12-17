"""Source/JSON shape checks only; no numeric imports, asset open or DSP."""
from pathlib import Path
import hashlib
import json
import math
import re

OUT=Path(__file__).resolve().parent
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path):return json.loads(Path(path).read_text())
def vector(v):assert len(v)==4 and all(isinstance(x,(int,float))and math.isfinite(x)and 0<=x<=1 for x in v)
known=read(OUT/'KNOWN-994-v2.json')['records'];fresh=read(OUT/'FRESH-48.json')['records']
assert len(known)==994 and len(fresh)==48
for record in known+fresh:
    row=record['row']
    assert all(k in row for k in('key','rate','frames','block','prefix','initial','events','suite','kind','family','history','scalar'))
    assert row['rate']in(44100,48000,96000)and isinstance(row['frames'],int)and row['frames']>0
    assert isinstance(row['block'],int)and row['block']>0 and 0<=row['prefix']<row['frames']
    assert all(isinstance(row[k],str)for k in('key','suite','kind','family','history','scalar'))
    vector(row['initial']);frames=[]
    for event in row['events']:
        assert set(event)=={'frame','values'}and isinstance(event['frame'],int)and 0<=event['frame']<row['frames']
        vector(event['values']);frames.append(event['frame'])
    assert frames==sorted(set(frames))
    assert record['metric_kind']in('v20','Q','factorial')
    assert isinstance(record['require_H3_H2_complete_words'],bool)
    assert record['minimum_full_improvement']in(None,.01)
    if record['panel']=='fresh48':assert len(frames)==11 and row['frames']==row['prefix']+286650
    else:
        for name in('input','reference','h2'):
            item=record[name]
            assert Path(item['path']).is_absolute()and re.fullmatch('[0-9a-f]{64}',item['sha256'])and item['format']in('wav','npy')
        metric=record['h2_full_metric'];Q=record['metric_kind']=='Q'
        assert metric['sample_word_count'if Q else'words']==row['frames']*2
        for name in(('max_absolute_error_fs','error_rms_fs','reference_rms_fs')if Q else('peak_FS','rms_FS','reference_rms_FS')):
            assert isinstance(metric[name],(int,float))and math.isfinite(metric[name])and metric[name]>=0
assert len({x['key']for x in known})==994 and len({x['key']for x in fresh})==48
assert sum(x['minimum_full_improvement']==.01 for x in known)==18
negative=[x for x in known if'negative-silent-first/'in x['key']]
assert len(negative)==2 and all(x['require_H3_H2_complete_words']for x in negative)
for panel,expected in(('known930',930),('prefix48',48),('factorial16',16)):
    assert sum(r['panel']==panel for r in known)==expected
result={'all_pass':True,'known_rows':994,'fresh_rows':48,'all_required_shapes_fields_and_declared_asset_hashes_checked':True,
        'all18_individual_improvement_targets_retained':True,'both_negative_Gain_word_guards_explicit':True,
        'known_manifest_sha256':sha(OUT/'KNOWN-994-v2.json'),'fresh_manifest_sha256':sha(OUT/'FRESH-48.json'),
        'no_PCM_binary_numerical_recurrence_or_library_open':True}
with(OUT/'METADATA-SCHEMA-CHECKS.json').open('x')as f:json.dump(result,f,indent=2);f.write('\n')
print('all994+48 metadata schemas PASS; no assets opened')
