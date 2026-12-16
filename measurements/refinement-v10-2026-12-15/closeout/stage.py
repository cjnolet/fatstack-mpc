from pathlib import Path
import hashlib,json,re,subprocess,collections
R=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
TMP=Path('/private/tmp/fatstack-v10-closeout')
def git(*args):return subprocess.check_output(['git',*args],cwd=R)
expected=json.loads((TMP/'EXPECTED.json').read_text())
assert len(expected)==426
assert git('rev-parse','HEAD').decode().strip()=='30ac3e959d77d0dabc5dd3a1bf74b753a89833ea'
assert git('config','--get','commit.gpgsign').decode().strip()=='true'
assert not git('diff','--cached','--name-only','-z')
for rel,h in expected.items():assert hashlib.sha256((R/rel).read_bytes()).hexdigest()==h,rel
subprocess.run(['git','add','--pathspec-from-file='+str(TMP/'STAGE-PATHS.txt')],cwd=R,check=True)
staged=set(filter(None,git('diff','--cached','--name-only','-z').decode().split('\0')))
assert staged==set(expected)
rows=[]
for raw in git('ls-files','--stage','-z').split(b'\0'):
 if not raw:continue
 meta,p=raw.split(b'\t',1);rel=p.decode()
 if rel in expected:
  mode,oid,index=meta.decode().split();assert mode in ('100644','100755') and index=='0';rows.append((rel,oid))
data=subprocess.run(['git','cat-file','--batch'],cwd=R,input=('\n'.join(oid for _,oid in rows)+'\n').encode(),capture_output=True,check=True).stdout
offset=0
for rel,oid in rows:
 end=data.index(b'\n',offset);header=data[offset:end].decode().split();assert header[:2]==[oid,'blob']
 size=int(header[2]);start=end+1;blob=data[start:start+size]
 assert len(blob)==size and hashlib.sha256(blob).hexdigest()==expected[rel],rel
 offset=start+size;assert data[offset:offset+1]==b'\n';offset+=1
assert len(rows)==426 and offset==len(data)
checks={}
rx=re.compile(r'^(.*?):(\d+): (trailing whitespace\.|new blank line at EOF\.)$')
for label,cmd in [('original',['git','diff','--cached','--check']),('CRLF-aware',['git','-c','core.whitespace=cr-at-eol','diff','--cached','--check'])]:
 p=subprocess.run(cmd,cwd=R,capture_output=True,text=True)
 (TMP/('WHITESPACE-'+label+'.txt')).write_text(p.stdout+p.stderr)
 issues=[rx.match(line).groups() for line in p.stdout.splitlines() if rx.match(line)]
 assert not p.stderr
 assert all(path.startswith('measurements/refinement-v10-2026-12-15/') for path,_,_ in issues)
 checks[label]={'returncode':p.returncode,'diagnostics':len(issues),'paths':sorted(set(x[0] for x in issues)),
   'types':dict(collections.Counter(x[2] for x in issues))}
live=subprocess.run(['git','diff','--cached','--check','--','.',':(exclude)measurements/**'],cwd=R,capture_output=True,text=True)
assert live.returncode==0 and not live.stdout and not live.stderr
assert not git('diff','--name-only','-z')
status=[x for x in git('status','--porcelain=v1','-z','--untracked-files=all').decode().split('\0') if x]
assert all(x[1]==' ' for x in status)
receipt={'all426_staged_Git_blobs_sha256_exact':True,'no_unstaged_or_untracked_files':True,'live_docs_whitespace':'PASS','whitespace_checks':checks,
 'runtime':'57runtime files byte-identical source30ac3e9; canonical sync alreadyPASS; no liveDSP/test/source edits.',
 'signing_configuration':'true; unchanged','commit_not_created':True}
(TMP/'STAGED-VERIFICATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
