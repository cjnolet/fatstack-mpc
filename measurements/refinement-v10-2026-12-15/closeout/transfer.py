from pathlib import Path
import collections,gzip,hashlib,json,shutil,subprocess,sys
SOURCE=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc')
TARGET=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
PREFIX=Path('measurements/refinement-v10-2026-12-15')
V10=SOURCE/PREFIX
TMP=Path('/private/tmp/fatstack-v10-closeout')
BASE='30ac3e959d77d0dabc5dd3a1bf74b753a89833ea'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def git(*args):return subprocess.check_output(['git',*args],cwd=TARGET)
DOCS=['README.md','docs/REFERENCE-MATCHING-POLICY.md','docs/USER_GUIDE.md','mpc-skin/CANDIDATE-UI21.md',
      'mpc-skin/INTEGRATION.json','mpc-skin/INTEGRATION.md','mpc-skin/README.md','mpc-skin/UI-LAYOUT.md',
      'mpc-skin/integration-v0221/deployment.json']
assert git('rev-parse','HEAD').decode().strip()==BASE
assert git('branch','--show-current').decode().strip()=='codex/fatstack-scalar-028'
assert not git('diff','--cached','--name-only','-z')
actual={s[3:] for s in git('status','--porcelain=v1','-z','--untracked-files=all').decode().split('\0') if s}
assert actual==set(DOCS),actual^set(DOCS)
assert not (TARGET/PREFIX).exists()
color=json.loads((V10/'COLOR-SOURCE-TEXT-MANIFEST.json').read_text())
aliases={r['original_path']:r for r in color['all_archived_original_hashes_and_storage_aliases']}
assert len(aliases)==11
selected={};provenance=collections.defaultdict(list);archive_checks=[]
def add(path,digest=None,why=''):
    path=Path(path)
    if not path.is_absolute():path=SOURCE/path
    assert path.is_relative_to(SOURCE) and path.is_file() and not path.is_symlink(),path
    assert not any(p.is_symlink() for p in path.parents if p.is_relative_to(SOURCE)),path
    path=path.resolve()
    rel=str(path.relative_to(SOURCE));assert Path(rel).is_relative_to(PREFIX)
    digest=digest or sha(path);assert sha(path)==digest,rel
    if rel in aliases:
        alias=aliases[rel];assert digest==alias['original_sha256']
        archive=SOURCE/alias['git_storage_path'];assert sha(archive)==alias['git_storage_sha256']
        raw=gzip.decompress(archive.read_bytes())
        assert len(raw)==alias['original_bytes'] and hashlib.sha256(raw).hexdigest()==digest
        assert raw==path.read_bytes()
        if rel not in {a['original_path'] for a in archive_checks}:archive_checks.append(alias)
        add(archive,alias['git_storage_sha256'],'Lossless exact-byte storage for '+rel)
        return
    assert path.suffix.lower() not in {'.wav','.npy','.npz','.dylib','.so','.a','.o','.bin','.pyc','.zip'}
    if path.suffix=='.gz':
        assert rel in {a['git_storage_path'] for a in aliases.values()}
        gzip.decompress(path.read_bytes()).decode('utf-8')
    else:path.read_bytes().decode('utf-8')
    assert path.stat().st_size<25*1024*1024,('Oversized selected file',rel)
    if rel in selected:assert selected[rel]['sha256']==digest
    selected[rel]={'sha256':digest,'bytes':path.stat().st_size,'source':str(path)}
    provenance[rel].append(why)

manifests=sorted(V10.glob('**/CHECKPOINT-MANIFEST.json'))
assert len(manifests)==7
for manifest in manifests:
    m=json.loads(manifest.read_text())
    assert len(m['files'])==m['selected_files']
    for path,h in m['files'].items():add(manifest.parent/path,h,str(manifest.relative_to(SOURCE))+'::files')
    add(manifest,why='Original study manifest, self-excluded from its own files map')
