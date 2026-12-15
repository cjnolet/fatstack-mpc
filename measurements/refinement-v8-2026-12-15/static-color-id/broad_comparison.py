#!/usr/bin/env python3
"""Broaden the unchanged single float-target hypothesis on existing data only."""
import argparse,hashlib,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;PARENT=HERE/'arithmetic-comparison';OUT=PARENT/'broad1056';ROOT=HERE.parents[2]
STAGE=ROOT/'measurements/refinement-v8-2026-12-15/stage-rounding'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
def prepare():
 OUT.mkdir();(OUT/'DATASETS.json').write_bytes((STAGE/'DATASETS.json').read_bytes());(OUT/'native-build').symlink_to(PARENT/'native-build',target_is_directory=True)
 assert sha(PARENT/'H1.cpp')=='ad01c15618d6b9e4c3142a6d3b74fe681646e0d106d6fb1c81b4a4a242f2adee'
 declaration={'scope':'Existing-selection expansion of exact frozen H1; no source, constant, coefficient, fit or history-policy changes.',
  'H0_sha256':sha(PARENT/'H0.cpp'),'H1_sha256':sha(PARENT/'H1.cpp'),'cases':1056,'reference_cases':943,'other_guards':'Nine Output mapping plus104 static-history recordings; no reference claim for these guards.',
  'gate':['All1056 H0 outputs reproduce existing ARM goldens exactly; all H1 finite.',
   'Audio-only mean full raw RMS strictly improves separately in each of legacy616/v6fresh243/v7ref84 at each of44100/48000/96000.',
   'No corpus/rate full raw worst maximum increases by more than1e-6FS.',
   'No corpus/rate static C0 control1e-6 pass count decreases.',
   'All162 nonstatic four-knob and72 nonstatic Color windows remain within1e-6FS of own static output.'],
  'decision':'Any failure rejects promotion. A passing existing-data selection still requires independent new reference/plugin validation; no LUT, endpoint patch or old-ramp promotion.',
  'implementation':'Reuse immutable evaluator/summarizer from stage-rounding with a different evidence root and the exact previously compiled H0/H1 libraries. No shared source edit.'}
 dump(OUT/'DECLARATION.json',declaration)
 files={}
 old=json.loads((STAGE/'FROZEN-BEFORE.json').read_text())
 for p,h in old['files'].items():
  if not Path(p).is_relative_to(STAGE):files[p]=h
 parent=json.loads((PARENT/'FROZEN-BEFORE.json').read_text());files.update(parent['files'])
 builds={}
 for model in ['H0','H1']:
  paths={str(p.relative_to(PARENT)):sha(p) for p in (PARENT/'native-build'/model).iterdir() if p.is_file()}
  builds[model]={'files':paths,'command':parent['builds'][model]['command'],'same_previously_frozen_binary':True}
 dump(OUT/'BUILD-FROZEN-BEFORE.json',{'before_broad_native_outputs':True,'builds':builds})
 for p in [Path(__file__),STAGE/'run.py',OUT/'DATASETS.json',OUT/'DECLARATION.json',OUT/'BUILD-FROZEN-BEFORE.json']:
  files[str(p)]=sha(p)
 for p,h in files.items():assert sha(Path(p))==h,p
 dump(OUT/'FROZEN-BEFORE.json',{'before_broad_native_outputs':True,'parent_hypothesis_lock_sha256':sha(PARENT/'FROZEN-BEFORE.json'),'files':files});print('Frozen unchanged H1 and all1056 existing cases before broad scores.',flush=True)
def run(stage):
 spec=importlib.util.spec_from_file_location('frozen_existing_evaluator',STAGE/'run.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);module.OUT=OUT
 getattr(module,stage)()
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('stage',choices=['prepare','evaluate','summarize']);a=p.parse_args();prepare() if a.stage=='prepare' else run(a.stage)
