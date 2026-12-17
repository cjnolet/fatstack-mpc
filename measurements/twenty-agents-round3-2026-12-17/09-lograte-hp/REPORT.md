# Final outcome: fresh validation rejects promotion

The fixed candidate passed the known175 selection screens below, then failed both prospectively declared gates on35 genuinely fresh licensed-reference cases. Fresh results:10 RMS improvements,15 RMS and peak regressions,10 exact anchor controls,2→2 passes, no lost passes. Maximum RMS/peak error increases are0.00010173057114112302/0.0006276369094848633FS. No tuning followed. Full frozen predictions, capture provenance, all failures and complete arrays are in [fresh-validation/REPORT.md](fresh-validation/REPORT.md). Original selection trial artifacts remain unchanged.

# Log-rate physical HP interpolation: passes both selection screens

One frozen candidate was actually compiled and rendered with `shared/runner_store.py`. Four records improve in both fullraw RMS and peak; zero regress in either metric. The strict nonregression gate and the prospectively declared round3 engineering screen both pass. These are known selection/regression records, not independent validation or release approval.

The meaningful qualifying record is index165, 88.2kHz F50/C0/G0 quiet multisine: RMS improves 1.879022781% and peak improves 1.535658017%. H0 RMS is 1.0678248778971477e-05FS, above the declared 1e-5FS threshold.

Only the first four physical HP parameters (two frequencies and two Q values) use a clamped log(sampleRate) interpolation coordinate. Equal octave intervals receive equal coordinate weight, a physically reasonable alternative when host rate spans multiplicative scales. The original linear-rate interpolation still executes unchanged; its fifth scalar parameter is never overwritten. Existing +/-0.5Hz anchor windows retain original HP interpolation exactly, and every existing measured anchor branch is unchanged. HP design arithmetic, audio realization, startup and long-idle helpers remain unchanged. Above96kHz both laws clamp to the same final anchor; hence all192kHz records remain exact controls. No fitting, gain normalization, alignment, trimming or per-record correction occurs.

Prior scope reviewed: both preceding EXPERIMENT-TABLE.md files, round1 19-hp-warp and20-offrate-scalar, round2 10-float-hp source/report, and REFERENCE-MATCHING-POLICY.md. The prior bilinear candidate transported a measured96kHz transfer and changed off-anchor realization; float-design changed RBJ arithmetic with unchanged physical interpolation; scalar changed gain calibration. This candidate changes the interpolation coordinate for existing physical parameters only. It is not a repeat of any of those executed graphs.

All175 H0 and H1 final arrays are finite. All159 current c655 shared H0 goldens reproduce exactly, and16 additional H0 goldens were freshly compiled from the same c655 baseline before candidate execution and reproduce exactly again. No older H2 was used. All159 shared records and8 extra anchor controls are H0/H1 word-identical (167 assigned negative controls). Including192kHz,171/175 complete outputs are unchanged. Baseline/candidate peak<=1e-6FS passes are61/175 each; no passes are lost. Every RMS/peak error increase is0FS. Four records improve RMS and peak; no strict or engineering regressions exist. The baseline-only fresh-h0 pass intentionally has H1=H0 and yields no benefit.

All results use complete raw stereo including startup, silence, automation and tails. Complete175 results and every failure predicate are in `trial/RESULTS.json`, summary in `trial/SUMMARY.json`, and all regressions in `trial/ALL-REGRESSIONS.json` (empty). Independent saved-array reload, rescoring, finiteness, raw hashes, goldens, negative controls and source freezes are verified in `trial/AUDIT.json` by `audit.py`.

|Index|Rate|Case/probe|H0 RMS FS|H1 RMS FS|H0 peak FS|H1 peak FS|
|---:|---:|---|---:|---:|---:|---:|
|163|88200|F0_C0_G0/quiet_multisine|1.13066980397e-06|1.10937405533e-06|2.59838998318e-06|2.55851773545e-06|
|164|88200|F0_C0_G0/signed_steps|5.31209033468e-07|5.23672616736e-07|5.051100743e-06|5.04605122842e-06|
|165|88200|F50_C0_G0/quiet_multisine|1.0678248779e-05|1.04776020518e-05|2.45315022767e-05|2.41547822952e-05|
|166|88200|F50_C0_G0/signed_steps|4.82150936765e-06|4.75602561624e-06|4.76875575259e-05|4.76401764899e-05|
|171|192000|F0_C0_G0/quiet_multisine|1.23621688408e-06|1.23621688408e-06|3.83921724278e-06|3.83921724278e-06|
|172|192000|F0_C0_G0/signed_steps|2.83927123446e-06|2.83927123446e-06|4.07498737331e-05|4.07498737331e-05|
|173|192000|F50_C0_G0/quiet_multisine|1.18006241262e-05|1.18006241262e-05|5.75087033212e-05|5.75087033212e-05|
|174|192000|F50_C0_G0/signed_steps|2.35468914863e-05|2.35468914863e-05|0.000350616406649|0.000350616406649|

`run.py`, `candidate.cpp`, `PROTOCOL.json`, and `PRE-OUTPUT-FREEZE.json` define and hash the source, outer script and protocol before any native rendering. Each pass has its own `FROZEN-BEFORE.json` with inputs/references/goldens and native sources; `trial/H1.patch` is the exact isolated patch. Strict compiler commands, binary hashes and logs are in each pass's `BUILD.json` and `build/{H0,H1}/compile.log`. Sources were compiled with -O3 -fno-fast-math -ffp-contract=off -fno-associative-math. All recorded frozen hashes were reverified after execution.

`trial/RECORDS.json` is the complete indexed source manifest. `trial/ARRAY-INDEX.json` maps every record to the full lossless gzip float32 stereo outputs and gives changed-word counts. Both `fresh-h0/audio/{H0,H1}/NNN.npy.gz` and `trial/audio/{H0,H1}/NNN.npy.gz` retain complete native outputs, deduplicated by the shared content-addressed store. The extra baseline goldens used by the unchanged runner reader are lossless copies in `fresh-h0/goldens/`. All failed reference matches remain present.

Reproduction: use `/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python` with `run.py` in a fresh owned folder; existing frozen folders must never be overwritten. Verification uses the same interpreter with `audit.py`. No source tuning followed output.

Limits: only88.2kHz exercises an interior off-anchor coordinate in this known sample-rate set;192kHz tests the common clamp. The results do not establish rates in the44.1–48kHz interval, other off-anchor rates, unseen signals, host/wrapper or MPC parity, CPU behavior, or whole-plugin identity. Fixed-source fresh validation and relevant integration checks remain necessary before promotion. No Git, product, installed plugin, device or shared-source changes were made.
