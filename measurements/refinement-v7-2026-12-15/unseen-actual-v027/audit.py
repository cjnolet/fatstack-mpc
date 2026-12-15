#!/usr/bin/env python3
"""Separate raw-audio/hash/manifest verification; no new renders or fitting."""
import hashlib,json
from pathlib import Path
import numpy as np
from scipy.io import wavfile
P=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
pin=read(P/'FROZEN-BEFORE.json')
for lock in [pin,read(P/'ARTIFACT-METADATA-LOCK.json')]:
 for f,h in lock['files'].items():assert sha(Path(f))==h,f
assert sha(P/'INPUTS-LOCK.json')==pin['inputs_lock_sha256']
metadata=[];wavcount=0
for role in ['reference','old-arm64','old-x86_64','new-arm64','new-x86_64']:
 for run in read(P/f'RENDER-{role}.json')['runs']:
  assert run['returncode']==0
  for f,h in run['files'].items():assert sha(P/f)==h,f;wavcount+=int(f.endswith('.wav'))
  cases=read(Path(run['plan']))['cases']
  for c in cases:
   m=read(P/'renders'/role/run['name']/c['name']/'manifest.json')
   assert m['plugin_version']==('1.4.1.0' if role=='reference' else '0.2.6' if role.startswith('old') else '0.2.7')
   expected_path='/Library/Audio/Plug-Ins/VST3/SausageFattener.vst3' if role=='reference' else pin['old_bundle' if role.startswith('old') else 'new_bundle']
   assert m['plugin']==expected_path
   metadata.append({'role':role,'suite':run['suite'],'rate':run['rate'],'block':run['block'],'case':c['name'],'plugin_version':m['plugin_version'],
    'requested_normalized':m['normalized_parameters'],'requested_float32_words':{k:int(np.float32(v).view(np.uint32)) for k,v in m['normalized_parameters'].items()},
    'actual_public_parameter_metadata':m['actual_parameters'],'scope':'Hostreportedinitialpublicparameters; referenceinternalstate/plainisopaque. Automationrequestsremaininrenderedmanifest.'})
result=read(P/'RESULTS.json');checks=0;records=[]
for r in result['records']:
 arrays={}
 for role,digest in r['raw_audio_sha256'].items():
  sr,x=wavfile.read(P/'renders'/role/r['name']/r['case']/r['probe']);assert sr==r['rate'] and x.dtype==np.float32 and x.shape==(round(2.4*sr)+17,2) and np.isfinite(x).all()
  assert hashlib.sha256(x.tobytes()).hexdigest()==digest
  arrays[role]=x
 pairs=[('architecture',key,a,b) for key,a,b in [('new_ARM_vs_old_ARM','new-arm64','old-arm64'),('old_x64_vs_old_ARM','old-x86_64','old-arm64'),('new_x64_vs_new_ARM','new-x86_64','new-arm64')]]
 if r['reference_accuracy'] is not None:pairs += [('reference_accuracy',role,role,'reference') for role in ['old-arm64','old-x86_64','new-arm64','new-x86_64']]
 for category,key,a,b in pairs:
  x,y=arrays[a],arrays[b];e=x.astype(np.float64)-y.astype(np.float64);m=r[category][key]
  assert float(np.abs(e).max())==m['max_abs_error']
  assert float(np.sqrt(np.square(e).sum()/e.size))==m['rmse']
  assert (x.tobytes()==y.tobytes())==m['audio_bytes_equal']
  assert int(np.count_nonzero(np.abs(e)>1e-6))==m['samples_over_1e_minus6'];checks+=1
 records.append({'suite':r['suite'],'rate':r['rate'],'block':r['block'],'case':r['case'],'probe':r['probe'],'models_verified':len(arrays)})
assert wavcount==456 and len(records)==93 and checks==615
audio=[r for r in result['records'] if r['reference_accuracy'] is not None and r['role']=='audio']
changes={}
for name,key in [('rms','rmse'),('maximum','max_abs_error')]:
 differences=[r['reference_accuracy']['new-x86_64'][key]-r['reference_accuracy']['old-x86_64'][key] for r in audio]
 changes[name]={'improved':sum(v<0 for v in differences),'regressed':sum(v>0 for v in differences),'equal':sum(v==0 for v in differences)}
dump(P/'PARAMETER-METADATA.json',{'scope':'Publicinitialhostmetadatafromallfrozenactualmanifests; no claimedopaqueinternalreferenceplainvalue.','records':metadata})
dump(P/'INDEPENDENT-AUDIT.json',{'all_dependency_and_recording_hashes_unchanged':True,'recordings_verified':wavcount,'product_conditions':len(records),'independently_recomputed_raw_metric_comparisons':checks,
 'reference_audio_cases':len(audio),'Intel_reference_error_changes_audio_only':changes,'records':records,'audit_script_sha256':sha(Path(__file__)),
 'limitation':'Auditofthisfixedcohortonly; preservation/CPUequalitydoesnotestablishreferenceequalityorperceptualidentity.'})
print(json.dumps({'WAVs':wavcount,'product_conditions':len(records),'raw_comparisons':checks,'Intel_reference_error_changes_audio_only':changes},indent=2))
