from pathlib import Path
import sys,hashlib,json
HERE=Path(__file__).resolve().parent
SHARED=HERE.parent/'shared'
sys.path.insert(0,str(SHARED))
import runner
base=(SHARED/'baseline.cpp').read_text()
old='            for(int stage=0;stage<3;++stage) {'
new='            for(int stage : {0,2,1}) {'
assert base.count(old)==1
candidate=base.replace(old,new)
(HERE/'candidate.cpp').write_text(candidate)
protocol={
 'experiment':'05 HP1 -> Color -> HP2',
 'hypothesis':'Color and HP2 commute only for exact time-invariant arithmetic; reordering tests finite arithmetic, startup, time variation and role-local activity behavior.',
 'patch':'Only filter visitation order changes from role indexes 0,1,2 to 0,2,1; filters, coefficient state, measured HP ramp, idle gates and all control clocks stay indexed by original role. Shortwake helpers unchanged.',
 'prior_scope_review':'Earlier twenty EXPERIMENT-TABLE reviewed: Color arithmetic/interpolation/decoding, HP rate warp, short-wake and other boundary proposals; no HP1-Color-HP2 order candidate listed.',
 'records':'All 159 shared reused selection/regression records. No fitting and no independent unseen validation claim.',
 'gate':'Finite, exact H0 current-main goldens for all applicable records, every complete raw RMS/peak nonregression and no lost 1e-6 FS pass. Any failure retained and rejects.',
 'candidate_changes_after_output':False,
 'run_script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
 'command':'/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python fatstack-twenty-round2-20261217/05-hp-color-hp/run.py'
}
runner.trial(HERE/'trial',candidate,protocol)
