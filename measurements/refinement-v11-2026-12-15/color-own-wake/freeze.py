#!/usr/bin/env python3
"""Freeze source/harness/all existing training bindings before build or outputs."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
import prepare as p
OUT=p.OUT
def main():
    assert not(OUT/'FROZEN-BEFORE-BUILD.json').exists() and not(OUT/'ROOT-GO.json').exists()
    assert not(OUT/'renders').exists() and not(OUT/'COMPILED-BEFORE-OUTPUT.json').exists()
    assert not list((OUT/'models').glob('*/render.dylib'))
    records=p.read(OUT/'RECORDS.json')['records'];assert len(records)==822
    files=p.inventory(OUT)
    source=p.CANONICAL/'plugins/Fatstack/src/Fatstack.cpp';assert p.sha(source)==p.RAW_SHA
    files[str(source)]=p.RAW_SHA
    assert p.sha(p.OLD/'render.dylib')==p.NATIVE_SHA;files[str(p.OLD/'render.dylib')]=p.NATIVE_SHA
    files|=p.inventory(OUT/'source209')
    for name in ['FROZEN-BEFORE.json','PROTOCOL.json','JOBS.json','RESULTS.json','OUTPUT-HASHES.json',
                 'PLAN-INPUT-AUDIT.json','SCORE-AUDIT.json','benchmark.py']:
        files[str(p.DATA/name)]=p.sha(p.DATA/name)
    for row in records:
        assert not row['case'].startswith('holdout') and row['kind'] in ['main','odd-block']
        for key in ['golden','reference']:
            assert p.sha(row[key])==row[key+'_sha256'],row[key]
            files[row[key]]=row[key+'_sha256']
        inp=Path(row['input']);files[str(inp)]=p.sha(inp)
        for meta in row['manifests'].values():files[meta]=p.sha(meta)
        for role in ['fatstack','reference']:
            plan=p.DATA/'plans'/(row['job']+'-'+role+'.json');files[str(plan)]=p.sha(plan)
    for q in [p.BASE/'measurements/refinement-v9-2026-12-15/gain-parameter-candidate/ARTIFACT-LOCK.json',
              p.BASE/'measurements/refinement-v9-2026-12-15/gain-parameter-candidate/SOURCE-FROZEN-BEFORE-BUILD.json',
              p.BASE/'measurements/refinement-v11-2026-12-15/three-knob-triage/REPORT.md',
              p.BASE/'measurements/refinement-v11-2026-12-15/three-knob-triage/WAKE-TRIAL-REVIEW.md',
              p.BASE/'measurements/refinement-v11-2026-12-15/current209-positiveF/BUILD.json',
              p.BASE/'tools/trial_color_ramp_v6.py',Path(sys.executable).resolve()]:files[str(q)]=p.sha(q)
    p.dump(OUT/'FROZEN-BEFORE-BUILD.json',{'status':'ROOT_REVIEW_REQUIRED_BEFORE_BUILD_OR_NATIVE_OUTPUT',
      'files':files,'records':822,'main_grid_automation':786,'odd_block_automation':36,'holdout_records':0,
      'canonical_source_sha256':p.RAW_SHA,'baseline_native_sha256':p.NATIVE_SHA,
      'source_refactor_sha256':p.sha(OUT/'models/refactor/model.cpp'),
      'source_own_wake_sha256':p.sha(OUT/'models/own-wake/model.cpp'),
      'source_diff':str(OUT/'SOURCE-DIFFS.patch'),'protocol_sha256':p.sha(OUT/'PROTOCOL.json'),
      'root_GO_schema':{'frozen_before_build_sha256':'SHA256ofthisfile','stages':['build','parity','variant']},
      'no_build_library_load_audio_or_production_Git_UI_device_changes':True})
    print('FreezeSHA',p.sha(OUT/'FROZEN-BEFORE-BUILD.json'),'pins',len(files))
if __name__=='__main__':main()
