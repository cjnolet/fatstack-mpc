#!/usr/bin/env python3
"""Owned 96 kHz float HP kernels: ordinary period2 versus period4 carrier."""
import ctypes
import hashlib
import json
from pathlib import Path
import subprocess

import numpy as np
from scipy.io import wavfile

OUT = Path(__file__).resolve().parent
PARENT = OUT.parent
CPP = r'''
#include "../inverse-hp-instrument/generate.cpp"
extern "C" void natural(size_t n,int period,float amplitude,float* first,float* second) {
 HP a{word(0x3f7fc004u),word(0xbfffbffdu),word(0x3f7f8016u)};
 HP b{word(0x3f7fa00cu),word(0xbfff9ffcu),word(0x3f7f4039u)};
 for(size_t i=0;i<n;++i){
  const float input=i%size_t(period)<size_t(period/2)?amplitude:-amplitude;
  first[i]=a.process(input);second[i]=b.process(first[i]);
 }
}
'''


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def main():
    assert not (OUT / 'FROZEN-BEFORE.json').exists()
    source = OUT / 'natural.cpp'
    source.write_text(CPP)
    temporal = PARENT / 'temporal-separation'
    own = temporal / 'renders/fatstack/F0/keyA.wav'
    dependency = PARENT / 'inverse-hp-instrument/generate.cpp'
    dump(OUT / 'FROZEN-BEFORE.json', {
        'scope': 'Owned reconstructed float HP pair only; no inverse and no reference plugin loading/output.',
        'periods': [2, 4], 'input_peak': 2. ** -4, 'frames': 288017, 'rate': 96000,
        'stat_windows_seconds': [[.2, .5], [1.9, 2.5], [.2, 2.5]],
        'gate': 'Maximum minus minimum absolute float word across a declared window≤4ULP. Report each sign/parity separately too.',
        'existing_owned_actual_F0_comparison': str(own),
        'files': {str(p): sha(p) for p in [Path(__file__), source, dependency, own, temporal / 'input-96000/keyA.wav']}})
    command = ['clang++', '-std=c++17', '-O3', '-ffp-contract=off', '-fno-fast-math', '-shared', '-dynamiclib',
               '-isystem', '/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1',
               str(source), '-o', str(OUT / 'natural.dylib')]
    r = subprocess.run(command, text=True, capture_output=True)
    (OUT / 'compile.log').write_text(r.stdout + r.stderr)
    r.check_returncode()
    lib = ctypes.CDLL(str(OUT / 'natural.dylib'))
    arr = np.ctypeslib.ndpointer(dtype=np.float32, flags='C_CONTIGUOUS')
    lib.natural.argtypes = [ctypes.c_size_t, ctypes.c_int, ctypes.c_float, arr, arr]
    rows = []
    period2 = None
    for period in (2, 4):
        a, b = np.empty(288017, np.float32), np.empty(288017, np.float32)
        lib.natural(len(a), period, 2. ** -4, a, b)
        np.save(OUT / f'period{period}-HP1.npy', a)
        np.save(OUT / f'period{period}-HPpair.npy', b)
        if period == 2:
            period2 = b
        for stage, audio in (('HP1', a), ('HPpair', b)):
            for first, last in ((.2, .5), (1.9, 2.5), (.2, 2.5)):
                lo, hi = round(first * 96000), round(last * 96000)
                mag = abs(audio[lo:hi]);words = mag.view(np.uint32)
                parity = []
                for phase in range(period):
                    values = mag[np.arange(lo, hi) % period == phase]
                    parity.append({'phase': phase, 'minimum': float(np.min(values)), 'maximum': float(np.max(values)),
                                   'float_word_span': int(np.max(values.view(np.uint32))) - int(np.min(values.view(np.uint32)))})
                span = int(np.max(words)) - int(np.min(words))
                rows.append({'period': period, 'stage': stage, 'window_seconds': [first, last],
                             'minimum_magnitude_fs': float(np.min(mag)), 'maximum_magnitude_fs': float(np.max(mag)),
                             'float_word_span': span, 'passes4ULP': span <= 4, 'parity': parity})
    _, actual = wavfile.read(own)
    K = 1.1219635009765625 * (1.011566162109375 * .9885520935058594)
    prediction = np.asarray(period2[:240000].astype(float) * K, dtype=np.float32)
    delta = prediction.astype(float) - actual[:240000, 1].astype(float)
    proof = {'scope': 'Public F0 gain times owned HP output, before the actual input key changes.',
             'maximum_error_fs': float(np.max(abs(delta))), 'rms_error_fs': float(np.sqrt(np.mean(delta * delta))),
             'exact_channel_samples': int(np.count_nonzero(prediction.view(np.uint32) == actual[:240000, 1].view(np.uint32))),
             'channel_samples': len(prediction)}
    lock = json.loads((OUT / 'FROZEN-BEFORE.json').read_text())
    assert all(sha(name) == expected for name, expected in lock['files'].items())
    dump(OUT / 'RESULTS.json', {'rows': rows, 'existing_owned_actual_F0_proof': proof,
                               'no_reference_audio_loaded_or_rendered': True, 'files_unchanged': True,
                               'binary_sha256': sha(OUT / 'natural.dylib')})
    print(json.dumps({'HPpair_windows': [x for x in rows if x['stage'] == 'HPpair'], 'owned_actual_proof': proof}, indent=2))


if __name__ == '__main__':
    main()
