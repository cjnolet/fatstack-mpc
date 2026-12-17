# Float coefficient walk: rejected under perceptual reevaluation

One declared candidate was compiled with strict native flags and tested on all159 known selection/regression records. H0 reproduced all159 current goldens exactly; H0/H1 were finite. Raw RMS improved23, regressed114 and tied22; peak regressed74. Existing1e-6 full-record passes remain53→53. Old strict result: REJECT_OR_NO_BENEFIT. No candidate was retuned.

The frozen shared screen also rejects it: active-record pooled heuristic loss 0.0190766612864→5.24378133195dB, with41 per-record guard failures. The boolean material_improvement is true only because v7/v7ref84/0944 meets the alternative single-case spectral improvement criterion; the enormous pooled deterioration and guard failures defeat promotion. This is a proxy result, not a listening or inaudibility claim.

## Exact mechanism and historical scope

This deliberately reevaluates the V12 retained-double previous-target / five-independent-Float CURRENT family. Read-only historical source: FATSTACK-build/fatstack-mpc/measurements/refinement-v12-2026-12-16/color-state-law/PROPOSAL.md and REPORT.md. Its coefficient-only float(double(C)+D) graph already contradicted direct C1 loop feedthrough and was rejected; that failure stands. The authorized variant here explicitly rounds D to float before ordinary float addition, C += float(D). It is not claimed as a novel family or an exact historical replay. Earlier three-round tables/reports were reviewed as listed in PROTOCOL.json.

Every global32-frame boundary retains double previousTarget and computes unchanged double RBJ target plus double D=(newTarget-previousTarget)/32 for each of b0,b1,b2,a1,a2. No boundary reset of current. Each frame emits float current promoted to double, then advances C += float(D). First raw activation initializes each C=float(current RBJ target), sets previousTarget=target and D=0, following the baseline activation behavior. Target/control construction, global clock, silence progression, double DF1 Color audio, other stages, gain/compressor shortwake helpers, public parameters and wrapper remain baseline. No tables, physical fitting, outputgain, alignment, normalization or trimming were used.

## Complete raw and proxy evidence

Sample-weighted full-record RMS FS: H0 0.0037212730592099934, H1 0.14253436506331993. Global raw peak error FS: H0 0.20731866359710693, H1 1.9771041870117188.

ALL-RECORDS.csv contains all159 raw/proxy deltas. RAW-REGRESSIONS.csv contains every record with RMS or peak worsening; PROXY-GUARD-FAILURES.csv contains all41 guard failures and their exact p95 deltas. trial/RESULTS.json and trial/PERCEPTUAL.json retain complete metrics, all failures, descriptive spectral residual and inactive-band results. Most severe RMS regression: v7/v7ref84/0932, 0.00199742742247→1.21984426947FS (delta1.21784684205).

run.py constructs exactly one graph. trial/H0.cpp, H1.cpp and H1.patch retain complete source and patch; BUILD.json records actual strict compile commands/library hashes and build/H*/compile.log preserves compiler output. FROZEN-BEFORE.json binds protocol, source, reference/input/goldens and dependencies before build/output; PROTOCOL.json additionally pins run.py, shared/perceptual.py and the prospective perceptual protocol. All hashes rechecked unchanged after execution. No source, fitting or threshold selection occurred after output.

trial/RECORDS.json maps all159 cases to original input/reference/goldens. All318 full stereo float32 outputs are retained as audio/H0/000.npy.gz through158.npy.gz and H1 counterparts under trial; gzip is lossless, content-addressed blobs are hardlinked by runner_store. ARRAY-AUDIT.json records a complete reload of all318 arrays, finite checks and original raw-hash matches. The complete raw audio was never normalized, aligned or trimmed.

These records are known selection data, not genuine fresh validation. No new reference capture, human ABX, wrapper/MPC or CPU validation was performed because this candidate fails the exploratory screen. Product adoption is unsupported; no Git, product, SDK, shared source or device changes were made.
