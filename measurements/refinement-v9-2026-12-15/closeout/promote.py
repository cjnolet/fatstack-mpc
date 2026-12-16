from pathlib import Path
import hashlib, json, shutil, subprocess

BASE = Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc')
V9 = BASE / 'measurements/refinement-v9-2026-12-15'
TARGET = Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
H2 = V9 / 'gain-parameter-candidate'
UI = V9 / 'gain-ui21'
EXPECTED_HEAD = '1c395691d314054e343bd14843034448789d2838'
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=TARGET,text=True).strip()==EXPECTED_HEAD
assert not subprocess.check_output(['git','status','--porcelain'],cwd=TARGET,text=True).strip()
root_lock=json.loads((H2/'SOURCE-FROZEN-BEFORE-BUILD.json').read_text())['files']
root_paths=['desktop/CMakeLists.txt','desktop/PluginProcessor.cpp','plugins/Fatstack/plugin.json',
            'plugins/Fatstack/src/Fatstack.cpp','plugins/Fatstack/src/FloatGainMapping.h']
promoted=[]
for rel in root_paths:
    src=H2/'project'/rel
    assert sha(src)==root_lock['project/'+rel],rel
    promoted.append({'path':rel,'source_sha256':sha(src),'old_sha256':sha(TARGET/rel) if (TARGET/rel).exists() else None,'source':'gain-parameter-candidate/project'})
ui_paths=json.loads((UI/'PROMOTION-PATHS.json').read_text())['exact_changed_mpc_source_asset_files']
for row in ui_paths:
    rel=row['path']; src=UI/'project'/rel; dst=TARGET/rel
    assert sha(src)==row['sha256'],rel
    if dst.exists(): assert sha(dst)==row['base_UI20_sha256'],rel
    else: assert rel in ['mpc-skin/CANDIDATE-UI21.md','mpc-skin/plugins/Fatstack/src/FloatGainMapping.h','mpc-skin/mix-popup-preview.png','mpc-skin/oversampling-popup-preview.png'],rel
    promoted.append({'path':rel,'source_sha256':sha(src),'old_sha256':sha(dst) if dst.exists() else None,'source':'gain-ui21/project'})
for row in promoted:
    src=V9/row['source']/row['path']; dst=TARGET/row['path']
    dst.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(src,dst)
    assert sha(dst)==row['source_sha256']
receipt={'base_git_commit':EXPECTED_HEAD,'runtime_and_test_source_copied_without_changes':True,'files':promoted,
         'scope':'Raw209/H2 desktop and approved UI21 only. Documentation updates follow separately. Original candidates/checkouts remain unchanged; no install or publication.'}
out=Path('/private/tmp/fatstack-v9-closeout/RUNTIME-PROMOTION.json')
out.write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({'promoted_files':len(promoted),'receipt_sha256':sha(out)}))
