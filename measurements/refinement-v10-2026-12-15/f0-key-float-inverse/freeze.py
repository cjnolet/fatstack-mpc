#!/usr/bin/env python3
"""Source/build/final artifact pins only. Never loads DSP or runs inverse math."""
import argparse
import json
from pathlib import Path
import sys

sys.dont_write_bytecode=True
import prepare as p

OUT=p.OUT;POST=p.POST;OLD=p.OLD


def verify(files):
    for path,digest in files.items():assert p.sha(path)==digest,path


def source_check():
    source=p.read(OUT/'SOURCE-FROZEN-BEFORE-BUILD.json');verify(source['files'])
    baseline=(OUT/'baseline/bridge.cpp').read_text();instrument=(OUT/'instrument/bridge.cpp').read_text()
    assert p.strip_bridge(instrument)==baseline
    model=(OUT/'baseline/model.cpp').read_text();changed=(OUT/'instrument/model.cpp').read_text()
    assert changed==model.replace('\nprivate:\n','\npublic:\n',1)
    return source


def build_lock():
    source=source_check();binary=OUT/'trace.dylib';assert binary.exists()
    p.dump(OUT/'BUILD-BEFORE-TRACE.json',{'source_freeze_sha256':p.sha(OUT/'SOURCE-FROZEN-BEFORE-BUILD.json'),
        'binary':str(binary),'sha256':p.sha(binary),'command':source['build_command'],
        'no_DSP_or_trace_or_inverse_output':True})


def final():
    source_check();assert not (OUT/'ROOT-GO.json').exists() and not (OUT/'traces').exists()
    assert not (OUT/'FROZEN-BEFORE.json').exists()
    build=p.read(OUT/'BUILD-BEFORE-TRACE.json');assert p.sha(build['binary'])==build['sha256']
    capture=p.read(POST/'FROZEN-BEFORE.json');verify(capture['files'])
    assert p.sha(POST/'FROZEN-BEFORE.json')=='62626be05851b95101b1174b521ebb5b7fe8c1d2c889de85a159b4c131f9be81'
    roles={}
    for role in ['h2-arm64','reference']:
        receipt=p.read(POST/('RENDER-'+role+'.json'));verify(receipt['files'])
        assert receipt['role']==role and receipt['outputs']==12
        assert receipt['original_freeze_sha256']==p.sha(POST/'FROZEN-BEFORE.json')
        if role=='h2-arm64':assert receipt['native_parity']['all12_byte_exact']
        roles[role]={'receipt_sha256':p.sha(POST/('RENDER-'+role+'.json')),
                     'pair_guards':receipt['pair_guards']}
    assert (POST/'RESULTS.json').exists(),'Wait for capture closeout/guard results before final binding'
    files=p.inventory(OUT)|p.inventory(POST)|capture['files']
    p.dump(OUT/'FROZEN-BEFORE.json',{'status':'STOP_FOR_ROOT_REVIEW_BEFORE_TRACE_OR_INVERSE',
        'files':files,'source_freeze_sha256':p.sha(OUT/'SOURCE-FROZEN-BEFORE-BUILD.json'),
        'build_sha256':p.sha(OUT/'BUILD-BEFORE-TRACE.json'),
        'capture_freeze_sha256':p.sha(POST/'FROZEN-BEFORE.json'),'capture_roles':roles,
        'old_native_predictions_sha256':p.sha(OLD/'NATIVE-PREDICTIONS-FROZEN.json'),
        'old_failed_instrument_preserved':True,'queryset_sha256':p.sha(OUT/'QUERYSET.json'),
        'no_trace_or_exact_inverse_output_yet':True,
        'GO_contract':'ROOT-GO.json must bind this finalfreezeSHA and explicitly allow stages trace/inverse. Compile alone does not authorize either stage.',
        'new_reference_audio_or_product_candidate':False})
    print('Finalfreeze',p.sha(OUT/'FROZEN-BEFORE.json'),'dependencies',len(files),'STOPbeforetrace/inverse')


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['source-check','build-lock','final']);a=parser.parse_args()
    {'source-check':source_check,'build-lock':build_lock,'final':final}[a.stage]()
