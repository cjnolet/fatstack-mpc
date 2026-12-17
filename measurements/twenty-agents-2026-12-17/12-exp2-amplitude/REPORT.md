# Double exp2 Color amplitude precision trial

**Rejected:** one frozen candidate completed all141 fullraw stereo evaluations. RMS improves8 records and regresses5; peak never regresses. Passes remain49/141 at max≤1e-6 FS. All114 freshly compiled H0 arrays match main golden words exactly; every output is finite. No product changes.

Only `std::pow(10.0, gainDb / 40)` becomes `std::exp2(gainDb * (std::log2(10.0) / 40.0))`. Every operand and result is Double. This exact-real identity changes floating-point expression and library evaluation only; all states, targets, timing, clocks, smoothing, interpolation, activation, and other RBJ nodes are preserved. No grid or follow-up candidate was run.

Before freeze, reviewed the v22 AMPLITUDE-PRIOR-NOTE, the v3 research source/README, and prior round2/twenty-agent patches. The earlier v3 amplitude3 expression uses public `fatstackMath::exp2(float(db)*.08304820237218406f)`, a distinct Float approximation. Searches of earlier measurement md/py/patch/json artifacts did not find this exact standard Double formulation. It is not the earlier Float amplitude quantization or power-coordinate smoothing experiment.

These are reused selection/regression records:114 current-main anchors and27 physically matched Gain0 benchmark records, including Color0/25/100 at44.1/48/96kHz. No claim of unseen validation or audible improvement follows from tiny numerical differences. No fitted gain, alignment, normalization, trimming, correction table or proprietary inspection was used.

|Cohort|H0 pooled RMS FS|H1 pooled RMS FS|H0 max FS|H1 max FS|RMS better/worse|Pass H0/H1|Exact H0/H1 arrays|
|---|---:|---:|---:|---:|---:|---:|---:|
|all|0.0037535293315466033|0.0037535293315478675|0.20731866359710693|0.20731866359710693|8/5|49/49|127|
|main114|0.0038974471023250105|0.0038974471023266203|0.20731866359710693|0.20731866359710693|6/3|46/46|104|
|benchmark27|0.0033313267222095278|0.0033313267222097047|0.077133245766162872|0.077133245766162872|2/2|3/3|23|

Pooled RMS weights every stereo sample equally. The strict per-record gate rejects any regression regardless of aggregate direction. Complete per-record metrics/pass/exact fields are in `trial/RESULTS.json`; `trial/METRICS-INDEX.csv` adds H0/H1 array paths and candidate-versus-baseline deltas for every zero-based RECORDS index.

All regressions (no omissions):

|Index|ID|H0 RMS FS|H1 RMS FS|H0 max FS|H1 max FS|
|---:|---|---:|---:|---:|---:|
|65|v7/v7ref84/0930|8.0153889539229335e-05|8.0153889546409965e-05|0.00039704516530036926|0.00039704516530036926|
|67|v7/v7ref84/0932|0.001997427422470748|0.0019974274228793717|0.035783261060714722|0.035783261060714722|
|79|v7/v7ref84/0944|0.023486724196957111|0.023486724196957114|0.20719856023788452|0.20719856023788452|
|136|benchmark/96000/F50_C25_G0|0.0079375524708608109|0.0079375524708613331|0.059874057769775391|0.059874057769775391|
|139|benchmark/96000/F100_C25_G0|0.010267992589065729|0.010267992589066676|0.077133245766162872|0.077133245766162872|

Reproduce using the Python environment in COMMON.md and `run.py` with a fresh `trial` destination. The shared runner is hashed in `trial/FROZEN-BEFORE.json`. The copied `trial/driver-frozen.py`, exact H0/H1 source and patch, protocol, RECORDS, all input/reference/golden files, bridge/public header and SDK headers were SHA256 frozen before compilation or output. `trial/BUILD.json` retains exact strict compiler commands and library hashes; build logs and private dylibs remain available. `trial/audio/H0` and `H1` contain all282 complete native Float32 stereo arrays. `ARTIFACTS-SHA256.json` hashes the completed packet; prefreeze files were rechecked after execution by the runner. No Git, shared-source, product, device or installation changes occurred.
