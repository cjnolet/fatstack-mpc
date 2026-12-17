# 05 — Global physical Color shape fit: no change

The prospectively declared 3×3 grid selected the unchanged baseline: **bandwidth 1.893 octaves; boost slope 8 dB per unit Color**. No source is proposed for promotion. Baseline train proxy loss was **0.0310707912060 dB**; the best changed pair, bandwidth 1.75 and slope 8.4, had **0.0634535509186 dB** loss. This coarse bounded grid does not exclude a better nearby parameter pair.

This deliberately reevaluates physical Color shape using the new shared perceptual proxy objective. The older raw-MSE bandwidth fit failed its original gates; that failure is preserved in `../../fatstack-twenty-round2-20261217/04-bandwidth/REPORT.md`. Prior twenty-agent, round2, and round3 result tables were reviewed. This is not a claim that the old failed fit now passes.

## Frozen design and split

`run.py`, all nine exact candidate sources, shared runner/source/headers/proxy, protocol, split, and all 159 input/reference/current-golden files were SHA256-frozen in `FROZEN-BEFORE-FIT.json` before any fit build/output. Every pinned file was verified unchanged at completion. `PROTOCOL.json` declares the fixed nine-pair Cartesian grid BW={1.75,1.893,2.05}, slope={7.6,8,8.4}; bounds BW[1.75,2.05], slope[7.6,8.4]. Only the two physical literals change; Color frequency law, smoothing, gain, compression, other math and wrapper remain fixed. There is no fitted output gain or setting-specific table.

Training uses all six 48kHz static F0 nonzeroColor records: shared indices 32–35,124,125, covering Color .019,.25,1, silence, white, program, chirp and benchmark probes. The one silent reference contributes no active proxy cells, leaving five active records. Other 153 records are known validation/regression controls, including every 44.1/96kHz case, automation, nonzero Fatness and other settings. These are reused known data, not unseen validation.

The objective is equal-active-record mean shared proxy loss. Selection includes baseline; exact ties prefer baseline, then normalized parameter distance, then lexicographic constants. `SELECTION-FROZEN.json` pins the single selected source before the full159 trial; there was no retuning. The new selected source is byte-identical to H0, so its patch is intentionally empty.

## Actual native results

All nine pairs were separately compiled and rendered with strict native flags on the frozen six training records. Full raw and proxy scores, including every loss/regression, are retained for all nine fits.

| BW | Slope | Train proxy loss | Train raw RMS worse | Train raw peak worse | Proxy guard failures |
|---:|---:|---:|---:|---:|---:|
|1.75|7.6|0.127165524686|2|3|1|
|1.75|8.0|0.078336803074|2|3|1|
|1.75|8.4|0.063453550919|2|3|1|
|1.893|7.6|0.082692618150|2|4|1|
|**1.893**|**8.0**|**0.031070791206**|**0**|**0**|**0**|
|1.893|8.4|0.084585749220|5|4|1|
|2.05|7.6|0.064518397542|5|4|1|
|2.05|8.0|0.082363273348|5|4|1|
|2.05|8.4|0.137108385087|5|4|1|

The selected baseline then underwent the complete actual159 native trial: **all159 H0 goldens exact, all outputs finite, all H1 samples identical to H0**. Raw RMS/peak improved/worse counts are all zero; 53/159 peak<=1e-6FS passes remain 53. The runner's historical strict result is `REJECT_OR_NO_BENEFIT` because there is no improvement. Full159 shared proxy loss is **0.0190766612863514 dB for both**, 141 active records, no material improvement, no strong spectral improvement and no guard failures: **NO_PROXY_PROMOTION**.

## Reproduction and retained evidence

Run from the workspace with:

```
'/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python' fatstack-perceptual-round4-20261217/05-fit-color-shape/run.py
```

Use a fresh owned directory to reproduce because freezes cannot be overwritten. `grid-00.cpp` through `grid-08.cpp` contain all exact fit sources; `candidate.cpp` contains the selected source. `FIT-RESULTS.json` preserves objective values. Each `fit/00`–`fit/08` retains BUILD, compile logs/libraries, frozen inputs, H1 patch, full raw RESULTS/SUMMARY, PERCEPTUAL feature details and compressed full-length stereo H0/H1 arrays. `trial/` retains the analogous actual159 selected-source artifacts, including all complete raw/proxy records and 318 compressed stereo arrays. No failed candidate was discarded. Compressed arrays use the shared runner's content-addressed hardlink store; they are not excerpted or normalized. `FINAL-SUMMARY.json` supplies the full-corpus proxy aggregate.

This proxy is an exploratory screen, not evidence of inaudibility. No listening results are claimed. Fresh representative validation, wrapper/MPC/CPU checks and blinded human listening would be needed for a changed source before adoption; none is proposed here.
