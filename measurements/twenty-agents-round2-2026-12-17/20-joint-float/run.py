from pathlib import Path
import sys, hashlib
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'shared'))
import runner
prior=HERE.parent.parent/'fatstack-twenty-agents-20261217'
candidate=(HERE.parent/'shared/baseline.cpp').read_text()
provenance={}
# Transfer precisely the original isolated graph edits, without reinterpretation.
import difflib
for folder in ['02-float-compressor','05-limiter-boundaries']:
    h0=(prior/folder/'H0.cpp').read_text()
    h1=(prior/folder/'H1.cpp').read_text()
    a=h0.splitlines(True); b=h1.splitlines(True)
    edits=[(a[i:j],b[k:l]) for tag,i,j,k,l in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes() if tag!='equal']
    for old,new in edits:
        old=''.join(old);new=''.join(new)
        if old:
            assert candidate.count(old)==1,(folder,old)
            candidate=candidate.replace(old,new,1)
        else:
            # Limiter helper insertion has an exact unchanged local anchor.
            assert new.startswith('\nfloat measuredAudioFloat')
            anchor='constexpr int tableSize = 4096;\n'
            assert candidate.count(anchor)==1
            candidate=candidate.replace(anchor,anchor+new,1)
    provenance[folder]={str(prior/folder/f):runner.sha(prior/folder/f) for f in ['H0.cpp','H1.cpp','H1.patch']}
protocol={
 'hypothesis':'At identified rates the compressor audio and immediately adjacent limiter audio use the two prior isolated Float32 boundary graphs jointly; their paired rounding may explain output differences better than either graph alone.',
 'candidate':'Exact unmodified edits from prior agents02 compressor Float graph and05 limiter audio graph, jointly on current c655. No other edits.',
 'unchanged':'Color, HP, parameters, control/envelope math, short/long idle recovery, fallback rate branches and +/-24dB Gain.',
 'gate':'All159 complete raw RMS and peak nonregression, no lost1e-6 FS pass, finite; all current H0 goldens word exact. Any regression rejects.',
 'data_status':'All159 are reused selection/regression data, not independent validation.',
 'scoring':'Full native stereo, no alignment, trimming, normalization or gain fit.',
 'prior_sources':provenance,
 'script_sha256':runner.sha(__file__),
 'single_candidate':True,
}
runner.trial(HERE/'trial',candidate,protocol)
