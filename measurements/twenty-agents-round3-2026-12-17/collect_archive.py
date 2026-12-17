from pathlib import Path
import ast,hashlib,json,shutil
S=Path(__file__).resolve().parent
D=S.parent/'fatstack-twenty-round3-20261217-checkin'
assert not D.exists(),D
allow={'.py','.cpp','.h','.patch','.md','.json','.txt','.log','.tsv','.csv','.jsonl'}
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
copied=[];retained=[];exceptions=[]
for p in sorted(S.rglob('*')):
 if not p.is_file() or '__pycache__' in p.parts:continue
 rel=p.relative_to(S);rec={'path':str(rel),'bytes':p.stat().st_size,'sha256':sha(p)}
 if p.suffix in allow:
  value=p.read_text()
  try:
   if p.suffix=='.json':json.loads(value)
   if p.suffix=='.py':ast.parse(value,filename=str(rel))
  except (json.JSONDecodeError,SyntaxError) as e:exceptions.append({'path':str(rel),'error':str(e)})
  q=D/rel;q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,q);assert sha(q)==rec['sha256'];copied.append(rec)
 else:retained.append(rec)
(D/'.gitattributes').write_text('# Preserve exact scientific evidence and patch/log bytes.\n* -text -whitespace\n')
(D/'.gitignore').write_text('*.wav\n*.npy\n*.f32\n*.dylib\n*.o\n__pycache__/\n')
(D/'ARCHIVE-MANIFEST.json').write_text(json.dumps({'source':str(S),'all_copies_exact':True,'copied_files':len(copied),'copied_bytes':sum(x['bytes'] for x in copied),'files':copied,'syntax_exceptions_preserved':exceptions},indent=2)+'\n')
(D/'RETAINED-LOCAL.json').write_text(json.dumps({'source':str(S),'files':retained,'bytes':sum(x['bytes'] for x in retained),'scope':'Complete audio, arrays, libraries, executables and serialized binary fixtures retained locally with hashes; not committed to Git.'},indent=2)+'\n')
(D/'CHECKIN.md').write_text('''# Check-in scope

This archive preserves all twenty completed research experiments, their exact sources and reviewable prototypes, frozen protocols, scores, failure records, build commands, and coordinator audits. The runtime DSP, generated core, parameter range and presets remain unchanged: no candidate earned product adoption. Both off-rate candidates failed fresh validation. Storage recovery preserves previous-round payloads through gzip locators and original hashes. This is a research-only merge, not a plugin release.

Reports are historical experiment records; their statements that no merge or push occurred refer to that research stage. This archive is subsequently being committed and merged at the user's explicit request. Source/text files are copied byte for byte; ARCHIVE-MANIFEST.json records their original hashes. Large outputs and binary fixtures remain local, indexed in RETAINED-LOCAL.json. Historical absolute dependency paths are preserved, so replay requires the retained datasets or explicit path remapping. Existing known records are selection data; the source reports distinguish newly acquired Gain/callback validation. Failed attempts, original strict gate failures, prior related work, and provenance limits remain visible. No install, restart, deployment or release accompanies this merge.
''')
print(json.dumps({'archive':str(D),'text_files':len(copied),'text_bytes':sum(x['bytes'] for x in copied),'retained_files':len(retained),'syntax_exceptions':exceptions},indent=2))
