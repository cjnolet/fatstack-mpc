#!/usr/bin/env python3
"""Additive selective text/source checkpoint manifests; no research reevaluation.

Hashes/metadata and previously serialized query/control counts are checked only.
No audio/model/library is loaded, no inverse/scalar math is rerun, and no frozen
source/result is edited. Large JSON files remain original; root archives gzip.
"""
import hashlib
import json
from pathlib import Path
import zipfile

V10=Path(__file__).resolve().parent.parent
BASE=V10.parents[1]
STUDIES=['startup-planning','f0-key-float-inverse','f0-power-hybrid-screen']
TEXT_EXT={'.json','.md','.py','.cpp','.c','.h','.hpp','.txt','.log','.patch','.csv','.sha256','.sh','.cmake','.jsonl','.yaml','.yml','.toml'}
BINARY_EXT={'.wav','.flac','.aif','.aiff','.mp3','.m4a','.mp4','.npy','.npz','.f32','.bin','.dylib','.so','.dll','.o','.obj','.a','.lib','.png','.jpg','.jpeg','.gif','.pdf','.zip'}
LARGE=1_000_000


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def dump(p,v):
    data=json.dumps(v,indent=2,allow_nan=False)+'\n'
    with Path(p).open('x') as f:f.write(data)
def resolve(p):
    q=Path(p)
    return q if q.is_absolute() else BASE/q
def verify_map(files):
    for name,digest in files.items():assert sha(resolve(name))==digest,name
    return len(files)
def metadata(p):return {'sha256':sha(p),'size_bytes':p.stat().st_size}
def is_build(p):
    return any(x=='build' or x.startswith('build-') or x in ['__pycache__','.cache','CMakeFiles'] for x in p.parts)
def text_selected(p):
    return not is_build(p) and (p.suffix.lower() in TEXT_EXT or p.name.startswith(('LICENSE','NOTICE','COPYING')))
def artifact_type(p):
    ext=p.suffix.lower()
    if ext in ['.wav','.flac','.aif','.aiff','.mp3','.m4a','.f32']:return 'audio_local_only'
    if ext in ['.npy','.npz']:return 'array_or_scalar_trace_local_only'
    if ext in ['.dylib','.so','.dll','.o','.obj','.a','.lib']:return 'compiled_binary_local_only'
    if is_build(p):return 'build_or_cache_local_only'
    return 'non_source_artifact_local_only'
def artifact_entry(p,path_label=None):
    entry={'path':str(p) if path_label is None else path_label,**metadata(p),'artifact_type':artifact_type(p),'copy_to_checkpoint':False}
    if p.suffix.lower()=='.npz':
        with zipfile.ZipFile(p) as z:
            entry['zip_members']=[{'name':x.filename,'uncompressed_bytes':x.file_size,'stored_bytes':x.compress_size} for x in z.infolist()]
        entry['metadata_only_no_array_interpretation']=True
    return entry
def external_artifact(p):
    return p.suffix.lower() in BINARY_EXT or 'Contents/MacOS' in str(p) or p.name=='FatstackRender'


