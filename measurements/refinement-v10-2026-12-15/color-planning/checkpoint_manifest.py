#!/usr/bin/env python3
"""Selective V10 source/text/archive inventory; does not invoke or modify Git."""
from collections import Counter
import hashlib
import json
from pathlib import Path

V10=Path(__file__).resolve().parent.parent
REPO=V10.parents[1]
DIRECTORIES=['color-planning','power-reciprocal-planning','power-operation-order',
             'power-standard-log','checkpoint-text-archives','checkpoint-text-archives-supplement']
TEXT_SUFFIXES={'.json','.md','.py','.cpp','.h','.hpp','.patch','.log','.txt','.sha256','.csv','.yaml','.yml'}
THRESHOLD=2*1024*1024

def sha(path):
    hasher=hashlib.sha256()
    with Path(path).open('rb')as stream:
        for block in iter(lambda:stream.read(1<<20),b''):hasher.update(block)
    return hasher.hexdigest()

def main():
    manifests=[];aliases={};archives={}
    for folder in ['checkpoint-text-archives','checkpoint-text-archives-supplement']:
        path=V10/folder/'MANIFEST.json';manifest=json.loads(path.read_text());manifests.append({'path':str(path.relative_to(REPO)),'sha256':sha(path)})
        for row in manifest['archives']:
            original=REPO/row['original_repo_relative_path'];archive=REPO/row['archive_repo_relative_path']
            assert original.stat().st_size==row['original_bytes']and sha(original)==row['original_sha256']
            assert archive.stat().st_size==row['archive_bytes']and sha(archive)==row['archive_sha256']
            assert row['original_repo_relative_path']not in aliases
            aliases[row['original_repo_relative_path']]={'original_path':row['original_repo_relative_path'],
                'original_bytes':row['original_bytes'],'original_sha256':row['original_sha256'],
                'git_storage_path':row['archive_repo_relative_path'],'git_storage_bytes':row['archive_bytes'],
                'git_storage_sha256':row['archive_sha256'],'select_original_for_git':False,
                'storage':'Deterministic gzip, exact decompressed byte identity verified in archive manifests/verification.'}
            archives[row['archive_repo_relative_path']]=row
    records=[];excluded=[]
    for name in DIRECTORIES:
        for path in sorted((V10/name).rglob('*')):
            if not path.is_file():continue
            relative=str(path.relative_to(REPO));size=path.stat().st_size
            if path.is_symlink():raise AssertionError('No symlink evidence silently followed: '+relative)
            digest=sha(path)
            if relative in aliases:
                records.append({'path':relative,'bytes':size,'sha256':digest,'kind':'large_original_JSON',
                    'selected_for_git':False,'git_storage_path':aliases[relative]['git_storage_path'],
                    'reason':'Original retained locally unchanged; commit exact gzip storage instead.'})
            elif relative in archives:
                records.append({'path':relative,'bytes':size,'sha256':digest,'kind':'lossless_JSON_gzip_archive',
                    'selected_for_git':True,'decompressed_original_path':archives[relative]['original_repo_relative_path'],
                    'decompressed_original_sha256':archives[relative]['original_sha256']})
            elif path.suffix in TEXT_SUFFIXES:
                assert b'\0'not in path.read_bytes(),relative
                path.read_text(encoding='utf-8')
                assert not(path.suffix=='.json'and size>THRESHOLD),'Oversized JSON has no lossless archive mapping: '+relative
                records.append({'path':relative,'bytes':size,'sha256':digest,'kind':'source_or_text',
                    'selected_for_git':True})
            else:
                excluded.append({'path':relative,'bytes':size,'sha256':digest,'selected_for_git':False,
                    'reason':'Local generated binary/library/array/audio/state or unapproved nontext extension; excluded from source/text checkpoint.'})
    selected=[r for r in records if r['selected_for_git']]
    output=V10/'COLOR-SOURCE-TEXT-MANIFEST.json';paths=V10/'COLOR-CHECKPOINT-PATHS.txt'
    with paths.open('x')as stream:stream.write(''.join(r['path']+'\n'for r in selected))
    data={'scope':'Selective source/text plus verified deterministic JSON gzip evidence; no Git mutation and no runtime changes.',
          'directories_relative_to_V10':DIRECTORIES,'selected_records':len(selected),'selected_bytes':sum(r['bytes']for r in selected),
          'counts_by_kind':dict(Counter(r['kind']for r in records)),'records':records,
          'all_archived_original_hashes_and_storage_aliases':list(aliases.values()),
          'archive_manifests':manifests,'excluded_local_generated_files':excluded,
          'selected_pathlist':{'path':str(paths.relative_to(REPO)),'sha256':sha(paths)},
          'instructions':'Commit selected_for_git source/text/gzip paths plus this manifest and its pathlist. Do not add large_original_JSON paths; all original bytes are represented losslessly by listed git_storage_path. Root combines/de-duplicates with peer manifests.',
          'no_new_experiments_or_source_audio_device_Git_actions':True}
    with output.open('x')as stream:stream.write(json.dumps(data,indent=2,allow_nan=False)+'\n')
    print(json.dumps({'selected_records':len(selected),'selected_bytes':data['selected_bytes'],
          'counts_by_kind':data['counts_by_kind'],'archived_originals':len(aliases),
          'excluded_local_generated_files':len(excluded),'manifest_path':str(output.relative_to(REPO)),
          'manifest_sha256':sha(output),'pathlist_sha256':sha(paths)},indent=2))

if __name__=='__main__':main()