for record in color['records']:
    if record.get('selected_for_git'):add(SOURCE/record['path'],record['sha256'],'COLOR-SOURCE-TEXT-MANIFEST.json::records')
for name in ['COLOR-SOURCE-TEXT-MANIFEST.json','COLOR-CHECKPOINT-PATHS.txt','README.md']:add(V10/name,why='Root/index/selection provenance')
for rel in aliases:add(SOURCE/rel,why='Archive alias full-byte verification')
assert len(archive_checks)==11

# Archive root's completed docs script and this exact transfer implementation.
root_scripts={str(PREFIX/'closeout'/name):TMP/name for name in ['update_docs.py','transfer.py']}
for rel,path in root_scripts.items():selected[rel]={'sha256':sha(path),'bytes':path.stat().st_size,'source':str(path)};provenance[rel].append('Root closeout execution source')
runtime=[]
for rel in git('ls-files','-z').decode().split('\0'):
    if not rel:continue
    if (rel.startswith('plugins/Fatstack/') or rel.startswith('desktop/') or rel.startswith('mpc-skin/plugins/Fatstack/')
        or rel in ['mpc-skin/build_skin.py','mpc-skin/sync_core.py','mpc-skin/CORE-SYNC.json']):
        if rel.endswith('.md'):continue
        assert git('show',BASE+':'+rel)==(TARGET/rel).read_bytes(),rel
        runtime.append({'path':rel,'sha256':sha(TARGET/rel)})
assert len(runtime)>40

for rel,row in sorted(selected.items()):
    dst=TARGET/rel;assert not dst.exists(),rel;dst.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(row['source'],dst);assert sha(dst)==row['sha256']
    row['reasons']=provenance[rel]
receipt={'status':'SELECTIVE_V10_EVIDENCE_COPY_VERIFIED_NO_ACCEPTED_DSP_CHANGE',
 'base_git_commit':BASE,'branch':'codex/fatstack-scalar-028',
 'selected_source_text_and_lossless_archive_files':selected,'selected_count':len(selected),
 'selected_bytes':sum(r['bytes'] for r in selected.values()),
 'original_large_JSON_storage_aliases':sorted(archive_checks,key=lambda x:x['original_path']),
 'lossless_original_JSON_bytes':sum(x['original_bytes'] for x in archive_checks),
 'lossless_archive_bytes':sum(x['git_storage_bytes'] for x in archive_checks),
 'unchanged_runtime_files':runtime,'runtime_all_exact_base_git_bytes':True,
 'live_documentation_and_prior_authorized_deployment_hashes':{rel:sha(TARGET/rel) for rel in DOCS},
 'scope':'Source/evidence checkpoint only. All experiment failures/results remain immutable. Libraries/audio/arrays/builds remain local with hashes; compressed records preserve every byte of large JSON. No new DSP, package, install, restart or publication in iteration10.',
 'self_excluded_from_own_hashes':True}
out=TARGET/PREFIX/'CHECKPOINT.json';out.write_text(json.dumps(receipt,indent=2)+'\n')
paths=set(selected)|set(DOCS)|{str(out.relative_to(TARGET))}
actual={s[3:] for s in git('status','--porcelain=v1','-z','--untracked-files=all').decode().split('\0') if s}
assert actual==paths,{'unexpected':sorted(actual-paths),'missing':sorted(paths-actual)}
(TMP/'STAGE-PATHS.txt').write_text('\n'.join(sorted(paths))+'\n')
(TMP/'EXPECTED.json').write_text(json.dumps({rel:sha(TARGET/rel) for rel in sorted(paths)},indent=2)+'\n')
print(json.dumps({'status':'PASS','selected_evidence_files':len(selected),'total_paths_to_stage':len(paths),
 'source_runtime_files_unchanged':len(runtime),'large_JSONs_losslessly_archived':len(archive_checks),
 'original_JSON_bytes':receipt['lossless_original_JSON_bytes'],'archive_bytes':receipt['lossless_archive_bytes'],
 'checkpoint_sha256':sha(out)}))
