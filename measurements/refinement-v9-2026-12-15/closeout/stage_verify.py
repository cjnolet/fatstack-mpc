from pathlib import Path
import hashlib,json,subprocess
ROOT=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
TMP=Path('/private/tmp/fatstack-v9-closeout')
def git(*args,**kw): return subprocess.check_output(['git',*args],cwd=ROOT,**kw)
expected=json.loads((TMP/'STAGE-EXPECTED.json').read_text())
assert git('rev-parse','HEAD').decode().strip()=='1c395691d314054e343bd14843034448789d2838'
assert git('branch','--show-current').decode().strip()=='codex/fatstack-scalar-028'
assert git('config','--get','commit.gpgsign').decode().strip()=='true'
assert not git('diff','--cached','--name-only','-z')
for rel,h in expected.items():assert hashlib.sha256((ROOT/rel).read_bytes()).hexdigest()==h,rel
subprocess.run(['git','add','--pathspec-from-file='+str(TMP/'STAGE-PATHS.txt')],cwd=ROOT,check=True)
staged=set(filter(None,git('diff','--cached','--name-only','-z').decode().split('\0')))
assert staged==set(expected)
rows=[]
for raw in git('ls-files','--stage','-z').split(b'\0'):
    if not raw: continue
    meta,path=raw.split(b'\t',1);rel=path.decode()
    if rel not in staged: continue
    mode,oid,stage=meta.decode().split();assert stage=='0' and mode in ('100644','100755')
    rows.append((rel,oid))
assert len(rows)==len(expected)
proc=subprocess.run(['git','cat-file','--batch'],cwd=ROOT,input=('\n'.join(x[1] for x in rows)+'\n').encode(),capture_output=True,check=True)
offset=0
for rel,oid in rows:
    end=proc.stdout.index(b'\n',offset);header=proc.stdout[offset:end].decode().split();assert header[:2]==[oid,'blob']
    size=int(header[2]);start=end+1;content=proc.stdout[start:start+size]
    assert len(content)==size and hashlib.sha256(content).hexdigest()==expected[rel],rel
    offset=start+size;assert proc.stdout[offset:offset+1]==b'\n';offset+=1
assert offset==len(proc.stdout)
check=subprocess.run(['git','diff','--cached','--check'],cwd=ROOT,capture_output=True,text=True)
(TMP/'WHITESPACE-CHECK.txt').write_text(check.stdout+check.stderr)
issues=[line for line in check.stdout.splitlines() if ': ' in line and ('whitespace' in line or 'blank line' in line)]
paths=sorted({line.split(':',1)[0] for line in issues})
receipt={'status':'STAGED_BLOBS_MATCH_VERIFIED_WORKTREE','staged_paths':len(staged),'all_blobs_sha256_exact':True,
 'whitespace_check_returncode':check.returncode,'whitespace_diagnostic_count':len(issues),'whitespace_paths':paths,
 'git_signing_configuration':'true; unchanged','commit_not_yet_created':True}
(TMP/'STAGED-VERIFICATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