def independent_verification(name,p):
    if name=='startup-planning':
        checked={}
        for filename in ['BOUNDS-FROZEN-BEFORE.json','BOUNDS-V2-FROZEN-BEFORE.json','RECIPROCAL-FROZEN-BEFORE.json','RELEASE-FROZEN-BEFORE.json','CLOCK-FROZEN-BEFORE.json']:
            checked[filename]=verify_map(read(p/filename)['files'])
        build=read(p/'RELEASE-BUILD-BEFORE.json');assert sha(resolve(build['library']))==build['sha256']
        # Verify existing serialized outcomes, without reevaluating the models.
        bound=read(p/'BOUNDS-V2-RESULTS.json')
        own=[r for r in bound['summary'] if r['hypothesis']=='current_literal/current_double_Gain' and r['role']=='h2-arm64']
        assert all(r['failed_points']==0 for r in own)
        clock=read(p/'CLOCK-RESULTS.json');assert clock['current_positive_control_matches_prior_all_points']
        assert (p/'RELEASE-BUILD-BEFORE-FAILED-EMPTY.json').stat().st_size==0
        return {'frozen_dependency_maps_unchanged':checked,'local_public_helper_binary_unchanged':True,
            'saved_known_source_controls_pass':True,'prior_failed_preparations_preserved':True,
            'retained_zero_byte_failed_receipt':'RELEASE-BUILD-BEFORE-FAILED-EMPTY.json',
            'scope':'Hash/metadata/serialized-control checks only; no scalar/audio/inverse reevaluation.'}
    if name=='f0-key-float-inverse':
        checked=verify_map(read(p/'FROZEN-BEFORE.json')['files'])
        source_checked=verify_map(read(p/'SOURCE-FROZEN-BEFORE-BUILD.json')['files'])
        trace=read(p/'TRACE-RECEIPT.json');trace_checked=verify_map(trace['files'])
        assert trace['all12_oldnative_and_actual_H2_audio_byte_exact'] and len(trace['records'])==12
        assert trace['total_audio_channel_words']==15425992
        for role in ['native-h2','h2-arm64','reference']:
            r=read(p/('INVERSE-'+role+'.json'));assert r['query_count']==4998 and r['empty_or_invalid_queries']==0 and len(r['points'])==4998
            if role!='reference':assert r['all_own_positive_controls_pass'] and all(x['own_positive_control_pass'] for x in r['points'])
        comparisons=read(p/'CONSTRAINT-COMPARISONS.json')
        assert comparisons['counts']['source_word_outside_reference_set']==642 and comparisons['counts']['above_all_reference']==642
        assert len(comparisons['comparisons'])==4998
        return {'final_frozen_dependencies_unchanged':checked,'source_frozen_dependencies_unchanged':source_checked,
            'trace_hashes_unchanged':trace_checked,'owned_audio_comparisons_preserved':12,'audio_channel_words':15425992,
            'native_positive_controls':4998,'H2_positive_controls':4998,'reference_nonempty_sets':4998,
            'saved_source_reference_mismatch_count':642,'scope':'Hash/metadata/serialized-query checks only; no trace or exact inverse rerun.'}
    checked=verify_map(read(p/'FROZEN-BEFORE.json')['files'])
    r=read(p/'RESULTS.json');assert r['all4998_H0_words_exactly_equal_owned_trace'] and len(r['rows'])==4998
    assert all(x['variants']['H0']['word']==x['source_R_word'] for x in r['rows'])
    h1=r['aggregates']['all/active']['H1'];assert h1['points']==642 and h1['word_membership']==0
    assert [h1['improve_vs_H0'],h1['regress_vs_H0'],h1['tie_vs_H0']]==[636,0,6]
    assert r['prior_near_full_closure_gate_remains_failed']
    return {'frozen_dependencies_unchanged':checked,'saved_H0_trace_word_equality_all4998':True,
        'saved_H1_active_improve_regress_tie':[636,0,6],'saved_H1_active_exact_membership':0,
        'prior_failed_closure_gate_preserved':True,'scope':'Hash/metadata/serialized-result checks only; no helper evaluation or score recomputation.'}


def external_refs(p,selected):
    refs={}
    for file in selected:
        # Full large result arrays have no dependency-map role. Their complete
        # bytes/hashes are selected, while all local artifact refs come from the
        # smaller immutable locks/receipts already retained alongside them.
        if file.suffix!='.json' or file.stat().st_size==0 or file.stat().st_size>=LARGE:continue
        data=read(file)
        if not isinstance(data,dict):continue
        mapping=data.get('files',{})
        if not isinstance(mapping,dict):continue
        for name,item in mapping.items():
            q=resolve(name)
            if not q.is_file() or q.is_relative_to(p) or not external_artifact(q):continue
            recorded=item if isinstance(item,str) else item.get('sha256') if isinstance(item,dict) else None
            if recorded is None:continue
            assert sha(q)==recorded,('Referenced local artifact differs',str(q))
            entry=refs.setdefault(str(q),artifact_entry(q))
            entry.setdefault('recorded_in',[]).append(str(file.relative_to(p)))
    return list(refs.values())


