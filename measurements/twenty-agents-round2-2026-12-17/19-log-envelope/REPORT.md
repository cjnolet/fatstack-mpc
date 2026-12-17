# Log-domain temporal envelope: rejected

The fixed floor-initialized log temporal follower fails the strict shared159 screen. RMS improves on **0** records and regresses on **81**; peak error regresses on **78**. All 159 H0 outputs exactly reproduce current-main goldens and all candidate outputs are finite. The 53 baseline passes at 1e-6 FS remain passes, but that does not offset the complete-record regressions. 78 recordings are byte-identical between H0 and H1.

The arithmetic mean of complete-record RMS errors rises from 0.0011056445363675995 to 0.017902394623513368 FS. The worst RMS regression is index19, `v7/v7ref84/0878`: RMS 6.367424740718207e-6 to 0.1277076853055457 FS; peak 4.118680953979492e-5 to 0.9009452015161514 FS. All 81 failed rows are retained in `trial/FAILURES.json`, with every row in `trial/RESULTS.json` and all 318 native arrays in `trial/audio/{H0,H1}/NNN.npy`.

The exact prospectively fixed mechanism initializes the envelope to ln(1e-30 FS), takes ln(max(linkedLevel,1e-30)), selects the original attack or release by comparison in log coordinates, and updates that log state with the original coefficient. It reconstructs exp(logEnvelope) before the original threshold × detectorNormalization division and unchanged public reduction power. Both member initialization and reset use the declared floor. Stereo peak linking, controls, short-wake replay, idle gates, filters, coefficients and all unrelated helpers remain intact. No correction, fitting, floor search or candidate revision follows the output.

Prior scope matters: the v11 compressor-law PRIOR-AUDIT documents a rejected v5 temporal log2(level/threshold) follower, with mean quiet RMS 2.864e-4 versus production 5.708e-8 FS. This test is a related bounded variant with absolute-level natural logarithm, explicit floor initialization and unchanged downstream reduction; it is not a novel log-domain topology. It is distinct from v10 standard-log and v11 separate-log scalar graphs, which operate after the original linear temporal follower. The earlier20 EXPERIMENT-TABLE, v11 prior audit/report and reference policy were reviewed before rendering.

`run.py` contains the complete source construction and protocol. `trial/H1.cpp`, `trial/H1.patch` and `trial/PROTOCOL.json` pin the precise candidate. The shared runner froze its own dependency set, both sources, protocol, RECORDS, run-script hash and input/reference/current-golden hashes in `trial/FROZEN-BEFORE.json` before build or candidate output. All 370 frozen files rehashed successfully after the run. Strict compiler commands, library hashes and compile logs are in `trial/BUILD.json` and `trial/build/`; compilation uses clang++ C++17/O3, no fast math, no contraction and no associative math.

Run from the workspace:

```sh
'/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python' fatstack-twenty-round2-20261217/19-log-envelope/run.py
```

The trial is immutable and the script intentionally refuses to overwrite its freeze. These 159 records are reused selection/regression material, not independent unseen validation. No new reference capture, source promotion, Git action, SDK/device change or proprietary inspection occurred.
