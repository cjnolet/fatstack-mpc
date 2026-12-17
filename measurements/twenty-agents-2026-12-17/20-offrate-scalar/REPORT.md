# Reject: unconditional public active scalar at off-anchor rates

One candidate tested. Replace the main setup calibration `db(parameters[4])` plus its 44.1/48/96kHz override with unconditional `double(fatstackMath::decibels(1.f))*limiterUnityGain`. HP coefficients and precision, Gain/Color/dynamics/limiter paths are unchanged. This is a general scalar law, with no fitting, output normalization, alignment, trimming, or rate correction table added.

The hypothesis was selected using known prior sample-rate findings. These previously captured reference records are selection data, not independent validation. Results establish no audible similarity claim.

Fresh H0 and H1 were compiled from raw main `bebedec73e662b133d753cf9fd158788d7734a311f5c66e1614b392fe77102dd`, not an old H2. `trial-complete/H0.cpp`, `H1.cpp`, and `H1.patch` preserve the exact sources and patch. `run.py` preserves the experiment and adaptation of 16 event-free initial arrays into parameter cases. `trial-complete/PROTOCOL.json`, `RECORDS.json` and `FROZEN-BEFORE.json` freeze protocol, indexed records, source/input/reference/golden hashes before compilation or output. The protocol also freezes the run script hash. Exact compiler arguments, library hashes, and build logs are in `trial-complete/BUILD.json` and `build/{H0,H1}/compile.log`.

Run command: `'/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python' '/Users/cnolet/Documents/New project 2/fatstack-twenty-agents-20261217/20-offrate-scalar/run.py'`. Do not rerun into an existing frozen folder. Audit command uses the same interpreter with `audit.py`.

Full raw stereo results: 157/157 finite, 114/114 fresh H0 main golden arrays exact, 141/141 shared records unchanged H0/H1, 8/8 anchor controls unchanged H0/H1. Baseline and candidate each pass 57/157 complete recordings at maximum error <=1e-6 FS; zero new passes or lost passes. No RMS improvements. All eight off-anchor RMS scores regress; five maximum errors regress. Therefore the predeclared fullraw RMS/max nonregression gate rejects the candidate.

Every off-anchor regression is below. Each number scores the complete stereo array in FS. Q = quiet_multisine, S = signed_steps. All have Color0/Gain0.

|Index|Rate|Fatness/probe|H0 RMS|H1 RMS|H0 max|H1 max|
|---:|---:|---|---:|---:|---:|---:|
|145|88200|0/Q|1.1306698039714857e-6|1.130794175477081e-6|2.598389983177185e-6|2.59914668276906e-6|
|146|88200|0/S|5.312090334679347e-7|5.312192205804537e-7|5.0511007430031896e-6|5.050809704698622e-6|
|147|88200|50/Q|1.0678248778971477e-5|1.0679449311352888e-5|2.4531502276659012e-5|2.4538487195968628e-5|
|148|88200|50/S|4.821509367651617e-6|4.821623607563313e-6|4.768755752593279e-5|4.7684996388852596e-5|
|153|192000|0/Q|1.236216884083143e-6|1.2362535899058073e-6|3.839217242784798e-6|3.839028067886829e-6|
|154|192000|0/S|2.8392712344643372e-6|2.8392798393567346e-6|4.074987373314798e-5|4.075022297911346e-5|
|155|192000|50/Q|1.1800624126169392e-5|1.1801008645300021e-5|5.750870332121849e-5|5.7513825595378876e-5|
|156|192000|50/S|2.3546891486328295e-5|2.3546933677856707e-5|3.506164066493511e-4|3.506194334477186e-4|

`trial-complete/RESULTS.json` retains all 157 fullraw RMS/max/exact/pass outcomes and all regressions. `SUMMARY.json` gives pass counts. `AUDIT.json` gives word-parity gates. `ARRAY-INDEX.json` maps each frozen record to both complete native float32 stereo arrays in `audio/H0` and `audio/H1`, including shape, dtype, source index and word-change count. Each model raw-array SHA256 is in RESULTS. No cached H0 outputs were substituted.

An initial invocation timed out before freezing or compilation; its incomplete `trial/` staging directory is retained for transparency. It has the same scalar hypothesis and no measured outputs. The completed experiment is only `trial-complete/`. No shared/product/Git/device/installation writes were performed.
