# 18 — Power-domain compressor envelope

Rejected. Across all 159 shared known selection/regression records, RMS improved in 0, regressed in 83, and tied in 76. Peak regressed in 82. There are 83 records failing the strict per-record gate. Both H0 and H1 retained 53 complete raw 1e-6 FS passes; no existing pass was lost. All samples were finite and all 159 currentmain H0 goldens matched exactly. No candidate adjustment followed these results.

## Exact candidate and rationale

The detector remains the stereo peak `max(abs(L),abs(R))*linear`. H1 tracks its square in the original double envelope, selecting attack/release by comparing squared input with state. Before the unchanged threshold/detectorNormalization division, H1 computes `sqrt(max(envelope,0.0))`. Both original coefficients c become `1-(1-c)*(1-c)`: attack approximately 0.016718373712863666, release approximately 0.0013774654981340007. These rules were frozen before compilation/output, with no fit.

For zero input, the envelope amplitude decays by `sqrt(1-c_power)=1-c_original`, apart from floating arithmetic. This preserves the zero-input amplitude decay time, not the full attack trajectory or release toward a nonzero input. The same analytic mapping is applied to attack for one fixed conventional coordinate change; no claim of identical attack response is made. The stereo link, calibration, reduction power, normalization, controls, audio graph, idle logic and strong shortwake helpers remain inherited.

Prior review found the v5 `tools/research_dynamics_v5.py` domain1 experiment was already a true squared-input/square-root-output envelope, not just a scalar exponent or power-helper substitution. Its independently fitted attack/release were .004190050354292624/.0010071141350657435. Its isolated reference-F0 prototype and rejected validation are described in `measurements/refinement-v5-2026-12-15/dynamics/README.md` and `model-lock.json`. This is not a new topology; the distinct precise candidate here uses a prospectively fixed analytic decay-preserving mapping, no fitted coefficients, and the complete current native graph. The older twenty-agent experiment table was also reviewed. No exact prior implementation of this fixed mapping was found in this bounded review.

## Measured failure

Largest RMS regression: record 24, `v7/v7ref84/0883`, rose from 5.006832930355749e-6 to 0.051226400657220186 FS RMS; peak rose from 0.0003806948661804199 to 0.4311308264732361 FS. These are raw full-waveform comparisons with no alignment, normalization, trimming, or fitted output gain. The severe regressions agree with the prior evidence favoring the amplitude peak follower.

## Reproduction and retained evidence

Run from the workspace root:

```sh
'/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python' fatstack-twenty-round2-20261217/18-power-envelope/run.py
```

The script intentionally requires its `trial` directory not to exist, preventing accidental overwrite of the frozen run. For reproduction use an owned fresh copy/directory. `run.py` contains the exact asserted substitutions; `trial/frozen-run.py` is included in the pre-output hash freeze. `trial/H0.cpp`, `H1.cpp` and `H1.patch` retain actual source and patch. H1 SHA256: `13b5804d34b9df66a144f4ed363bb25fdd6cb474b54dc9520098b6b948d78584`.

`trial/FROZEN-BEFORE.json` hashes actual sources, script snapshot, protocol, records, build inputs, SDK headers and every input/reference/currentgolden before candidate output. `trial/BUILD.json` preserves exact strict clang commands and library hashes; compiler logs and render libraries are retained under `trial/build`. Both models compiled with C++17/O3, no fast-math, no contraction and no associative math. `trial/PROTOCOL.json`, `RECORDS.json`, `RESULTS.json`, `SUMMARY.json` and complete `FAILURES.json` retain protocol and all outcomes. `trial/audio/H0/000.npy` through `158.npy` and matching H1 files retain all 318 native arrays.

The runner rechecked all frozen file hashes after output generation. Shared159 are reused selection/regression data, not independent unseen validation. No original repository, shared source, Git state, device, installation or proprietary implementation was changed or inspected.
