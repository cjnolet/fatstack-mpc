# 05: Common-direction per-channel envelopes — rejected

The actual frozen candidate uses two channel detector memories and links their maximum for stereo gain. The existing stereo peak versus previous linked envelope selects one common attack/release coefficient for both channel updates. Each update targets its own absolute channel sample times the unchanged linear calibration. Makeup, threshold, reduction, timing constants, processing order, all idle gates and c655 short-wake/long-idle helpers remain unchanged.

The originally assigned independent attack/release followers followed by maximum were already executed in `FATSTACK-build/fatstack-mpc/measurements/sample-accuracy-2026-12-15/dynamics-v3/stereo_link_check.py`, mode1. That older study reconstructs a linear signal through an inverse limiter from a baseline render and scores short gain-event windows at44100/96000; it is not this current complete native graph. Modes2–4 cover mean followers, mean input and RMS input. Before freezing or rendering, the coordinator was notified of the change to shared coefficient selection. This is a bounded distinct topology, not a novelty claim for channel followers.

All159 known selection/regression records were actually rendered through strict private H0 and H1 builds with `shared/runner_gzip.py`. All159 H0 golden arrays are byte exact; all outputs are finite. H1 improves RMS on0 records, regresses RMS on81 and peak on76;78 complete native arrays remain identical. Existing1e-6FS peak passes remain53→53. All18 identical-channel input negative controls remain byte exact.

Both prospective gates fail. The strict full-record RMS/peak nonregression gate fails. The engineering screen also fails: error increases exceed1e-6FS and no nonsilent record with H0 RMS>1e-5FS improves both RMS and peak by1%. Maximum RMS error increase is0.12013455823204931FS (`r44100/p256/F100_before65/expired_wake`); maximum peak error increase is0.41472017765045166FS (`v7/v7ref84/0880`). No tuning or follow-up candidate was selected after rendering.

Evidence paths relative to this directory:

- `run.py`, `candidate.cpp`, `PROTOCOL.json`, `OUTER-FROZEN-BEFORE.json`: exact outer script/source/protocol and their hashes fixed before execution; post-run integrity asserted.
- `trial/H0.cpp`, `trial/H1.cpp`, `trial/H1.patch`: exact sources and patch. Only reset/state and detector recurrence differ.
- `trial/FROZEN-BEFORE.json`: runner/source/protocol/records/input/reference/current-golden/framework hashes frozen before compilation/output. `trial/BUILD.json` and `trial/build/{H0,H1}/compile.log`: exact strict compiler commands, library hashes and logs.
- `trial/RECORDS.json`, `trial/RESULTS.json`, `trial/SUMMARY.json`: full159 indexed records, full raw stereo metrics, raw native output hashes and decision.
- `SCREENS.json`, `ALL-REGRESSIONS.json`: both screens, every negative control, all records regressing either metric with complete H0/H1 scores and deltas.
- `trial/audio/H0/000.npy.gz` through `158.npy.gz`, and corresponding H1 files: all318 complete native arrays, losslessly gzip-compressed without quantization; every gzip was reopened and checked finite. Index maps directly to RECORDS/RESULTS. Read with gzip.open then numpy.load.
- `run.log`, `OUTPUT-MANIFEST.json`: execution output and retained artifact hashes (manifest created before this report).

Known data only; no fresh licensed-reference acquisition, independent validation, fullwrapper/MPC parity, CPU test or release claim. No Git/device/install changes. Product DSP remains unchanged.
