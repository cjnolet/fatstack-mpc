from pathlib import Path
import json,hashlib
HERE=Path(__file__).resolve().parent
load=lambda p:json.loads(p.read_text())
r=load(HERE/'trial/RESULTS.json');p=load(HERE/'trial/PERCEPTUAL.json');s=load(HERE/'trial/SUMMARY.json')
fail=[]
for x,z in zip(r['rows'],p['rows']):
 b,c=[x['models'][m]['full'] for m in ['H0','H1']]
 y,w=[z['models'][m] for m in ['H0','H1']]
 fail.append({'id':x['id'],'rate':x['rate'],'raw_rms_delta_FS':c['rms_FS']-b['rms_FS'],'raw_peak_delta_FS':c['peak_FS']-b['peak_FS'],'lost_1e_6_pass':b['pass_1e_6'] and not c['pass_1e_6'],'loss_delta_dB':w['loss_dB_heuristic']-y['loss_dB_heuristic'],'spectral_p95_delta_dB':w['erb_abs_dB']['p95']-y['erb_abs_dB']['p95'],'envelope_p95_delta_dB':w['envelope_abs_dB']['p95']-y['envelope_abs_dB']['p95'],'ild_p95_delta_dB':w['ild_abs_dB']['p95']-y['ild_abs_dB']['p95'],'proxy_guard_failure':x['id'] in p['proxy_guard_failures']})
(HERE/'ALL-DELTAS.json').write_text(json.dumps(fail,indent=2)+'\n')
worst=sorted(fail,key=lambda x:x['loss_delta_dB'],reverse=True)[:8]
lines=['| ID | RMS delta FS | Peak delta FS | Proxy loss delta dB | Spectral p95 delta dB | Envelope p95 delta dB | ILD p95 delta dB |','|---|---:|---:|---:|---:|---:|---:|']
for x in worst:lines.append('| '+x['id']+' | '+' | '.join(f"{x[k]:.7g}" for k in ['raw_rms_delta_FS','raw_peak_delta_FS','loss_delta_dB','spectral_p95_delta_dB','envelope_p95_delta_dB','ild_p95_delta_dB'])+' |')
report=f'''# 06: Nominal double highpass reevaluation

Reject this candidate under both the retained historical raw screen and the new prospective perceptual proxy screen. This is deliberate reevaluation of an old related nominal HP family, not a new discovery. The earlier nominal Float32 off-anchor candidate failed all eight 88.2/192kHz records; those failures remain historical failures. This experiment is different in precision and coverage: double coefficients/state and nominal20/30Hz Q=2/3 at every rate, with identifiedHpPair=0. No parameters were fitted, and exactly one fixed candidate was rendered. Round1/2/3 experiment tables and the earlier sample-rate report were reviewed.

The exact three-line source replacement is retained in trial/H1.patch. Existing 44.1kHz highpassInitial and startup/ramp timing remain unchanged. The interpolated scalar linearGain and measured-rate scalar calibration remain unchanged, as do Color, compressor/limiter, control/math, short/long wake helpers,17 parameter identities/UI/ranges/presets,1x processing and32frame wrapper. Stable common physical filters were hypothesized to reduce LF history/phase discrepancy; these measurements do not support that hypothesis on this panel.

Actual strict CLT-O3 H0/H1 shared-runner builds rendered all159 known selection/regression records. Every current-main H0 golden is word exact, and all318 full stereo arrays are finite. Nothing was reused from historical candidate arrays. Raw RMS improves8/regresses133; peak regresses133. Existing peak<=1e-6FS passes fall53→18; {sum(x['lost_1e_6_pass'] for x in fail)} passes are lost.18 records are H0/H1 word exact. Historical strict decision is REJECT_OR_NO_BENEFIT. Every raw metric remains in trial/RESULTS.json, with every positive/negative delta and lost pass in ALL-DELTAS.json.

The frozen shared perceptual method scores159 records,141 with active reference cells. Pooled loss rises from {p['baseline_mean_loss_dB']:.12g} to {p['candidate_mean_loss_dB']:.12g}dB. There are no qualifying strong spectral improvements, and7 records violate the prospective spectral/envelope/ILD p95 guard. Status: NO_PROXY_PROMOTION. Full active masks/feature definitions are in the root PERCEPTUAL-PROTOCOL.md and shared/perceptual.py, frozen by hash before rendering. All feature aggregates, residual ratios and inactive-band diagnostics are retained in trial/PERCEPTUAL.json.

Worst pooled-loss increases (all full-record metrics, positive deltas worsen):

{chr(10).join(lines)}

Proxy guard failures:

{chr(10).join('- '+x for x in p['proxy_guard_failures'])}

The primary and proxy scores use no fitted gain, alignment, normalization or trimming. All159 are known data; this is not independent or genuinely fresh validation. Proxy scores are a heuristic screening aid, not hearing thresholds or proof of audibility/inaudibility. No human listening, actual plugin/wrapper/MPC or CPU testing was performed here; this rejected selection candidate is not proposed for adoption.

Reproduce with run.py using focus-dynamics-mpc/.venv/bin/python. Candidate source SHA256: `{hashlib.sha256((HERE/'candidate.cpp').read_bytes()).hexdigest()}`. Outer script/source/proxy/protocol hashes are in OUTER-FREEZE.json; trial/FROZEN-BEFORE.json additionally freezes candidate, protocol, all159 records/input/reference/goldens, bridge/SDK and build sources before outputs. trial/BUILD.json records exact compiler flags/library hashes and compile logs are under trial/build/. run.log retains execution output. Complete unquantized compressed outputs are trial/audio/H0/000.npy.gz through158.npy.gz and corresponding H1 files, content-addressed/hardlinked by the prescribed shared runner. No repository, product source, Git, install or device change occurred.
'''
(HERE/'REPORT.md').write_text(report)
frozen=load(HERE/'trial/FROZEN-BEFORE.json')['files']
outer=load(HERE/'OUTER-FREEZE.json')['files']
checks={k:hashlib.sha256(Path(k).read_bytes()).hexdigest()==v for k,v in (frozen|outer).items()}
assert all(checks.values())
(HERE/'FREEZE-AUDIT.json').write_text(json.dumps({'all_frozen_files_unchanged':True,'files':len(checks)},indent=2)+'\n')
