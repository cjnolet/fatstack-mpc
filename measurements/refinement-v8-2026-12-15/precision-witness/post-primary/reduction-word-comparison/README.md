# Current reduction words versus conditional H4 constraints

This known-data comparison changes no model parameter or audio sample. A private copy of unchanged source207 logs its existing reduction, envelope, level and threshold locals. Removing the recording-only block reconstructs the frozen source exactly. All nine complete native outputs match actual FATSTACK over 1,728,306 literal channel samples before any reference-word comparison.

The accepted envelope is identical across all control cases and witnesses. The current standard-target/float-delta-FMA formula reproduces every logged R word on every frame. At all 2,664 declared points, the source word also equals the independently inferred actual-FATSTACK wide-model lattice word. The reference comparison uses H4's unique necessary lattice word as a conditional coordinate constraint; it is not labeled an observed proprietary internal state.

The same eight previously declared threshold arithmetic formulas are evaluated with this exact fixed envelope. No attack, release, threshold constant, scalar or curve is fitted.

| Formula | Equal primary makeup-transient words / 551 | Equal predicted-makeup-settled words / 1,225 |
| --- | ---: | ---: |
| Standard target, float delta FMA (current) | 516 | 1,075 |
| Standard target, unfused float delta | 520 | 1,075 |
| Standard target, unfused weighted sum | 500 | 1,055 |
| Standard target, double delta FMA | 514 | 1,048 |
| Fast-dB target, float delta FMA | 505 | 171 |
| Fast-dB target, unfused float delta | 505 | 171 |
| Fast-dB target, unfused weighted sum | 500 | 171 |
| Fast-dB target, double delta FMA | 505 | 175 |

All formulas match the 888 F0 calibration words. No formula explains every reference constraint. Current maximum gain-word difference is 768 float words in the primary transient group and 512 in the primary makeup-settled group; maximum scalar differences are 4.57764e-5 and 1.52588e-5 respectively.

The primary cohort labels concern makeup only and include pre-event F0 in the F-step case. `CONTROL-COHORTS.json` adds a read-back classification using only known current-model controls, without changing any original score. Current arithmetic matches all 285 F-step pre-event words; 251/296 active F100 control-transition words; and 1,055/1,195 words after both current makeup and threshold reach their targets. The last group's maximum word difference is 192. Reference control/envelope states remain inferred and conditional.

`FINAL-AUDIT.json` rereads all native arrays, rechecks the exact source patch, complete audio identity, every current formula/trace equality, all H4/current positive-control words and all eight summary counts. Every frozen source/dependency remains unchanged. Generated native output/trace/prediction NPY arrays remain local with hashes. This comparison does not choose a threshold law, correct audio or promote the H4 scalar graph; genuine new validation remains required.