def main():
    handoff={}
    for name in STUDIES:
        p=V10/name
        assert not (p/'CHECKPOINT-MANIFEST.json').exists() and not (p/'CHECKPOINT-AUDIT.json').exists()
        verified=independent_verification(name,p)
        dump(p/'CHECKPOINT-AUDIT.json',{
            'study':name,'verification':verified,
            'root_closeout_decision':'Whole-model standard-log partial trial failed3/9gates, including hot automation/Color regressions. Raw209/UI21 retained; no promotion from these studies.',
            'no_new_math_audio_fit_or_source_edit':True,'frozen_originals_and_results_untouched':True})
        note=('Selective checkpoint evidence only. All frozen sources, locks, results, original failures and build-recovery receipts remain byte-identical. '
              'Large JSON files are original, uncompressed inputs to root\'s lossless gzip archive; manifest hashes refer to the decompressed original bytes. '
              'WAV/NPY/NPZ/dylib/objects/builds stay local with hashes/metadata. '
              'The whole-model standard-log trial failed; raw209/UI21 remains current. No product/device/Git action is performed here.\n')
        with (p/'CHECKPOINT-NOTE.md').open('x') as f:f.write(note)
        files=[q for q in sorted(p.rglob('*')) if q.is_file()]
        selected=[q for q in files if text_selected(q)]
        excluded=[artifact_entry(q,str(q.relative_to(p))) for q in files if not text_selected(q)]
        entries=[];large={}
        for q in selected:
            relative=str(q.relative_to(p));item={'path':relative,**metadata(q)}
            item['kind']='license' if q.name.startswith(('LICENSE','NOTICE','COPYING')) else 'source' if q.suffix in ['.py','.cpp','.c','.h','.hpp'] else 'receipt_or_result_or_text'
            if q.stat().st_size==0 and q.suffix=='.json':item['kind']='retained_zero_byte_failed_receipt'
            if q.suffix=='.json' and q.stat().st_size>=LARGE:
                item['recommended_storage']='lossless_gzip_original_hash_required'
                large[relative]={**metadata(q),'suggested_archive_path':relative+'.gz',
                    'hash_scope':'Original uncompressed bytes. Root must verify gzip decompression equals this SHA/size.'}
            entries.append(item)
        extern=external_refs(p,selected)
        licenses=[e['path'] for e in entries if e['kind']=='license']
        license_headers=[e['path'] for e in entries if e['path'].endswith('FastApproxMath.h')]
        manifest={'status':'CLOSED_RESEARCH_NO_PROMOTION_SELECTIVE_TEXT_CHECKPOINT',
            'study_root':str(p),'repository_relative_root':str(p.relative_to(BASE)),
            'files':{e['path']:e['sha256'] for e in entries},'entries':entries,
            'selected_files':len(entries),'selected_bytes':sum(e['size_bytes'] for e in entries),
            'large_json_originals':large,'large_json_original_count':len(large),
            'large_json_threshold_bytes':LARGE,'files_hashes_are_original_uncompressed_bytes':True,
            'gzip_action':'Root owns lossless gzip storage; this manifest does not rewrite/compress any original.',
            'excluded_local_artifacts':excluded,'excluded_local_artifact_count':len(excluded),
            'referenced_external_local_artifacts':extern,'referenced_external_local_artifact_count':len(extern),
            'licenses':{'selected_license_files':licenses,'selected_full_BSD_notice_headers':license_headers,
                'root_license':'LICENSE (MIT; existing repository file)',
                'public_math':'BSD-3-Clause full notice in FastApproxMath.h; existing scalar helper source/header retained by power-standard-log study.'},
            'independent_verification':{'audit_file':'CHECKPOINT-AUDIT.json','audit_sha256':sha(p/'CHECKPOINT-AUDIT.json'),**verified},
            'retained_failures':'All failed preparations, source hypotheses, build recoveries and empty failed receipts are selected exactly as retained. No gate relaxed or primary raw recording trimmed.',
            'scope':'Source/text/license/receipt/results only. No WAV/NPY/NPZ/dylib/object/build or proprietary binary copied.',
            'no_new_math_audio_fit_or_source_edit':True,
            'self_excluded':'CHECKPOINT-MANIFEST.json; copy this manifest separately alongside its selected entries.'}
        dump(p/'CHECKPOINT-MANIFEST.json',manifest)
        # Recheck the exact selected/excluded metadata after writing, without any
        # numerical evaluation or lossy transformation of the retained evidence.
        for e in entries:assert sha(p/e['path'])==e['sha256'] and (p/e['path']).stat().st_size==e['size_bytes']
        for e in excluded:assert sha(p/e['path'])==e['sha256']
        handoff[name]={'manifest':str(p/'CHECKPOINT-MANIFEST.json'),'manifest_sha256':sha(p/'CHECKPOINT-MANIFEST.json'),
            'selected_files':len(entries),'large_json_originals':len(large),'excluded_local_artifacts':len(excluded),
            'referenced_external_local_artifacts':len(extern),'selected_bytes':manifest['selected_bytes']}
    print(json.dumps(handoff,indent=2))


if __name__=='__main__':main()
