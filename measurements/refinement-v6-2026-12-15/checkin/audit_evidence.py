#!/usr/bin/env python3
"""Read-only source/evidence selection for copying into the original repository."""
import collections
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess

PROJECT=Path(__file__).resolve().parents[3]
EVIDENCE=PROJECT/'measurements/refinement-v6-2026-12-15'
OUT=EVIDENCE/'checkin'
ORIGINAL=Path('/Users/cnolet/fatstack-mpc')
BINARY_SUFFIXES={'.wav','.wave','.aif','.aiff','.mp3','.flac','.ogg','.npy','.npz','.o','.a','.so','.dylib','.dll','.exe','.png','.jpg','.jpeg','.gif','.pdf','.zip','.gz','.xz','.tar','.pyc','.pyo','.db'}
MAGIC=(b'\x7fELF',b'\xcf\xfa\xed\xfe',b'\xfe\xed\xfa\xcf',b'\xce\xfa\xed\xfe',b'\xfe\xed\xfa\xce',b'\xca\xfe\xba\xbe',b'\xbe\xba\xfe\xca',b'MZ')
PATTERNS={
 'private_key':re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----'),
 'aws_access_key':re.compile(r'\b(?:AKIA|ASIA)[A-Z0-9]{16}\b'),
 'github_token':re.compile(r'\b(?:gh[pousr]_[A-Za-z0-9]{24,}|github_pat_[A-Za-z0-9_]{30,})\b'),
 'api_token':re.compile(r'\bsk-(?:proj-)?[A-Za-z0-9_-]{30,}\b'),
 'url_credentials':re.compile(r'https?://[^/\s:@]+:[^/\s@]+@'),
 'literal_credential':re.compile(r'''(?i)\b(?:api[_-]?key|access[_-]?token|client[_-]?secret|secret[_-]?key|password|passphrase)["']?\s*[:=]\s*["'][A-Za-z0-9_./+\-=]{16,}["']''')}


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def dump(path,value):Path(path).write_text(json.dumps(value,indent=2,allow_nan=False)+'\n')
def relative(path):return str(path.relative_to(PROJECT))


