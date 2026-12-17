from pathlib import Path
import ast,hashlib,json,shutil
S=Path(__file__).resolve().parent;D=S.parent/'fatstack-perceptual-round4-20261217-checkin';assert not D.exists(),D
ALLOW={'.py','.cpp','.h','.patch','.md','.json','.jsonl','.txt','.log','.tsv','.csv','.html','.js','.cjs','.cmake'}
SKIP={'wrapper-build','CMakeFiles','JUCE','_deps','__pycache__'};cache={}
def sha(p):
 st=p.stat();key=(st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns)
 if key not in cache:cache[key]=hashlib.sha256(p.read_bytes()).hexdigest()
 return cache[key]
copied=[];retained=[];exceptions=[]
for p in sorted(S.rglob('*')):
 if not p.is_file():continue
 rel=p.relative_to(S)
 if any(x in SKIP or x.endswith('.dSYM') or x.endswith('.vst3') for x in rel.parts):continue
 rec={'path':str(rel),'bytes':p.stat().st_size,'sha256':sha(p)}
 if p.suffix in ALLOW:
  value=p.read_text()
  try:
   if p.suffix=='.json':json.loads(value)
   elif p.suffix=='.jsonl':
    for line in value.splitlines():json.loads(line)
   elif p.suffix=='.py':ast.parse(value,filename=str(rel))
  except (json.JSONDecodeError,SyntaxError) as e:exceptions.append({'path':str(rel),'error':str(e)})
  q=D/rel;q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,q);assert sha(q)==rec['sha256'];copied.append(rec)
 else:retained.append(rec)
bundles=[]
for bundle in S.glob('20-wide-identity/wrapper-build/**/Fatstack Wide Experimental.vst3'):
 for p in sorted(bundle.rglob('*')):
  if p.is_file():bundles.append({'path':str(p.relative_to(S)),'bytes':p.stat().st_size,'sha256':sha(p)})
(D/'.gitattributes').write_text('# Preserve scientific evidence and historical failure bytes.\n* -text -whitespace\n')
(D/'.gitignore').write_text('*.wav\n*.npy\n*.npz\n*.gz\n*.dylib\n*.o\n__pycache__/\n')
(D/'ARCHIVE-MANIFEST.json').write_text(json.dumps({'source':str(S),'all_copies_exact':True,'files':copied,'copied_files':len(copied),'copied_bytes':sum(x['bytes'] for x in copied),'syntax_exceptions_preserved':exceptions,'excluded_derived_dirs':sorted(SKIP)},indent=2)+'\n')
(D/'RETAINED-LOCAL.json').write_text(json.dumps({'source':str(S),'files':retained,'whole_private_vst3_bundle_files':bundles,'scope':'Audio, lossless arrays, libraries and listening WAVs remain local; complete private VST3 bundle stays local, indexed separately. Logical bytes count hardlink aliases separately. Derived CMake/JUCE trees excluded.'},indent=2)+'\n')
(D/'CHECKIN.md').write_text('''# Review scope

This is the NEW twenty-worker perceptual round after prior study merge68bad3ed. Existing runtime/main/default build remains unchanged. The isolated review checkout also contains the already-built separate-identity desktop Wide prototype under experiments/fatstack-wide-desktop; it is not an installed or released replacement and does not migrate legacy automation.

Scientific source/text is copied byte for byte and hashed. Audio/arrays/listening PCM and complete VST3 bundle remain local and indexed; archived listening pages require their retained relative media to play. Historical absolute paths require retained data or explicit remapping. Prior failed raw gates, grid alternatives, failed attempts and provenance limits remain intact. The recorded failed-attempt source-path mismatch resolves to its byte-exact archived old-script copy. The proxy is heuristic, not an audibility certificate. Human listening is uncollected. JUCE's automatic local ad-hoc signing is reported, not claimed to be unsigned or a release signature.

No new-round merge, push, install, release or device action accompanies this uncommitted review checkout. The previous study was already merged/pushed at the user's explicit request before this new round.
''')
print(json.dumps({'archive':str(D),'text_files':len(copied),'text_bytes':sum(x['bytes'] for x in copied),'retained_files':len(retained),'bundle_files':len(bundles),'syntax_exceptions':exceptions},indent=2))
