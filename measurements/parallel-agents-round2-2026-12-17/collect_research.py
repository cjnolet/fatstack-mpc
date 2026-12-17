from pathlib import Path
import ast,hashlib,json,shutil
S=Path(__file__).resolve().parent
D=S.parent/'fatstack-parallel-round2-20261217-checkin'
assert not D.exists(),D
ALLOWED={'.py','.cpp','.h','.patch','.md','.json','.txt','.log'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def skip(rel):
 return any(p in {'__pycache__','project','build-mac'} or p.endswith('.dSYM') for p in rel.parts)
source=sorted(p for p in S.rglob('*') if p.is_file() and not skip(p.relative_to(S)))
copied=[];retained=[]
for p in source:
 rel=p.relative_to(S);r={'path':str(rel),'bytes':p.stat().st_size,'sha256':sha(p)}
 if (p.suffix in ALLOWED or p.name=='.gitignore') and not any(x.endswith('.vst3') for x in rel.parts):
  value=p.read_text()
  if p.suffix=='.json':json.loads(value)
  if p.suffix=='.py':ast.parse(value,filename=str(rel))
  out=D/rel;out.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,out);assert sha(out)==r['sha256'];copied.append(r)
 else:retained.append(r)
for r in copied+retained:assert sha(S/r['path'])==r['sha256'],r['path']
(D/'.gitattributes').write_text('# Frozen unified patches retain literal blank context lines.\n*.patch -whitespace\n')
(D/'ARCHIVE-MANIFEST.json').write_text(json.dumps({'source':str(S),'copied_text_files':len(copied),'files':copied,'all_copies_exact':True,'all_json_python_syntax_valid':True,'skipped_derived_directories':['project','build-mac','*.dSYM','__pycache__'],'derived_snapshot_provenance':'Original Git baseline and copied-source hashes are retained in session/integration/wrapper freezes; CMake cache/object trees and copied project assets are excluded.'},indent=2)+'\n')
(D/'RETAINED-LOCAL.json').write_text(json.dumps({'source':str(S),'files':retained,'total_bytes':sum(r['bytes'] for r in retained),'scope':'Full audio, arrays, actual plugin libraries/executables, timed PCM and other excluded payloads retained locally. Derived project/CMake/cache trees are outside this payload inventory and identified separately in ARCHIVE-MANIFEST.'},indent=2)+'\n')
(D/'CHECKIN.md').write_text('''# Archive and implementation scope\n\nThis archive preserves round-two experimental source/text, exact failed candidates and accepted targeted validation. `ARCHIVE-MANIFEST.json` hashes each copied file; `RETAINED-LOCAL.json` inventories excluded payloads remaining in the original local workspace. Copied-project assets and CMake cache/object trees are excluded, with their source provenance retained by the original freezes.\n\nThe review checkout applies only raw candidate `bebedec7`, its generated core `f3655dfe` and synchronization metadata. All other experimental variants remain rejected. Main baseline is9b04575f; independent H2 scientific baseline is477e169d. No deployment, plugin installation, version bump or release accompanies this development source change.\n\nScientific source files and patches are archived byte-for-byte, so frozen patch context whitespace is intentionally preserved by the scoped attribute. Scripts retain historical absolute dependency paths; replay needs the local retained data or an explicit documented path remapping. Prior failed stock-validator identity check, failed metadata loaders and their separately named continuations remain evidence rather than erased attempts.\n''')
print(json.dumps({'archive':str(D),'copied_files':len(copied),'copied_bytes':sum(r['bytes'] for r in copied),'retained_files':len(retained),'retained_bytes':sum(r['bytes'] for r in retained)},indent=2))
