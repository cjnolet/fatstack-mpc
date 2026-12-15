# Color scheduling after first activation

This differential experiment distinguishes continuous32-frame coefficient interpolation from resetting coefficient endpoints at every64-frame chunk.

Each baseline has a tiny0.0001 impulse at sample0. A paired input adds a second0.0001 impulse at sample32/48/64/96/128/160/192/256/320/512/1024. Subtract the baseline output from each paired output, then divide the C100 second-impulse head by the C0 head. This isolates the ongoing Color b0 coefficient while cancelling the earlier impulse's filter state. Tiny levels avoid compression and limiting.

**The every64-frame reset hypothesis is rejected.** The reference uses continuous32-frame coefficient interpolation after activation, as already implemented in the current candidate.

| Rate | Second onset | Measured b0 | Continuous32 prediction | Every64 reset prediction |
|---:|---:|---:|---:|---:|
|44100|64|1.00330782|1.00330867|1.01111210|
|44100|128|1.02209754|1.02209595|1.03531628|
|96000|64|1.00037574|1.00037661|1.00129894|
|96000|128|1.00268369|1.00270186|1.00452617|

All11onsets at both rates favor the continuous32-frame schedule. Remaining differences from the approximate prediction increase slightly with time at96kHz, consistent with the independently measured small control-smoother/endpoint approximation differences. This experiment does not show that those small differences explain every remaining transient discrepancy.

The immediate endpoint initialization occurs only on first activation; it must not be repeated every64samples during ordinary active processing.

Reproduction: `tools/research_color_ongoing.py`. Complete measurements and predictions are in `results.json`.
