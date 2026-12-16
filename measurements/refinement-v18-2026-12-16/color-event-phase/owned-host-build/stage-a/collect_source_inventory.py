#!/usr/bin/env python3
"""Read-only source/toolchain inventory; does not configure, build or run audio."""
import argparse, hashlib, json, os, stat, time
from pathlib import Path

def digest_bytes(data): return hashlib.sha256(data).hexdigest()
def canonical(value): return json.dumps(value,sort_keys=True,separators=(',',':')).encode()

def snapshot(spec, all_specs):
    root=Path(spec['root'])
    canonical_root=root.resolve(strict=True)
    allowed=[(x['name'],Path(x['root']).resolve(strict=True)) for x in all_specs]
    exclusions=set(spec.get('exclude_names',[]))
    entries=[]; problems=[]; visited=set(); cache={}
    def problem(path,kind,detail):problems.append({'path':str(path),'kind':kind,'detail':str(detail)})
    def covered(path):
        for name,p in allowed:
            if path==p or path.is_relative_to(p):return name
        return None
    def signature(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
    def hash_file(p):
        try:
            before=p.stat(); key=tuple(signature(before))
            if key in cache:return cache[key]
            h=hashlib.sha256()
            with p.open('rb') as f:
                opened=os.fstat(f.fileno())
                for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
                closed=os.fstat(f.fileno())
            after=p.stat()
            if signature(before)!=signature(opened) or signature(opened)!=signature(closed) or signature(closed)!=signature(after):
                problem(p,'FILE_CHANGED_WHILE_HASHING',{'before':signature(before),'opened':signature(opened),'closed':signature(closed),'after':signature(after)})
            value=h.hexdigest();cache[key]=value;return value
        except OSError as e:problem(p,'FILE_HASH_ERROR',repr(e));return None
    def visit(p):
        try:s=p.lstat()
        except OSError as e:problem(p,'LSTAT_ERROR',repr(e));return
        item={'path':str(p),'mode':stat.S_IMODE(s.st_mode),'size':s.st_size,'mtime_ns':s.st_mtime_ns,'ctime_ns':s.st_ctime_ns}
        if stat.S_ISLNK(s.st_mode):
            item['kind']='symlink'
            try:
                item['literal_target']=os.readlink(p)
                target=p.resolve(strict=True);item['resolved_target']=str(target)
                target_stat=target.stat()
                item['resolved_scope']=covered(target)
                if stat.S_ISREG(target_stat.st_mode):
                    item['resolved_kind']='file';item['resolved_sha256']=hash_file(target);item['resolved_bytes']=target_stat.st_size
                elif stat.S_ISDIR(target_stat.st_mode):item['resolved_kind']='directory'
                else:item['resolved_kind']='unsupported';problem(p,'UNSUPPORTED_SYMLINK_TARGET_TYPE',str(target))
                if item['resolved_scope'] is None:problem(p,'OUT_OF_SCOPE_SYMLINK_TARGET',str(target))
                elif target==canonical_root or target.is_relative_to(canonical_root):
                    if stat.S_ISDIR(target_stat.st_mode):visit(target)
                else:item['target_inventory_required']=item['resolved_scope']
            except (OSError,RuntimeError) as e:problem(p,'UNRESOLVED_SYMLINK',repr(e))
            entries.append(item);return
        if stat.S_ISDIR(s.st_mode):
            item['kind']='directory'
            real=p.resolve(strict=True)
            if real in visited:return
            visited.add(real);entries.append(item)
            try:
                children=sorted(p.iterdir(),key=lambda x:x.name)
                for child in children:
                    if child.name in exclusions:
                        entries.append({'path':str(child),'kind':'explicitly_excluded','reason':spec.get('exclusion_reason','Recorded source-only exclusion')})
                    else:visit(child)
            except OSError as e:problem(p,'DIRECTORY_READ_ERROR',repr(e))
        elif stat.S_ISREG(s.st_mode):
            item['kind']='file';item['sha256']=hash_file(p);entries.append(item)
        else:
            item['kind']='unsupported';entries.append(item);problem(p,'UNSUPPORTED_FILE_TYPE',oct(s.st_mode))
    visit(root)
    entries.sort(key=lambda x:(x['path'],x['kind']))
    problems.sort(key=lambda x:(x['path'],x['kind'],x['detail']))
    return {'root':str(root),'resolved_root':str(canonical_root),'entries':entries,'problems':problems}

def main():
    p=argparse.ArgumentParser();p.add_argument('--spec',required=True);p.add_argument('--name',required=True);p.add_argument('--destination',required=True);args=p.parse_args()
    specs=json.loads(Path(args.spec).read_text())['scopes'];spec=next(x for x in specs if x['name']==args.name)
    out=Path(args.destination);assert not out.exists(),out
    start=time.time_ns();first=snapshot(spec,specs);middle=time.time_ns();second=snapshot(spec,specs);end=time.time_ns()
    same=first==second
    result={'status':'VERIFIED_SOURCE_INVENTORY' if same and not first['problems'] else 'SOURCE_INVENTORY_HAS_RETAINED_ISSUES','scope':spec,'collector_sha256':digest_bytes(Path(__file__).read_bytes()),'spec_sha256':digest_bytes(Path(args.spec).read_bytes()),'start_unix_ns':start,'first_pass_end_unix_ns':middle,'end_unix_ns':end,'two_independent_content_passes_equal':same,'first_snapshot_sha256':digest_bytes(canonical(first)),'second_snapshot_sha256':digest_bytes(canonical(second)),'first':first,'second':second if not same else {'identical_to_first':True},'no_build_configure_host_audio_input_model_or_device':True}
    out.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'scope':args.name,'status':result['status'],'same':same,'entries':len(first['entries']),'problems':len(first['problems']),'manifest_sha256':digest_bytes(out.read_bytes()),'path':str(out)}),flush=True)
if __name__=='__main__':main()
