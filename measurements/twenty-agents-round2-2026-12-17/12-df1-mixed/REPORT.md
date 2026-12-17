# Color DF1 mixed precision — rejected

One precise Color-only candidate was compiled and tested on all159 shared known selection/regression records. HP stages and current short/long-wake helpers remain untouched. No fitting or new reference capture occurred.

The candidate rounds Color input to float, stores four actual float x/y delay states, retains current interpolated double coefficients, promotes float operands to double and evaluates the ordinary left-associated double DF1 sum (multiply, add, add, subtract, subtract). It rounds the final accumulator to float once, stores that output and returns it promoted to double. No explicit FMA, new saturation or repair is added. Reset clears these Color states. Full exact source and patch are `trial-frozen/H1.cpp` and `H1.patch`; exact cast protocol is `PROTOCOL.json`.

Prior review: earlier20 #04 tests double FMA while preserving double states; the measured float kernel casts coefficients and uses float FMA. Older `FATSTACK-build/fatstack-mpc/tools/research_sample_linear.py` lines74–103 already implement float delays/output with explicit double accumulation for isolated HP cascade quantization (`DF1_double_accum`). This arithmetic family is therefore prior art. The present test applies it specifically to current-main Color with existing double coefficient generation; it is not claimed as a novel DF1 mechanism.

Both strict builds succeeded. All159 H0 goldens match exactly; all318 native outputs are finite. H1 improves62 raw RMS values, worsens74 and leaves23 unchanged. Peak regresses38;89 records fail at least one frozen nonregression criterion. Both pass53/159 at1e-6FS, without lost passes.139 arrays change; maximum H1–H0 sample difference is0.0019005537033081055FS. Reject; no promotion or audible-improvement claim.

Worst RMS and peak regression is `v7/v7ref84/0944` at96kHz: raw RMS0.02348666035070821→0.023494425326120127FS and peak0.20719856023788452→0.20816409587860107FS. Complete failed rows are in `trial-frozen/FAILURES.json`, all rows in `RESULTS.json`, aggregate diagnostics in `ANALYSIS.json`, and complete indexed audio in `audio/H0` and `audio/H1` (159 each). No alignment, gain normalization or trimming was applied.

Run command from workspace root:

```
'/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python' fatstack-twenty-round2-20261217/12-df1-mixed/run.py
```

`trial-frozen/FROZEN-BEFORE.json` pins generator snapshot, sources, protocol, records, shared runner, SDK headers, inputs/references and all current goldens before compilation/output. `BUILD.json` includes actual clang commands and library hashes (`-O3 -fno-fast-math -ffp-contract=off -fno-associative-math`). The original identical initial execution remains under `trial/`; it froze source/protocol/data but omitted the outer generator from its pre-output hash list. The identical second execution adds that generator freeze; neither candidate nor acceptance gate changed. `analyze.py` only derives post-run failure diagnostics. No shared sources, original repositories, Git, device or installation changes were made.
