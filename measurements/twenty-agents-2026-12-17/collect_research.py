from pathlib import Path
import ast,hashlib,json,shutil
S=Path(__file__).resolve().parent;D=S.parent/'fatstack-twenty-agents-20261217-checkin'
assert not D.exists(),D
ALLOW={'.py','.cpp','.h','.patch','.md','.json','.txt','.log','.tsv','.csv'}
SKIP={'project','build-mac','build1','build2','CMakeFiles','JUCE','_deps','__pycache__'}
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for block in iter(lambda:f.read(1048576),b''):h.update(block)
 return h.hexdigest()
def skip(p):return any(x in SKIP or x.endswith('.dSYM') for x in p.parts)
files=sorted(p for p in S.rglob('*') if p.is_file() and not skip(p.relative_to(S)))
copied=[];retained=[];syntax=[]
for p in files:
 rel=p.relative_to(S);r={'path':str(rel),'bytes':p.stat().st_size,'sha256':sha(p)}
 if (p.suffix in ALLOW or p.name=='.gitignore') and not any(x.endswith('.vst3') for x in rel.parts):
  value=p.read_text()
  try:
   if p.suffix=='.json':json.loads(value)
   if p.suffix=='.py':ast.parse(value,filename=str(rel))
  except (json.JSONDecodeError,SyntaxError) as e:syntax.append({'path':str(rel),'error':str(e),'disposition':'Preserve failed/intermediate original bytes; completed primary/actual/audit results validated separately.'})
  dest=D/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest);assert sha(dest)==r['sha256'];copied.append(r)
 else:retained.append(r)
for r in copied+retained:assert sha(S/r['path'])==r['sha256'],r['path']
(D/'.gitattributes').write_text('# Immutable scientific evidence: preserve CRLF, patch context and log bytes.\n* -text -whitespace\n')
(D/'ARCHIVE-MANIFEST.json').write_text(json.dumps({'source':str(S),'copied_text_files':len(copied),'copied_bytes':sum(r['bytes'] for r in copied),'all_copies_exact':True,'files':copied,'syntax_exceptions_preserved':syntax,'excluded_derived_directories':sorted(SKIP)+['*.dSYM'],'scope':'Derived copied-project/CMake object/cache trees excluded; original source/SDK/build provenance remains in freezes and tracked-copy manifests. Entire compiled VST3 bundles remain local, including generated module metadata.'},indent=2)+'\n')
(D/'RETAINED-LOCAL.json').write_text(json.dumps({'source':str(S),'files':retained,'bytes':sum(r['bytes'] for r in retained),'scope':'Retained outputs, arrays, libraries, executables, raw PCM and plugin resources outside excluded derived/cache trees. Audio/reference binaries are not archived to Git.'},indent=2)+'\n')
(D/'CHECKIN.md').write_text('''# Archive and implementation scope\n\nAll20agents completed actual trials. This archive copies scientific source/text byte-for-byte; its manifest retains copied SHA256 values and any failed-intermediate syntax exceptions. Large generated audio, arrays, callback PCM and binaries remain local and hashed. Copied project/CMake/cache trees are excluded, with their provenance retained by source/build freezes. Scripts retain historical absolute dependency paths, so reproduction requires local retained artifacts or explicit path remapping.\n\nThe review source change uses only final18c655, its generated core97809636 and CORE-SYNC metadata. Other19variants are not combined into runtime. Gain remains±24; Color/other limits remain. No deployment, installation, version bump, release, merge or push accompanies this uncommitted development checkout.\n\nWorker reports are historical stage records. Their initial “no promotion/product edits” statements remain unchanged; the coordinator's consolidated README records subsequent bounded validation and isolated review integration. Inherited fresh-helper posthoc snapshot limits and earlier failed timing/infra attempts remain visible. Frozen archive whitespace/EOL is intentionally exempt from formatting transformations; runtime and normal documentation retain ordinary checks.\n''')
print(json.dumps({'archive':str(D),'text_files':len(copied),'text_bytes':sum(r['bytes'] for r in copied),'retained_files':len(retained),'retained_bytes':sum(r['bytes'] for r in retained),'syntax_exceptions':syntax},indent=2))
