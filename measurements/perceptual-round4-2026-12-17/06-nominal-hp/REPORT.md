# 06: Nominal double highpass reevaluation

Reject this candidate under both the retained historical raw screen and the new prospective perceptual proxy screen. This is deliberate reevaluation of an old related nominal HP family, not a new discovery. The earlier nominal Float32 off-anchor candidate failed all eight 88.2/192kHz records; those failures remain historical failures. This experiment is different in precision and coverage: double coefficients/state and nominal20/30Hz Q=2/3 at every rate, with identifiedHpPair=0. No parameters were fitted, and exactly one fixed candidate was rendered. Round1/2/3 experiment tables and the earlier sample-rate report were reviewed.

The exact three-line source replacement is retained in trial/H1.patch. Existing 44.1kHz highpassInitial and startup/ramp timing remain unchanged. The interpolated scalar linearGain and measured-rate scalar calibration remain unchanged, as do Color, compressor/limiter, control/math, short/long wake helpers,17 parameter identities/UI/ranges/presets,1x processing and32frame wrapper. Stable common physical filters were hypothesized to reduce LF history/phase discrepancy; these measurements do not support that hypothesis on this panel.

Actual strict CLT-O3 H0/H1 shared-runner builds rendered all159 known selection/regression records. Every current-main H0 golden is word exact, and all318 full stereo arrays are finite. Nothing was reused from historical candidate arrays. Raw RMS improves8/regresses133; peak regresses133. Existing peak<=1e-6FS passes fall53→18; 35 passes are lost.18 records are H0/H1 word exact. Historical strict decision is REJECT_OR_NO_BENEFIT. Every raw metric remains in trial/RESULTS.json, with every positive/negative delta and lost pass in ALL-DELTAS.json.

The frozen shared perceptual method scores159 records,141 with active reference cells. Pooled loss rises from 0.0190766612864 to 0.0530852047577dB. There are no qualifying strong spectral improvements, and7 records violate the prospective spectral/envelope/ILD p95 guard. Status: NO_PROXY_PROMOTION. Full active masks/feature definitions are in the root PERCEPTUAL-PROTOCOL.md and shared/perceptual.py, frozen by hash before rendering. All feature aggregates, residual ratios and inactive-band diagnostics are retained in trial/PERCEPTUAL.json.

Worst pooled-loss increases (all full-record metrics, positive deltas worsen):

| ID | RMS delta FS | Peak delta FS | Proxy loss delta dB | Spectral p95 delta dB | Envelope p95 delta dB | ILD p95 delta dB |
|---|---:|---:|---:|---:|---:|---:|
| v7/v7ref84/0877 | 0.01165619 | 0.2278081 | 0.2033415 | 0.3729931 | 0.3168799 | 0.5074938 |
| v7/v7ref84/0883 | 0.01165821 | 0.2278081 | 0.2033244 | 0.3709047 | 0.3168799 | 0.5039939 |
| v7/v7ref84/0885 | 0.01165604 | 0.2278081 | 0.2032631 | 0.3707374 | 0.3168799 | 0.5070024 |
| r44100/p8192/F100_before65/expired_wake | 0.01707672 | 0.1506479 | 0.1816027 | 0.2783851 | 0.3052058 | 0.3110524 |
| r44100/p256/F100_before65/expired_wake | 0.01666247 | 0.3179163 | 0.1176561 | 0.2106134 | 0.08720391 | 0.2869647 |
| prefix48/p8192/A/all_neutral/probe.wav | 0.01657541 | 0.6284212 | 0.105572 | 0.04962879 | 0.06267087 | 0.01585381 |
| prefix48/p353024/A/all_neutral/probe.wav | 0.01125329 | 0.6284212 | 0.1027856 | 0.05072088 | 0.06270047 | 0.01624374 |
| factorial16/A/all_controls_held | 0.01125329 | 0.6284212 | 0.1027856 | 0.05072088 | 0.06270047 | 0.01624374 |

Proxy guard failures:

- v7/v7ref84/0877
- v7/v7ref84/0882
- v7/v7ref84/0883
- v7/v7ref84/0885
- r44100/p256/F100_before65/expired_wake
- r44100/p8192/F50_before1/expired_wake
- r44100/p8192/F100_before65/expired_wake

The primary and proxy scores use no fitted gain, alignment, normalization or trimming. All159 are known data; this is not independent or genuinely fresh validation. Proxy scores are a heuristic screening aid, not hearing thresholds or proof of audibility/inaudibility. No human listening, actual plugin/wrapper/MPC or CPU testing was performed here; this rejected selection candidate is not proposed for adoption.

Reproduce with run.py using focus-dynamics-mpc/.venv/bin/python. Candidate source SHA256: `e961604471a59a8fd38b60b2802d8221b6925a65ecf8cc3829d67116b923164d`. Outer script/source/proxy/protocol hashes are in OUTER-FREEZE.json; trial/FROZEN-BEFORE.json additionally freezes candidate, protocol, all159 records/input/reference/goldens, bridge/SDK and build sources before outputs. trial/BUILD.json records exact compiler flags/library hashes and compile logs are under trial/build/. run.log retains execution output. Complete unquantized compressed outputs are trial/audio/H0/000.npy.gz through158.npy.gz and corresponding H1 files, content-addressed/hardlinked by the prescribed shared runner. No repository, product source, Git, install or device change occurred.