def excluded_directory(path):
    name=path.name
    if name=='checkin':return 'audit output excluded from recursive selection'
    if name.startswith('.') or name=='__pycache__':return 'hidden/cache directory'
    if name.endswith('.dSYM'):return 'debug symbol bundle'
    if name in ('build','build-mac','generated-renders') or name.startswith(('generated-native-build','frozen-host')):
        return 'generated build/host/render tree'
    if name.endswith(('.vst','.vst3','.component')):return 'audio plugin bundle; never select binaries'
    return None


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    before={str(path.relative_to(ORIGINAL)):sha(path) for path in [ORIGINAL/'.git/index',ORIGINAL/'.git/HEAD',ORIGINAL/'.git/config',ORIGINAL/'.gitignore'] if path.is_file()}
    selected=[];excluded=[];links=[];credentials=[];tool_comparison=[]
    def inspect(path,tool=False):
        record={'path':relative(path)}
        if path.is_symlink():
            target=os.readlink(path);links.append({**record,'target':target,'absolute_target':os.path.isabs(target)})
            excluded.append({**record,'reason':'symlink'});return
        if not path.is_file():return
        if path.name.startswith('.') or path.suffix.lower() in BINARY_SUFFIXES:
            excluded.append({**record,'reason':'hidden or binary/audio/intermediate extension'});return
        content=path.read_bytes()
        if any(content.startswith(value) for value in MAGIC):
            excluded.append({**record,'reason':'native executable/library magic','generic_executable_name':not bool(path.suffix)});return
        if b'\0' in content:
            excluded.append({**record,'reason':'binary content'});return
        try:text=content.decode('utf-8')
        except UnicodeDecodeError:
            excluded.append({**record,'reason':'non-UTF8 binary/intermediate'});return
        if tool:
            original=ORIGINAL/path.relative_to(PROJECT)
            change='new' if not original.exists() else 'unchanged' if original.is_file() and sha(original)==hashlib.sha256(content).hexdigest() else 'modified'
            tool_comparison.append({**record,'change':change})
            if change=='unchanged':return
        hits=[]
        for name,pattern in PATTERNS.items():
            for match in pattern.finditer(text):hits.append({'check':name,'line':text.count('\n',0,match.start())+1})
        if hits:
            credentials.append({**record,'matches':hits});excluded.append({**record,'reason':'credential-pattern review required'});return
        selected.append({**record,'sha256':hashlib.sha256(content).hexdigest(),'bytes':len(content),
             'kind':'tool' if tool else 'evidence','executable_text_script':bool(path.stat().st_mode&stat.S_IXUSR) and text.startswith('#!')})
    for root in (EVIDENCE,PROJECT/'tools'):
        for base,dirs,files in os.walk(root,followlinks=False):
            base=Path(base)
            for name in list(dirs):
                path=base/name
                if path.is_symlink():inspect(path);dirs.remove(name);continue
                reason=excluded_directory(path)
                if reason:excluded.append({'path':relative(path),'reason':reason,'directory':True});dirs.remove(name)
            for name in files:inspect(base/name,root==PROJECT/'tools')
    # Include the reproducible audit script itself, without recursively hashing
    # its generated output manifests.
    inspect(Path(__file__).resolve())
    selected.sort(key=lambda record:record['path'])
    env=os.environ.copy();env['GIT_OPTIONAL_LOCKS']='0'
    command=['git','--no-optional-locks','-C',str(ORIGINAL),'check-ignore','--no-index','-v','-z','--stdin']
    result=subprocess.run(command,input='\0'.join(record['path'] for record in selected).encode()+b'\0',capture_output=True,env=env)
    assert result.returncode in (0,1),result.stderr.decode()
    fields=result.stdout.decode().split('\0');ignored=[]
    for offset in range(0,len(fields)-1,4):
        source,line,pattern,path=fields[offset:offset+4];ignored.append({'path':path,'source':source,'line':line,'pattern':pattern})
    ignored_paths={row['path'] for row in ignored}
    for row in ignored:excluded.append({'path':row['path'],'reason':'ignored in original repository; no force-add','ignore':row})
    selected=[record for record in selected if record['path'] not in ignored_paths]
    # Hash again after inspection; active diagnostics do not block the frozen
    # raw checkpoint and are deferred if they changed during this snapshot.
    deferred=[];stable=[]
    for record in selected:
        path=PROJECT/record['path']
        if not path.is_file() or path.is_symlink() or sha(path)!=record['sha256']:deferred.append(record['path'])
        else:stable.append(record)
    selected=stable
    reports=[EVIDENCE/'unseen-full-plugin/actual-vst/PROOF.json',EVIDENCE/'unseen-full-plugin/actual-vst/README.md',
       EVIDENCE/'spectrum/comparison.json',EVIDENCE/'spectrum/README.md',
       *[EVIDENCE/f'spectrum/analysis-v026-{rate}/REPORT.md' for rate in (44100,48000,96000)],
       EVIDENCE/'release-0.2.6/ARTIFACTS.json',EVIDENCE/'candidate/sanitizer/results/SUMMARY.json']
    selected_paths={record['path'] for record in selected}
    critical=[{'path':relative(path),'exists':path.is_file(),'selected':relative(path) in selected_paths} for path in reports]
    after={name:sha(ORIGINAL/name) for name in before}
    assert before==after,'Original Git metadata changed during read-only audit'
    dump(OUT/'EXCLUDED.json',{'entries':excluded,'symlinks':links,'credential_pattern_findings':credentials,'deferred_changing_files':deferred})
    dump(OUT/'TOOLS-DIFF.json',{'files':tool_comparison})
    audit={'scope':'Selected UTF8 source/text under v6 plus new/modified tool text versus original. No original worktree/index/config writes; no force-add.',
       'original_repository':str(ORIGINAL),'original_git_metadata_unchanged':True,'original_git_metadata_sha256':before,
       'selected_files':len(selected),'selected_bytes':sum(record['bytes'] for record in selected),
       'excluded_counts':dict(collections.Counter(record['reason'] for record in excluded)),
       'selected_credential_findings':0,'credential_review_paths':len(credentials),'all_symlinks_excluded':True,
       'absolute_symlinks_found':sum(record['absolute_target'] for record in links),'deferred_changing_files':deferred,
       'critical_final_reports':critical,'git_ignore_check':{'command':command,'exit_code':result.returncode,'ignored_selected_candidates':ignored},
       'notes':['Reference plugin paths in provenance are metadata; no plugin binary or rendered audio is selected.',
                'All generated-native-build/frozen-host/build/generated-renders/debug/cache trees are excluded. Failure descriptions/locks/logs/sources outside those trees remain selected.',
                'Only selected manifest paths should be copied; do not copy the v6 tree wholesale. Recheck each source hash at copy time. Later Color/residual diagnostics can form a second evidence commit.',
                'Audit output JSON/TXT/MD files under checkin are support artifacts; the selected-text manifest excludes its own generated output to avoid recursive hashes.']}
    dump(OUT/'AUDIT.json',audit)
    dump(OUT/'selected-text.json',{'files':selected,'root':str(PROJECT),'original':str(ORIGINAL)})
    (OUT/'selected-paths.txt').write_text(''.join(record['path']+'\n' for record in selected))
    print(json.dumps({'selected_files':audit['selected_files'],'selected_bytes':audit['selected_bytes'],
       'excluded_counts':audit['excluded_counts'],'secret_review_paths':len(credentials),'symlinks':len(links),
       'deferred_files':len(deferred),'critical_reports':critical,
       'new_or_modified_tools':[record['path'] for record in tool_comparison if record['change']!='unchanged']},indent=2))


if __name__=='__main__':main()
