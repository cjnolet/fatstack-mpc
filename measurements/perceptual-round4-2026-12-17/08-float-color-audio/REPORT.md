# 08 Float Color audio — no proxy promotion

One fixed compiled candidate was tested across all159 known selection/regression records. H0 matched every159 current golden exactly; both models were finite. Candidate changes only the awake Color stage dispatch to existing `Biquad::processMeasured(float input)`: Float coefficient/history/sample MAC with explicit DF1/FMA. HP/control/targets/clocks/gain/compressor helpers remain unchanged. No per-setting unity corrections or fitting were added.

This deliberately reevaluates the oldV15/allFloat Color arithmetic family under the new perceptual objective, not a novel mechanism or an attempt at raw exactness. V15 Float fallback previously failed eight of nine broad gates across930 known conditions (refinement-v18 composition-prior-review/REVIEW.md); those failures remain failures. Related V6 and round2 Float studies and all three prior experiment tables were reviewed.

| Evidence | H0 | H1 |
|---|---:|---:|
| Fullraw peak <=1e-6 passes |53|18|
| Shared pooled proxy loss, dB heuristic |0.0190766612863514|0.01923954741833651|

Raw RMS improved46 and regressed95; peak regressed99. Proxy loss improved44 and regressed97. Of159 records,141 have active reference spectral cells. There were no proxy guard increases >0.25dB (largest per-record spectral/envelope/ILD p95 increase0.0105303dB), but no material shared-screen improvement or strong spectral improvement. Thus `NO_PROXY_PROMOTION`; old strict result is `REJECT_OR_NO_BENEFIT`.

The hypothesized low-Color96k effect exists locally: v7/0928 (Color.019) RMS0.00816012→0.00793064FS and proxy loss0.232361→0.226904dB; v7/0927 RMS0.00248582→0.00241824FS and proxy0.335816→0.327529dB. It does not outweigh regressions. At96k Color0, benchmark/F0_C0_G0 RMS1.07976e-8→7.96487e-5FS and proxy1.71871e-7→0.00256096dB. A large RMS increase occurs at48k v7/0901:0.00224646→0.00253961FS. All records and regressions, including small proxy losses, are retained in CSV/JSON rather than selected examples alone.

`run.py` is the frozen outer script; `trial/H0.cpp`, `trial/H1.cpp`, `trial/H1.patch`, `trial/PROTOCOL.json`, `trial/RECORDS.json`, `trial/FROZEN-BEFORE.json` and `trial/BUILD.json` retain source/patch/protocol/input/reference/golden hashes and exact strict compiler commands. Script/shared-metric/common/protocol hashes were declared before outputs. Fullraw stereo arrays are `trial/audio/{H0,H1}/000.npy.gz` through158, hardlinked to the shared content-addressed compressed store. `trial/RESULTS.json` retains every raw metric; `trial/PERCEPTUAL.json` retains every shared feature. `ALL-RECORDS.csv`, `ALL-REGRESSIONS.csv`, `details.log` and reporting-only `summarize.py` make losses reviewable. `run.log` records successful compile/run summaries.

No fresh reference capture, independent validation, wrapper/MPC/CPU check or listening was performed. These known-data proxy scores are exploratory and do not establish audibility or inaudibility. Human blinded ABX would be required for an inaudibility claim. No product/repository change is proposed.
