from pathlib import Path
import sys, hashlib
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'shared'))
import runner
base=(ROOT.parent/'shared/baseline.cpp').read_text()
old='''                envelope+=(level>envelope?attack:release)*(level-envelope);
                const double ratio=envelope/(p[n].threshold*detectorNormalization);'''
new='''                const double normalizedLevel=level/(p[n].threshold*detectorNormalization);
                envelope+=(normalizedLevel>envelope?attack:release)*(normalizedLevel-envelope);
                const double ratio=envelope;'''
assert base.count(old)==1
candidate=base.replace(old,new)
protocol={
 'experiment':'17-normalized-detector',
 'hypothesis':'Normalize the linked peak detector input by the current smoothed threshold and fixed detectorNormalization before the unchanged attack/release follower. The envelope is then the compressor ratio.',
 'formula':'q[n]=level[n]/(p[n].threshold*detectorNormalization); E[n]=E[n-1]+(q[n]>E[n-1]?attack:release)*(q[n]-E[n-1]); ratio=E[n]',
 'preserve':'All short-wake helpers, envelope initialization, stereo maximum, attack/release, threshold/control smoothing, normalization constant, makeup, gain, filters, idle gates and reduction law.',
 'static_equivalence':'Mathematically equivalent for constant threshold with corresponding initial envelope; finite arithmetic may differ. Moving threshold changes envelope history.',
 'prior_review':['Previous20 EXPERIMENT-TABLE: no normalized linear detector topology.', 'v11 compressor-law PRIOR-AUDIT: v5 log(level/threshold) before smoothing rejected; this candidate smooths the LINEAR normalized level, not log.', 'v11 separate-log REPORT: fixed post-envelope scalar-log graphs rejected; no such math replacement here.', 'v8 dynamics-isolation temporal-separation: existing evidence supports original feed-forward coordinates and identifies threshold residuals; not proof for this hypothesis.'],
 'fitting':'None. One fixed source and protocol, no parameter optimization or output-dependent revision.',
 'data_role':'All shared159 records reused selection/regression data; not independent unseen validation.',
 'acceptance':'All finite, all current H0 goldens exact, every complete raw RMS and peak nonregression, no lost 1e-6 FS passes. Preserve all failures.',
 'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
}
runner.trial(ROOT/'trial',candidate,protocol)
