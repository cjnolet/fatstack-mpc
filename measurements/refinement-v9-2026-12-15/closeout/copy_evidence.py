from pathlib import Path
import hashlib,json,shutil,subprocess
BASE=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc')
ROOT=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
PLAN=Path('/private/tmp/fatstack-v9-selective-transfer-20261215')
PREFIX=Path('measurements/refinement-v9-2026-12-15')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(PLAN/'TRANSFER-MANIFEST.json')=='63c63fa9a0bc1ffeb547434bc1be9ac08374645fe37d86b8975c88f8deacaa6e'
m=json.loads((PLAN/'TRANSFER-MANIFEST.json').read_text())
assert len(m['selected_text_files'])==725
assets={k:v for k,v in m['locked_source_asset_supplement'].items()
        if k.endswith('/assets/fatstack-background.png') or k in {
            str(PREFIX/'gain-ui21/project/mpc-skin'/name) for name in [
                'skin-preview.png','clipping-preview.png','mix-popup-preview.png',
                'oversampling-popup-preview.png','plugins/Fatstack/skins/artwork-background.png']}}
assert len(assets)==8
selected={**m['selected_text_files'],**assets}
for rel,expected in selected.items():
    path=Path(rel)
    assert path.is_relative_to(PREFIX) and '..' not in path.parts
    src=BASE/path
    assert src.is_file() and not src.is_symlink()
    assert not any(p.is_symlink() for p in src.parents if p.is_relative_to(BASE))
    assert sha(src)==expected['sha256'] and src.stat().st_size==expected['bytes'],rel
    assert src.suffix.lower() not in {'.wav','.bin','.dylib','.so','.zip','.o','.a','.npy','.npz','.f32','.pyc'}
    if rel in assets: assert src.read_bytes().startswith(b'\x89PNG\r\n\x1a\n')
    else: src.read_bytes().decode('utf-8')
    dst=ROOT/path;assert not dst.exists(),rel
for rel in selected:
    src=BASE/rel;dst=ROOT/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
    assert sha(dst)==selected[rel]['sha256']
extra=[]
for name in ['TRANSFER-MANIFEST.json','SCHEMA-AUDIT.json','build_union.py','paths.txt','source-assets.txt','paths-with-source-assets.txt']:
    src=PLAN/name;dst=ROOT/PREFIX/'closeout/transfer-proposal'/name
    dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
    assert sha(src)==sha(dst);extra.append(str(dst.relative_to(ROOT)))
selection={
    'status':'SELECTIVE_COPY_VERIFIED',
    'base_commit':'1c395691d314054e343bd14843034448789d2838',
    'original_transfer_proposal_sha256':sha(PLAN/'TRANSFER-MANIFEST.json'),
    'text_files_copied':725,'approved_source_PNGs_copied':8,
    'source_PNG_selection_note':'Three locked raw-background snapshots plus five changed UI21 artwork/previews. The other31 optional inherited PNGs remain tracked in the live repository/history; the optional39-file asset union was not executed.',
    'proposal_files_archived':extra,
    'selected_evidence_files':{k:{'sha256':v['sha256'],'bytes':v['bytes']} for k,v in sorted(selected.items())},
    'frozen_candidates_and_original_manifests_unchanged':True,
    'excluded':'No rendered audio, compiled hosts/libraries/plugins, binary states, build/cache trees or symlinks copied.',
    'scope':'Selective research checkpoint, not a standalone dependency/build/archive mirror; immutable study manifests still record local-only dependencies.',
    'live_source_scope':'24 runtime/test/asset files match tested promotion bytes. The25th original promotion path CANDIDATE-UI21.md is a deliberately rewritten live document; its original bytes remain in the frozen snapshot.'}
out=ROOT/PREFIX/'closeout/ROOT-SELECTION.json';out.write_text(json.dumps(selection,indent=2)+'\n')
expected_live=set(row['path'] for row in json.loads((ROOT/PREFIX/'closeout/RUNTIME-PROMOTION.json').read_text())['files'])
expected_live.update(['README.md','desktop/README.md','docs/BUILD.md','docs/MODEL-V2.md',
  'docs/REFERENCE-MATCHING-POLICY.md','docs/USER_GUIDE.md','mpc-skin/CORE-SHARING.md',
  'mpc-skin/INTEGRATION.json','mpc-skin/INTEGRATION.md','mpc-skin/README.md',
  'mpc-skin/UI-LAYOUT.md','mpc-skin/plugins/Fatstack/README.md'])
expected=expected_live|set(selected)|set(extra)|{str(out.relative_to(ROOT))}
actual={x[3:] for x in subprocess.check_output(['git','status','--porcelain=v1','-z','--untracked-files=all'],cwd=ROOT).decode().split('\0') if x}
assert actual==expected,{'unexpected':sorted(actual-expected),'missing':sorted(expected-actual)}
pathfile=Path('/private/tmp/fatstack-v9-closeout/STAGE-PATHS.txt')
pathfile.write_text('\n'.join(sorted(expected))+'\n')
Path('/private/tmp/fatstack-v9-closeout/STAGE-EXPECTED.json').write_text(json.dumps({k:sha(ROOT/k) for k in sorted(expected)},indent=2)+'\n')
print(json.dumps({'status':'PASS','text':725,'source_PNGs':8,'archived_proposal_files':len(extra),'expected_live_files':len(expected_live),'total_paths_to_stage':len(expected),'selection_manifest_sha256':sha(out)}))
